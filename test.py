"""
test.py - Kiểm thử tổng hợp + benchmark hiệu năng cho báo cáo LaTeX.

Cách dùng:
    python test.py                 # chạy kiểm thử đúng đắn + toàn bộ benchmark
    python test.py --quick         # benchmark với kích thước nhỏ (chạy nhanh)
    python test.py --no-bench      # chỉ kiểm thử đúng đắn
    python test.py --no-plot       # không vẽ biểu đồ (mặc định vẽ nếu có matplotlib)

Kết quả số liệu ghi vào thư mục results/*.csv (và results/*.png nếu có matplotlib).
"""
import os
import random
import sys
import time

import graph as graph_mod
import shortest_path as sp_mod
import order_queue as oq_mod
import shipper_assign as sa_mod
import route_planner as rp_mod
import truck_loading as tl_mod
import order_tracking as ot_mod

from graph import Graph, INF, generate_grid_map
from shortest_path import dijkstra, dijkstra_linear
from order_queue import (PriorityOrderQueue, StandardOrderQueue, generate_orders,
                         save_orders_csv, load_orders_csv)
from shipper_assign import benchmark_one_vs_k
from route_planner import (build_cost_matrix, tsp_nearest_neighbor, tsp_dynamic_programming)
from truck_loading import knapsack_01, knapsack_greedy, knapsack_brute_force, CustomStack
from order_tracking import CustomHashTable
from main import run_pipeline

RESULTS_DIR = "results"


# ====================================================================== tiện ích xuất kết quả
def write_csv(name, header, rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(",".join(header) + "\n")
        for r in rows:
            f.write(",".join(str(x) for x in r) + "\n")
    return path


def plot_series(name, title, xlabel, ylabel, x, series, logy=False, logx=False):
    """Vẽ biểu đồ đường nếu có matplotlib; series = [(nhãn, [y...]), ...] (None = bỏ qua điểm)."""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None
    plt.figure(figsize=(6, 4))
    for label, ys in series:
        px = []
        py = []
        for i in range(len(x)):
            if ys[i] is not None:
                px.append(x[i])
                py.append(ys[i])
        plt.plot(px, py, marker="o", label=label)
    if logy:
        plt.yscale("log")
    if logx:
        plt.xscale("log")
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.3)
    plt.legend()
    plt.tight_layout()
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, name)
    plt.savefig(path, dpi=150)
    plt.close()
    return path


# ====================================================================== kiểm thử đúng đắn
def test_integration():
    """Chạy cả hệ thống trên CSDL đơn hàng (ghi ra CSV rồi nạp lại, có dòng lỗi) và kiểm tra kết quả."""
    ok = True
    g = generate_grid_map(20, 20, seed=9)
    orders = generate_orders(120, g.capacity, seed=5, pickup=0)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, "_tmp_orders.csv")
    save_orders_csv(orders, path)
    with open(path, "a", encoding="utf-8") as f:
        f.write("BAD_ROW,abc\n")                                    # dòng hỏng -> phải bỏ qua
        f.write("ORD_99999,1700000000,1,1700086400,5,0.1,Nut 7,,\n")  # điểm giao theo tên địa điểm
    loaded = load_orders_csv(path, g)
    os.remove(path)
    if len(loaded) != 121:
        print("  [LỖI] số đơn nạp từ CSV:", len(loaded))
        ok = False
    if loaded[-1].destination != 7:
        print("  [LỖI] không tra được địa điểm theo tên")
        ok = False
    res = run_pipeline(g, loaded, warehouse=0, n_shippers=4, capacity=100.0, batch_size=8,
                       verbose=False)
    tr = res["tracking"]
    if res["delivered"] != len(loaded) or res["failed"] != 0:
        print("  [LỖI] giao được %d/%d đơn" % (res["delivered"], len(loaded)))
        ok = False
    # mọi đơn phải có lịch sử đầy đủ theo thứ tự
    for o in loaded:
        names = [e[1] for e in tr.track_order(o.order_id).history.get_full_history()]
        if names != ["CREATED", "QUEUED", "ASSIGNED", "LOADED", "IN_TRANSIT", "DELIVERED"]:
            print("  [LỖI] lịch sử sai:", o.order_id, names)
            ok = False
            break
    # đơn quá tải / điểm giao không tồn tại -> FAILED, không làm treo hệ thống
    heavy = oq_mod.Order("HEAVY", 1, 1, 0, 500.0, 1.0, 5)
    ghost = oq_mod.Order("GHOST", 2, 1, 0, 1.0, 1.0, 99999)
    res2 = run_pipeline(g, [heavy, ghost], verbose=False)
    if res2["failed"] != 2:
        print("  [LỖI] đơn quá tải/điểm giao sai phải FAILED")
        ok = False
    print("tích hợp toàn hệ thống:", "ĐẠT" if ok else "CÓ LỖI")
    return ok


