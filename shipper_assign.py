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

# ---------------------------------------------------------------- Dijkstra 1 lần
def find_nearest_shipper_dijkstra(graph, pickup_location, shippers_list, reverse_graph=None):
    sg = _search_graph(graph, reverse_graph)
    dist, parent = dijkstra(sg, pickup_location)   # tính tới mọi đỉnh

    best = None
    best_dist = INF
    for s in shippers_list:
        if s.is_available and dist[s.current_location] < best_dist:
            best = s
            best_dist = dist[s.current_location]

    if best is None:
        return None, [], INF
    path = _path_to_pickup(parent, best.current_location, pickup_location)
    return best, path, best_dist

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
