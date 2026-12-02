"""
main.py - Chạy toàn bộ hệ thống điều phối giao hàng (End-to-End) trên một CƠ SỞ DỮ LIỆU đầu vào.

Cách dùng:
    python main.py orders.csv                    # nạp CSDL đơn hàng từ file CSV
    python main.py orders.csv --map data/map_large.txt --shippers 5 --capacity 100 \\
                              --batch 10 --warehouse 0 --report results/report.csv

CSV đơn hàng: order_id,created_time,priority_level,delivery_deadline,weight,volume,destination
              [,pickup_location][,value]      (destination là id đỉnh hoặc tên địa điểm trong bản đồ)

Luồng xử lý mỗi vòng (chuyến):
  1. order_queue    : rút tối đa `batch` đơn (hỏa tốc/nhanh trước, rồi tiêu chuẩn)
  2. shipper_assign : Dijkstra dừng sớm từ kho -> shipper rảnh gần nhất nhận chuyến
  3. truck_loading  : Knapsack 0/1 chọn đơn vừa tải trọng; đơn thừa trả lại hàng đợi
  4. route_planner  : TSP (DP nếu <= 12 điểm, tham lam nếu nhiều hơn) cho các đơn đã chọn
  5. truck_loading  : xếp vào Stack theo thứ tự ngược lộ trình, giao bằng pop (LIFO)
  6. order_tracking : mọi bước cập nhật trạng thái vào bảng băm + danh sách liên kết lịch sử
(Khác sơ đồ gốc một chút: chọn đơn bằng Knapsack TRƯỚC khi lập lộ trình để lộ trình không chứa
điểm dừng của đơn bị loại.)
"""
import os
import sys

from graph import Graph, INF
from shortest_path import dijkstra
from order_queue import OrderDispatcher, load_orders_csv
from shipper_assign import (find_nearest_shipper_dijkstra, assign_order_to_shipper,
                            release_shipper, generate_shippers)
from route_planner import plan_multi_stop_route
from truck_loading import (CustomStack, knapsack_01, load_truck_for_route, deliver_next_stop)
from order_tracking import OrderTrackingSystem, STATUS_FLOW

MINUTES_PER_KM = 2.0   # ~30 km/h


