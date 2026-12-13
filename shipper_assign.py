"""
shipper_assign.py - NHIỆM VỤ 03: Phân công shipper gần nhất

Bài toán "1 điểm lấy hàng - K shipper": thay vì chạy Dijkstra K lần (từ từng shipper),
chạy MỘT lần từ điểm lấy hàng rồi dừng ngay khi chạm shipper rảnh đầu tiên (Early Exit).
  - BFS dừng sớm      : đồ thị không trọng số (đếm số chặng), O(V + E), dùng CustomQueue.
  - Dijkstra dừng sớm : đồ thị có trọng số, O((V' + E') log V), V' << V nhờ dừng sớm.
  - Dijkstra K lần    : phương án đối chứng, K * O((V + E) log V).

Với đồ thị có hướng, tìm "từ shipper tới điểm lấy hàng" tương đương tìm trên đồ thị ĐẢO CHIỀU
từ điểm lấy hàng; hàm sẽ tự đảo chiều (có thể truyền sẵn `reverse_graph` để khỏi tính lại).
Đồ thị vô hướng: đảo chiều chính là nó, không tốn thêm.

Tie-break: nhiều shipper rảnh cùng đỉnh -> chọn shipper đứng trước trong danh sách.
"""
import random
import time

from shortest_path import CustomMinHeap, dijkstra, reconstruct_path
from order_queue import Order

INF = float("inf")


class Shipper:
    def __init__(self, shipper_id, current_location, is_available=True):
        self.shipper_id = shipper_id
        self.current_location = current_location  # đỉnh đồ thị đang đứng
        self.is_available = is_available          # True = rảnh, False = đang giao
        self.current_order = None                 # mã đơn đang phụ trách

    def __str__(self):
        state = "rảnh" if self.is_available else "bận(%s)" % self.current_order
        return "%s @%s [%s]" % (self.shipper_id, self.current_location, state)


class Node:
    """Nút của hàng đợi liên kết."""

    def __init__(self, item):
        self.item = item
        self.next = None