def run_all_tests():
    print("=== KIỂM THỬ ĐÚNG ĐẮN ===")
    results = [
        graph_mod.run_tests(),
        sp_mod.run_tests(),
        oq_mod.run_tests(),
        sa_mod.run_tests(),
        rp_mod.run_tests(),
        tl_mod.run_tests(),
        ot_mod.run_tests(),
        test_integration(),
    ]
    all_ok = True
    for r in results:
        if not r:
            all_ok = False
    print("KẾT QUẢ CHUNG:", "TẤT CẢ ĐẠT" if all_ok else "CÓ LỖI")
    return all_ok


# ====================================================================== benchmark
def bench_dijkstra(quick):
    print("\n[Benchmark Dijkstra] Min-Heap vs duyệt mảng tuyến tính (giây / 1 lần chạy từ đỉnh 0)")
    shapes = [(32, 32), (50, 50), (71, 70), (100, 100)]
    if quick:
        shapes = [(20, 20), (32, 32), (45, 45)]
    linear_limit = 5000 if not quick else 2100
    print("%8s %8s | %10s | %12s" % ("|V|", "|E|", "Min-Heap", "Tuyến tính"))
    rows = []
    xs = []
    heap_t = []
    lin_t = []
    for (r, c) in shapes:
        g = generate_grid_map(r, c, seed=1)
        t0 = time.perf_counter()
        for _ in range(3):
            dijkstra(g, 0)
        th = (time.perf_counter() - t0) / 3
        if g.num_vertices <= linear_limit:
            t0 = time.perf_counter()
            dijkstra_linear(g, 0)
            tl = time.perf_counter() - t0
            tls = "%12.4f" % tl
        else:
            tl = None
            tls = "%12s" % "quá chậm"
        print("%8d %8d | %10.4f | %s" % (g.num_vertices, g.num_edges, th, tls))
        rows.append((g.num_vertices, g.num_edges, "%.6f" % th, "" if tl is None else "%.6f" % tl))
        xs.append(g.num_vertices)
        heap_t.append(th)
        lin_t.append(tl)
    write_csv("bench_dijkstra.csv", ["V", "E", "minheap_s", "linear_s"], rows)
    plot_series("bench_dijkstra.png", "Dijkstra: Min-Heap vs mảng tuyến tính", "|V|", "giây",
                xs, [("Min-Heap", heap_t), ("Tuyến tính O(V^2)", lin_t)], logy=True)


