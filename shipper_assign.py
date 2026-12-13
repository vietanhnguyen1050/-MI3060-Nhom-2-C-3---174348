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