class CustomQueue:
    """Hàng đợi FIFO bằng danh sách liên kết đơn, enqueue/dequeue/is_empty đều O(1)."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def enqueue(self, item):
        node = Node(item)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def dequeue(self):
        if self.head is None:
            raise IndexError("CustomQueue rỗng")
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return node.item

    def is_empty(self):
        return self.head is None

    def __len__(self):
        return self.size


# ---------------------------------------------------------------- tiện ích
def _search_graph(graph, reverse_graph):
    """Đồ thị dùng để lan truyền từ điểm lấy hàng."""
    if not graph.directed:
        return graph
    return reverse_graph if reverse_graph is not None else graph.reversed()


def _build_marker(graph, shippers_list):
    """marker[v] = shipper rảnh đầu tiên đứng tại v (hoặc None). O(V + K)."""
    marker = [None] * graph.capacity
    for s in shippers_list:
        if s.is_available and marker[s.current_location] is None:
            marker[s.current_location] = s
    return marker


def _path_to_pickup(parent, shipper_loc, pickup):
    """
    Đường từ vị trí shipper tới điểm lấy hàng, 
    đi theo con trỏ parent (đã hướng về pickup).
    """
    path = [shipper_loc]
    cur = shipper_loc
    while cur != pickup:
        cur = parent[cur]
        path.append(cur)
    return path


# ---------------------------------------------------------------- BFS
def find_nearest_shipper_bfs(graph, pickup_location, shippers_list, reverse_graph=None):
    """
    BFS dừng sớm: shipper rảnh có ÍT CHẶNG nhất tới pickup.
    Trả về (best_shipper, path_shipper_to_pickup, step_count); 
    (None, [], INF) nếu không có.
    """
    sg = _search_graph(graph, reverse_graph)
    marker = _build_marker(graph, shippers_list)
    n = graph.capacity
    visited = [False] * n
    parent = [-1] * n
    hops = [0] * n
    q = CustomQueue()
    q.enqueue(pickup_location)
    visited[pickup_location] = True
    while not q.is_empty():
        u = q.dequeue()
        if marker[u] is not None:                      # Early Exit
            return marker[u], _path_to_pickup(parent, u, pickup_location), hops[u]
        e = sg.get_neighbors(u)
        while e is not None:
            v = e.target
            if not visited[v]:
                visited[v] = True
                parent[v] = u
                hops[v] = hops[u] + 1
                q.enqueue(v)
            e = e.next
    return None, [], INF


# ---------------------------------------------------------------- Dijkstra 1 lần
def find_nearest_shipper_dijkstra(graph, pickup_location, shippers_list, reverse_graph=None):
    """
    Dijkstra từ pickup, dừng khi rút ra đỉnh có shipper rảnh.
    Trả về (best_shipper, path_shipper_to_pickup, total_distance); 
    (None, [], INF) nếu không có.
    """
    sg = _search_graph(graph, reverse_graph)
    marker = _build_marker(graph, shippers_list)
    n = graph.capacity
    dist = [INF] * n
    parent = [-1] * n
    done = [False] * n
    dist[pickup_location] = 0
    heap = CustomMinHeap()
    heap.push(0, pickup_location)
    while not heap.is_empty():
        d, u = heap.pop()
        if done[u]:
            continue
        done[u] = True
        if marker[u] is not None:                      # Early Exit
            return marker[u], _path_to_pickup(parent, u, pickup_location), d
        e = sg.get_neighbors(u)
        while e is not None:
            v = e.target
            nd = d + e.weight
            if nd < dist[v]:
                dist[v] = nd
                parent[v] = u
                heap.push(nd, v)
            e = e.next
    return None, [], INF


# ---------------------------------------------------------------- Dijkstra K lần (đối chứng)
def find_nearest_shipper_k_dijkstra(graph, pickup_location, shippers_list):
    """Phương án chậm: chạy Dijkstra từ từng shipper rảnh (dừng khi tới pickup)."""
    best = None
    best_dist = INF
    best_path = []
    for s in shippers_list:
        if not s.is_available:
            continue
        dist, prev = dijkstra(graph, s.current_location, target=pickup_location)
        if dist[pickup_location] < best_dist:
            best_dist = dist[pickup_location]
            best = s
            best_path = reconstruct_path(prev, s.current_location, pickup_location)
    return best, best_path, best_dist


# ---------------------------------------------------------------- gán đơn
def assign_order_to_shipper(order, shipper):
    """Shipper chuyển sang bận và nhận mã đơn."""
    shipper.is_available = False
    shipper.current_order = order.order_id


def release_shipper(shipper, new_location=None):
    """Shipper giao xong: rảnh trở lại (và đứng ở vị trí mới nếu có)."""
    shipper.is_available = True
    shipper.current_order = None
    if new_location is not None:
        shipper.current_location = new_location


def generate_shippers(graph, k, seed=7):
    rng = random.Random(seed)
    verts = graph.vertices()
    result = []
    for i in range(1, k + 1):
        result.append(Shipper("SHP_%03d" % i, verts[rng.randint(0, len(verts) - 1)]))
    return result


# ---------------------------------------------------------------- mô phỏng
def simulate_assignment(graph, n_orders=10, n_shippers=5, seed=11, verbose=True):
    """
    Phân công n_orders đơn cho n_shippers shipper rải rác trên bản đồ.
    Hết shipper rảnh thì coi như các shipper đang bận giao xong và 
    rảnh lại tại điểm lấy hàng.
    Trả về danh sách (order_id, shipper_id, khoảng_cách).
    """
    rng = random.Random(seed + 1000)   
    #Khác seed của shipper để vị trí đơn không trùng ngẫu nhiên
    verts = graph.vertices()
    shippers = generate_shippers(graph, n_shippers, seed)
    rev = graph.reversed()
    log = []
    if verbose:
        print("Shipper ban đầu:", ", ".join(str(s) for s in shippers))
    for i in range(1, n_orders + 1):
        pickup = verts[rng.randint(0, len(verts) - 1)]
        order = Order("ORD_%03d" % i, i, 1, 0, 1.0, 0.1, pickup, pickup_location=pickup)
        s, path, d = find_nearest_shipper_dijkstra(graph, pickup, shippers, rev)
        if s is None:
            if verbose:
                print("  (hết shipper rảnh -> chờ các shipper hoàn tất đơn)")
            for sh in shippers:
                if not sh.is_available:
                    release_shipper(sh, sh.current_location)
            s, path, d = find_nearest_shipper_dijkstra(graph, pickup, shippers, rev)
        assign_order_to_shipper(order, s)
        s.current_location = pickup  # sau khi lấy hàng, shipper đứng tại điểm lấy hàng
        log.append((order.order_id, s.shipper_id, d))
        if verbose:
            print("  %s lấy tại %-4s -> %s (cách %.2f, %d nút)" %
                  (order.order_id, pickup, s.shipper_id, d, len(path)))
    return log


def benchmark_one_vs_k(graph, k, queries=10, seed=3):
    """
    So sánh 'Dijkstra 1 lần từ pickup' và 'Dijkstra K lần'. 
    Trả về (t1, tk, khớp_kết_quả).
    """
    rng = random.Random(seed)
    verts = graph.vertices()
    shippers = generate_shippers(graph, k, seed)
    pickups = [verts[rng.randint(0, len(verts) - 1)] for _ in range(queries)]
    rev = graph.reversed()
    t0 = time.perf_counter()
    r1 = [find_nearest_shipper_dijkstra(graph, p, shippers, rev)[2] for p in pickups]
    t1 = time.perf_counter() - t0
    t0 = time.perf_counter()
    rk = [find_nearest_shipper_k_dijkstra(graph, p, shippers)[2] for p in pickups]
    tk = time.perf_counter() - t0
    same = True
    for i in range(queries):
        if abs(r1[i] - rk[i]) > 1e-9:
            same = False
    return t1, tk, same

def run_tests(verbose=True):
    """Kiểm thử phân công shipper: CustomQueue, BFS, Dijkstra 1 lần khớp Dijkstra K lần."""
    import random
    from graph import Graph
    from graph import generate_grid_map
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    q = CustomQueue()
    for i in range(5):
        q.enqueue(i)
    check(q.dequeue() == 0 and q.dequeue() == 1 and len(q) == 3, "CustomQueue FIFO")
    while not q.is_empty():
        q.dequeue()
    try:
        q.dequeue()
        check(False, "dequeue hàng rỗng phải lỗi")
    except IndexError:
        pass

    g = generate_grid_map(20, 20, seed=5)
    rng = random.Random(4)
    for trial in range(30):
        shippers = generate_shippers(g, 6, seed=trial)
        shippers[0].is_available = False
        pickup = rng.randint(0, g.capacity - 1)
        s1, p1, d1 = find_nearest_shipper_dijkstra(g, pickup, shippers)
        sk, pk, dk = find_nearest_shipper_k_dijkstra(g, pickup, shippers)
        sb, pb, hops = find_nearest_shipper_bfs(g, pickup, shippers)
        check(abs(d1 - dk) < 1e-9, "Dijkstra 1 lần = Dijkstra K lần (trial %d)" % trial)
        check(p1[0] == s1.current_location and p1[-1] == pickup, "đường đi từ shipper tới điểm lấy hàng")
        check(s1.is_available and sb.is_available, "chỉ chọn shipper rảnh")
        check(hops == len(pb) - 1, "số chặng BFS")

    check(find_nearest_shipper_dijkstra(g, 0, [])[0] is None, "không có shipper")
    busy = Shipper("X", 5, is_available=False)
    check(find_nearest_shipper_bfs(g, 0, [busy])[0] is None, "toàn shipper bận")

    on_spot = Shipper("S", 10)
    s, p, d = find_nearest_shipper_dijkstra(g, 10, [on_spot])
    check(s is on_spot and d == 0 and p == [10], "shipper đứng ngay điểm lấy hàng")
    order = Order("O1", 1, 1, 0, 1.0, 0.1, 10)
    assign_order_to_shipper(order, on_spot)
    check(not on_spot.is_available and on_spot.current_order == "O1", "assign_order_to_shipper")

    # đồ thị có hướng: phải đi theo chiều từ shipper tới pickup
    dg = Graph(directed=True)
    for i in range(4):
        dg.add_vertex(i)
    dg.add_edge(0, 1, 1.0)
    dg.add_edge(1, 2, 1.0)
    dg.add_edge(2, 3, 1.0)
    sh = [Shipper("A", 0), Shipper("B", 3)]
    s, p, d = find_nearest_shipper_dijkstra(dg, 2, sh)
    check(s.shipper_id == "A" and d == 2.0 and p == [0, 1, 2], "đồ thị có hướng (đảo chiều)")
    log = simulate_assignment(g, 10, 5, verbose=False)
    check(len(log) == 10, "mô phỏng 10 đơn / 5 shipper")
    if verbose:
        print("shipper_assign:", "ĐẠT" if ok else "CÓ LỖI")
    return ok