def bench_order_queue(quick):
    print("\n[Benchmark priority queue] thêm n đơn rồi rút hết (giây)")
    sizes = [1000, 2000, 5000, 20000, 100000] if not quick else [1000, 2000, 5000, 20000]
    naive_limit = 5000
    print("%8s | %10s | %12s" % ("n", "Heap", "Duyệt mảng"))
    rows = []
    xs = []
    ys_h = []
    ys_n = []
    for n in sizes:
        orders = generate_orders(n, 1000)
        pq = PriorityOrderQueue()
        t0 = time.perf_counter()
        for o in orders:
            pq.push(o)
        while not pq.is_empty():
            pq.pop()
        t_heap = time.perf_counter() - t0
        t_naive = None
        if n <= naive_limit:
            helper = PriorityOrderQueue()
            arr = list(orders)
            t0 = time.perf_counter()
            while len(arr) > 0:                    # mỗi lần rút quét toàn mảng O(n)
                best = 0
                for j in range(1, len(arr)):
                    if helper._compare(arr[j], arr[best]):
                        best = j
                arr[best] = arr[-1]
                arr.pop()
            t_naive = time.perf_counter() - t0
        print("%8d | %10.4f | %12s" % (n, t_heap, "quá chậm" if t_naive is None else "%.4f" % t_naive))
        rows.append((n, "%.6f" % t_heap, "" if t_naive is None else "%.6f" % t_naive))
        xs.append(n)
        ys_h.append(t_heap)
        ys_n.append(t_naive)
    write_csv("bench_priority_queue.csv", ["n", "heap_s", "array_scan_s"], rows)
    plot_series("bench_priority_queue.png", "Priority queue: Heap vs duyệt mảng", "n đơn", "giây",
                xs, [("Binary Heap", ys_h), ("Duyệt mảng", ys_n)], logy=True, logx=True)

    print("\n[Benchmark FIFO] thêm n đơn rồi lấy hết (giây)")
    sizes = [10000, 50000, 100000] if not quick else [10000, 50000]
    print("%8s | %10s | %12s" % ("n", "Liên kết", "list.pop(0)"))
    rows = []
    xs = []
    ys_a = []
    ys_b = []
    for n in sizes:
        orders = generate_orders(n, 1000)
        q = StandardOrderQueue()
        t0 = time.perf_counter()
        for o in orders:
            q.enqueue(o)
        while not q.is_empty():
            q.dequeue()
        t_linked = time.perf_counter() - t0
        arr = []
        t0 = time.perf_counter()
        for o in orders:
            arr.append(o)
        while len(arr) > 0:
            arr.pop(0)
        t_list = time.perf_counter() - t0
        print("%8d | %10.4f | %12.4f" % (n, t_linked, t_list))
        rows.append((n, "%.6f" % t_linked, "%.6f" % t_list))
        xs.append(n)
        ys_a.append(t_linked)
        ys_b.append(t_list)
    write_csv("bench_fifo.csv", ["n", "linked_queue_s", "list_pop0_s"], rows)
    plot_series("bench_fifo.png", "FIFO: danh sách liên kết vs list.pop(0)", "n đơn", "giây",
                xs, [("Liên kết O(1)", ys_a), ("list.pop(0) O(n)", ys_b)])


def bench_shipper(quick):
    print("\n[Benchmark phân công shipper] Dijkstra 1 lần từ pickup vs K lần từ từng shipper")
    g = generate_grid_map(32, 32, seed=1)
    ks = [5, 20, 50, 100] if not quick else [5, 20, 50]
    queries = 10 if not quick else 4
    print("%5s | %12s | %12s | %8s | %s" % ("K", "1 lần (s)", "K lần (s)", "tăng tốc", "khớp"))
    rows = []
    xs = []
    y1 = []
    yk = []
    for k in ks:
        t1, tk, same = benchmark_one_vs_k(g, k, queries)
        print("%5d | %12.6f | %12.6f | %7.1fx | %s" % (k, t1, tk, tk / t1 if t1 > 0 else 0, same))
        rows.append((k, "%.6f" % t1, "%.6f" % tk, same))
        xs.append(k)
        y1.append(t1)
        yk.append(tk)
    write_csv("bench_shipper.csv", ["K", "one_dijkstra_s", "k_dijkstra_s", "same_result"], rows)
    plot_series("bench_shipper.png", "Phân công shipper (%d truy vấn)" % queries, "K shipper", "giây",
                xs, [("Dijkstra 1 lần (dừng sớm)", y1), ("Dijkstra K lần", yk)])