def run_pipeline(graph, orders, warehouse=0, n_shippers=5, capacity=100.0, batch_size=10,
                 verbose=True, report_path=None):
    """Chạy hệ thống trên danh sách `orders` và bản đồ `graph`. Trả về dict thống kê + hệ thống tracking."""
    tracking = OrderTrackingSystem()
    dispatcher = OrderDispatcher()
    clock = 0
    for o in orders:
        if o.created_time > clock:
            clock = o.created_time
    shippers = generate_shippers(graph, n_shippers)
    rev = graph.reversed()
    dist_from_wh, _ = dijkstra(graph, warehouse)

    # --- tiếp nhận đơn
    accepted = 0
    for o in orders:
        if tracking.table.contains(o.order_id):
            if verbose:
                print("  [bỏ qua] mã đơn trùng:", o.order_id)
            continue
        tracking.create_order(o.order_id, "KH tại nút %s" % o.destination, o, o.created_time)
        if not graph.has_vertex(o.destination) or dist_from_wh[o.destination] == INF:
            tracking.update_order_status(o.order_id, "FAILED", "Điểm giao không tới được", "main",
                                         clock)
        elif o.weight > capacity:
            tracking.update_order_status(o.order_id, "FAILED", "Vượt tải trọng xe", "main", clock)
        else:
            dispatcher.add_order(o)
            tracking.update_order_status(o.order_id, "QUEUED", "Vào hàng đợi", "order_queue",
                                         o.created_time)
            accepted += 1
    if verbose:
        print("Tiếp nhận %d đơn (%d hợp lệ vào hàng đợi), %d shipper, tải trọng xe %.0f kg" %
              (len(orders), accepted, n_shippers, capacity))

    trips = 0
    total_km = 0.0
    while not dispatcher.is_empty():
        trips += 1
        batch = []
        while not dispatcher.is_empty() and len(batch) < batch_size:
            batch.append(dispatcher.get_next_order())

        # shipper gần kho nhất
        shipper, _, d_to_wh = find_nearest_shipper_dijkstra(graph, warehouse, shippers, rev)
        if shipper is None:
            for s in shippers:
                release_shipper(s)
            shipper, _, d_to_wh = find_nearest_shipper_dijkstra(graph, warehouse, shippers, rev)
        if shipper is None:
            for o in batch:
                tracking.update_order_status(o.order_id, "FAILED", "Không có shipper", "main", clock)
            continue

        # chọn đơn theo tải trọng
        selected, value, weight = knapsack_01(batch, capacity)
        if not selected:
            selected = [batch[0]]
        chosen_ids = [o.order_id for o in selected]
        for o in batch:
            if o.order_id not in chosen_ids:
                dispatcher.add_order(o)          # trả lại hàng đợi, chờ chuyến sau

        trip_clock = clock + d_to_wh * MINUTES_PER_KM * 60
        for o in selected:
            tracking.update_order_status(o.order_id, "ASSIGNED", "Giao cho %s" % shipper.shipper_id,
                                         "shipper_assign", trip_clock, shipper_id=shipper.shipper_id)
        assign_order_to_shipper(selected[0], shipper)
        shipper.current_order = "chuyến %d" % trips

        # lộ trình + xếp xe
        stops = [o.destination for o in selected]
        plan = plan_multi_stop_route(graph, warehouse, stops, return_to_warehouse=True)
        truck = CustomStack()
        ordered = load_truck_for_route(truck, selected, plan.stop_order)
        for o in ordered:
            tracking.update_order_status(o.order_id, "LOADED", "Xếp lên xe (LIFO)", "truck_loading",
                                         trip_clock)
        for o in ordered:
            tracking.update_order_status(o.order_id, "IN_TRANSIT", "Xuất phát từ kho", "route_planner",
                                         trip_clock)
        if verbose:
            print("\nChuyến %d | %s | %d/%d đơn | %.1f kg | giá trị %s | %s | %.2f km" %
                  (trips, shipper.shipper_id, len(selected), len(batch), weight, value,
                   plan.method, plan.total_cost))
            print("  Lộ trình:", " -> ".join(["kho"] + [str(v) for v in plan.stop_order] + ["kho"]))

        # giao hàng: pop theo LIFO, tính thời điểm đến từng điểm
        prev_idx = 0
        cum = 0.0
        while not truck.is_empty():
            o = deliver_next_stop(truck)
            j = 0
            for k in range(len(plan.points)):
                if plan.points[k] == o.destination:
                    j = k
            cum += plan.cost_matrix[prev_idx][j]
            prev_idx = j
            arrive = trip_clock + cum * MINUTES_PER_KM * 60
            late = o.delivery_deadline > 0 and arrive > o.delivery_deadline
            tracking.update_order_status(o.order_id, "DELIVERED",
                                         "Giao tại nút %s%s" % (o.destination,
                                                                 " (TRỄ hạn)" if late else ""),
                                         shipper.shipper_id, arrive)
        total_km += plan.total_cost
        clock = trip_clock + plan.total_cost * MINUTES_PER_KM * 60
        release_shipper(shipper, warehouse)

    counts = tracking.count_by_status()
    summary = {"orders": len(orders), "trips": trips, "total_km": total_km, "tracking": tracking,
               "delivered": counts[_idx("DELIVERED")], "failed": counts[_idx("FAILED")]}
    if verbose:
        print("\n===== TỔNG KẾT =====")
        print("Số chuyến: %d | Tổng quãng đường: %.2f km" % (trips, total_km))
        for i in range(len(STATUS_FLOW)):
            if counts[i]:
                print("  %-10s %d" % (STATUS_FLOW[i], counts[i]))
    if report_path:
        folder = os.path.dirname(report_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write("order_id,status,shipper_id,events\n")
            for o in orders:
                t = tracking.track_order(o.order_id)
                if t is not None:
                    f.write("%s,%s,%s,%d\n" % (o.order_id, t.history.current_status(),
                                                t.shipper_id or "", t.history.size))
        if verbose:
            print("Đã ghi báo cáo:", report_path)
    return summary


def _idx(status):
    for i in range(len(STATUS_FLOW)):
        if STATUS_FLOW[i] == status:
            return i
    return -1


def _parse_args(argv):
    opts = {"orders": None, "map": "data/map_large.txt", "shippers": 5, "capacity": 100.0,
            "batch": 10, "warehouse": 0, "report": None}
    i = 1
    while i < len(argv):
        a = argv[i]
        if a.startswith("--") and a[2:] in opts and i + 1 < len(argv):
            key = a[2:]
            val = argv[i + 1]
            if key in ("shippers", "batch", "warehouse"):
                val = int(val)
            elif key == "capacity":
                val = float(val)
            opts[key] = val
            i += 2
        elif not a.startswith("--") and opts["orders"] is None:
            opts["orders"] = a
            i += 1
        else:
            print("Tham số không hợp lệ:", a)
            print(__doc__)
            sys.exit(2)
    return opts


def main(argv):
    opts = _parse_args(argv)
    if not opts["orders"]:
        print("Thiếu CSDL đơn hàng. Cách dùng: python main.py <orders.csv> [--map file_ban_do.txt] ...")
        print(__doc__)
        return 2
    if not os.path.exists(opts["orders"]):
        print("Không thấy file đơn hàng:", opts["orders"])
        return 2
    if not os.path.exists(opts["map"]):
        print("Không thấy file bản đồ:", opts["map"], "(dùng --map <file> để chỉ định)")
        return 2
    graph = Graph().load_from_file(opts["map"])
    print("Bản đồ %s: |V|=%d, |E|=%d, liên thông=%s" %
          (opts["map"], graph.num_vertices, graph.num_edges, graph.is_connected()))
    if not graph.has_vertex(opts["warehouse"]):
        print("Kho (đỉnh %d) không tồn tại trong bản đồ." % opts["warehouse"])
        return 1
    orders = load_orders_csv(opts["orders"], graph)
    print("Đã nạp %d đơn từ %s" % (len(orders), opts["orders"]))
    if not orders:
        print("Không có đơn hợp lệ để xử lý.")
        return 1
    result = run_pipeline(graph, orders, opts["warehouse"], opts["shippers"], opts["capacity"],
                          opts["batch"], True, opts["report"])
    print("\nLịch sử mẫu của đơn đầu tiên:")
    result["tracking"].print_timeline(orders[0].order_id)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))