def bench_tsp(quick):
    print("\n[Benchmark TSP] Tham lam vs Quy hoạch động (trung bình nhiều bộ điểm)")
    g = generate_grid_map(32, 32, seed=1)
    rng = random.Random(21)
    ns = list(range(4, 13)) if not quick else [4, 6, 8, 10]
    print("%3s | %10s | %10s | %9s | %9s" % ("N", "DP (s)", "Greedy (s)", "gap TB %", "gap max %"))
    rows = []
    xs = []
    ydp = []
    ygr = []
    for n in ns:
        trials = 5 if n <= 10 else 2
        t_dp = 0.0
        t_gr = 0.0
        gap_sum = 0.0
        gap_max = 0.0
        for _ in range(trials):
            pts = [0]
            while len(pts) < n + 1:
                v = rng.randint(1, g.capacity - 1)
                if v not in pts:
                    pts.append(v)
            m = build_cost_matrix(g, pts)
            t0 = time.perf_counter()
            _, c_opt = tsp_dynamic_programming(m, 0, True)
            t_dp += time.perf_counter() - t0
            t0 = time.perf_counter()
            _, c_gr = tsp_nearest_neighbor(m, 0, True)
            t_gr += time.perf_counter() - t0
            gap = (c_gr - c_opt) / c_opt * 100.0 if c_opt > 0 else 0.0
            gap_sum += gap
            if gap > gap_max:
                gap_max = gap
        t_dp /= trials
        t_gr /= trials
        print("%3d | %10.5f | %10.6f | %9.2f | %9.2f" % (n, t_dp, t_gr, gap_sum / trials, gap_max))
        rows.append((n, "%.6f" % t_dp, "%.8f" % t_gr, "%.3f" % (gap_sum / trials), "%.3f" % gap_max))
        xs.append(n)
        ydp.append(t_dp)
        ygr.append(t_gr)
    write_csv("bench_tsp.csv", ["N", "dp_s", "greedy_s", "gap_avg_percent", "gap_max_percent"], rows)
    plot_series("bench_tsp.png", "TSP: thời gian chạy", "N điểm giao", "giây", xs,
                [("Held-Karp DP", ydp), ("Nearest Neighbor", ygr)], logy=True)

    # tham lam mở rộng tới N lớn
    big_ns = [50, 100, 200] if not quick else [50, 100]
    print("  Tham lam với N lớn:")
    for n in big_ns:
        pts = [0]
        while len(pts) < n + 1:
            v = rng.randint(1, g.capacity - 1)
            if v not in pts:
                pts.append(v)
        m = build_cost_matrix(g, pts)
        t0 = time.perf_counter()
        _, c = tsp_nearest_neighbor(m, 0, True)
        print("    N=%d: %.5f s, chi phí %.1f" % (n, time.perf_counter() - t0, c))


def bench_knapsack(quick):
    print("\n[Benchmark Knapsack] DP vs tham lam vs vét cạn (tải trọng 500 kg, khối lượng 0.1-50 kg)")
    rng = random.Random(13)
    rows = []
    print("%5s | %10s | %10s | %10s | %s" % ("N", "DP (s)", "DP giá trị", "Greedy gt", "Vét cạn (s)"))
    ns = [10, 15, 20, 30, 100, 300] if not quick else [10, 20, 30, 100]
    for n in ns:
        orders = generate_orders(n, 500, seed=n)
        for o in orders:
            o.value = rng.randint(10, 100)
        t0 = time.perf_counter()
        sel, val, wt = knapsack_01(orders, 500)
        t_dp = time.perf_counter() - t0
        _, gval, _ = knapsack_greedy(orders, 500)
        t_bf = None
        if n <= 20:
            t0 = time.perf_counter()
            bf = knapsack_brute_force(orders, 500)
            t_bf = time.perf_counter() - t0
            if bf != val:
                print("  [LỖI] DP khác vét cạn:", val, bf)
        print("%5d | %10.4f | %10s | %10s | %s" % (n, t_dp, val, gval,
                                                   "-" if t_bf is None else "%.4f" % t_bf))
        rows.append((n, "%.6f" % t_dp, val, gval, "" if t_bf is None else "%.6f" % t_bf))
    write_csv("bench_knapsack.csv", ["N", "dp_s", "dp_value", "greedy_value", "bruteforce_s"], rows)

    # mô phỏng yêu cầu đề: xe 500 kg, 30 đơn, giao theo LIFO
    orders = generate_orders(30, 500, seed=3)
    for o in orders:
        o.weight = round(rng.uniform(5, 60), 1)
    sel, val, wt = knapsack_01(orders, 500)
    print("  30 đơn / xe 500 kg: chọn %d đơn, giá trị %s, khối lượng %.1f kg" % (len(sel), val, wt))


def bench_hash(quick):
    print("\n[Benchmark bảng băm] tra cứu và va chạm với mã đơn ngẫu nhiên")
    rng = random.Random(77)
    sizes = [1000, 10000, 100000] if not quick else [1000, 10000, 30000]
    print("%8s | %10s | %12s | %8s | %6s | %s" %
          ("N", "Bảng băm", "Tuyến tính", "tải α", "chuỗi", "va chạm"))
    rows = []
    xs = []
    y_h = []
    y_l = []
    last_stats = None
    for n in sizes:
        keys = []
        seen = CustomHashTable(1024)
        while len(keys) < n:
            k = "ORD_%d" % rng.randint(0, 10 * n)
            if seen.put(k, 1):
                keys.append(k)
        table = CustomHashTable(16)
        t0 = time.perf_counter()
        for i in range(n):
            table.put(keys[i], i)
        t_put = time.perf_counter() - t0
        lookups = 200
        probe = [keys[rng.randint(0, n - 1)] for _ in range(lookups)]
        t0 = time.perf_counter()
        for k in probe:
            table.get(k)
        t_hash = time.perf_counter() - t0
        t0 = time.perf_counter()
        for k in probe:                      # tìm tuyến tính trong mảng
            for x in keys:
                if x == k:
                    break
        t_lin = time.perf_counter() - t0
        st = table.bucket_stats()
        last_stats = st
        print("%8d | %10.5f | %12.4f | %8.3f | %6d | %d" %
              (n, t_hash, t_lin, st["load_factor"], st["longest_chain"], st["collisions"]))
        rows.append((n, "%.6f" % t_put, "%.6f" % t_hash, "%.6f" % t_lin,
                     "%.4f" % st["load_factor"], st["longest_chain"], st["collisions"], st["resizes"]))
        xs.append(n)
        y_h.append(t_hash)
        y_l.append(t_lin)
    write_csv("bench_hash.csv", ["N", "insert_s", "200_lookups_hash_s", "200_lookups_linear_s",
                                 "load_factor", "longest_chain", "collisions", "resizes"], rows)
    write_csv("hash_histogram.csv", ["chain_length", "buckets"],
              [(i, last_stats["histogram"][i]) for i in range(len(last_stats["histogram"]))])
    plot_series("bench_hash.png", "Tra cứu 200 mã đơn", "N đơn", "giây", xs,
                [("Bảng băm", y_h), ("Tuyến tính", y_l)], logy=True, logx=True)
    print("  Phân bố độ dài chuỗi (N lớn nhất):", last_stats["histogram"])


def run_benchmarks(quick, plots=True):
    print("\n=== BENCHMARK HIỆU NĂNG ===")
    global plot_series
    if not plots:
        plot_series = lambda *a, **k: None          # noqa: E731
    bench_dijkstra(quick)
    bench_order_queue(quick)
    bench_shipper(quick)
    bench_tsp(quick)
    bench_knapsack(quick)
    bench_hash(quick)
    print("\nĐã ghi số liệu vào thư mục %s/" % RESULTS_DIR)


if __name__ == "__main__":
    ok = run_all_tests()
    if "--no-bench" not in sys.argv:
        run_benchmarks("--quick" in sys.argv, "--no-plot" not in sys.argv)
    sys.exit(0 if ok else 1)