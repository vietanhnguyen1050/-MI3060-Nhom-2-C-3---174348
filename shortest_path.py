"""
shortest_path.py - NHIỆM VỤ 02: Đường ngắn nhất kho -> khách (Dijkstra + Min-Heap tự cài đặt)

Nội dung:
  - CustomMinHeap            : heap nhị phân nhỏ nhất, tự cài đặt bằng mảng (KHÔNG dùng heapq)
  - dijkstra                 : Dijkstra dùng Min-Heap + "xóa lười", O((V + E) log V)
  - dijkstra_linear          : Dijkstra duyệt mảng tuyến tính, O(V^2) (chỉ để so sánh hiệu năng)
  - reconstruct_path         : truy vết đường đi từ bảng `previous`
  - find_shortest_path       : (path, total_distance) giữa hai đỉnh
  - print_path               : in đường đi dạng "Kho -> A -> B (Tổng: 5.2 km)"

Mã giả Dijkstra:
    dist[*] = INF; dist[s] = 0; heap.push(0, s)
    while heap không rỗng:
        (d, u) = heap.pop()
        if u đã chốt: continue          # bản ghi cũ (xóa lười)
        chốt u
        for mỗi cạnh (u, v, w):
            if d + w < dist[v]:  dist[v] = d + w;  prev[v] = u;  heap.push(dist[v], v)

Tính đúng đắn: do w >= 0, khi u được rút ra khỏi heap thì dist[u] đã là khoảng cách ngắn nhất
(mọi đường đi qua đỉnh chưa chốt đều có độ dài >= d).
"""

INF = float("inf")

class CustomMinHeap:
    """Min-Heap nhị phân lưu các cặp (priority, item) trong mảng.

    Cha tại i, con trái 2i+1, con phải 2i+2.
    push / pop: O(log n);  peek / is_empty: O(1).
    """

    def __init__(self):
        self.heap = []
        self.size = 0

    def push(self, priority, item):
        self.heap.append((priority, item))
        self.size += 1
        self._sift_up(self.size - 1)

    def pop(self):
        """Lấy phần tử có priority nhỏ nhất. Trả về (priority, item)."""
        if self.size == 0:
            raise IndexError("CustomMinHeap rỗng")
        heap = self.heap
        top = heap[0]
        last = heap.pop()
        self.size -= 1
        if self.size > 0:
            heap[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        if self.size == 0:
            raise IndexError("CustomMinHeap rỗng")
        return self.heap[0]

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size

    def _sift_up(self, idx):
        heap = self.heap
        item = heap[idx]
        while idx > 0:
            parent = (idx - 1) // 2
            if item[0] < heap[parent][0]:
                heap[idx] = heap[parent]
                idx = parent
            else:
                break
        heap[idx] = item

    def _sift_down(self, idx):
        heap = self.heap
        n = self.size
        item = heap[idx]
        while True:
            left = 2 * idx + 1
            if left >= n:
                break
            right = left + 1
            smallest = left
            if right < n and heap[right][0] < heap[left][0]:
                smallest = right
            if heap[smallest][0] < item[0]:
                heap[idx] = heap[smallest]
                idx = smallest
            else:
                break
        heap[idx] = item


def dijkstra(graph, start_vertex, target=None):
    """Dijkstra đơn nguồn với Min-Heap. O((V + E) log V).

    target: nếu cho trước thì dừng sớm ngay khi chốt được đỉnh đó.
    Trả về (distances, previous_nodes), cả hai là mảng độ dài graph.capacity:
        distances[v] = khoảng cách ngắn nhất (INF nếu không tới được)
        previous_nodes[v] = đỉnh đứng trước v trên đường ngắn nhất (-1 nếu không có)
    """
    if not graph.has_vertex(start_vertex):
        raise ValueError("Đỉnh xuất phát %s không tồn tại" % start_vertex)
    n = graph.capacity
    dist = [INF] * n
    prev = [-1] * n
    done = [False] * n
    dist[start_vertex] = 0
    heap = CustomMinHeap()
    heap.push(0, start_vertex)
    while not heap.is_empty():
        d, u = heap.pop()
        if done[u]:
            continue
        done[u] = True
        if u == target:
            break
        e = graph.get_neighbors(u)
        while e is not None:
            v = e.target
            nd = d + e.weight
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
                heap.push(nd, v)
            e = e.next
    return dist, prev


def dijkstra_linear(graph, start_vertex, target=None):
    """Dijkstra tìm đỉnh nhỏ nhất bằng quét mảng: O(V^2). Dùng để so sánh với bản Min-Heap."""
    if not graph.has_vertex(start_vertex):
        raise ValueError("Đỉnh xuất phát %s không tồn tại" % start_vertex)
    n = graph.capacity
    dist = [INF] * n
    prev = [-1] * n
    done = [False] * n
    dist[start_vertex] = 0
    for _ in range(n):
        u = -1
        best = INF
        for i in range(n):
            if not done[i] and dist[i] < best:
                best = dist[i]
                u = i
        if u == -1:
            break
        done[u] = True
        if u == target:
            break
        e = graph.get_neighbors(u)
        while e is not None:
            v = e.target
            nd = best + e.weight
            if nd < dist[v]:
                dist[v] = nd
                prev[v] = u
            e = e.next
    return dist, prev


def reconstruct_path(previous_nodes, source, target):
    """Truy vết ngược từ target về source rồi đảo danh sách. O(độ dài đường đi).

    Trả về [] nếu không có đường đi.
    """
    if source == target:
        return [source]
    if previous_nodes[target] == -1:
        return []
    path = []
    cur = target
    while cur != -1:
        path.append(cur)
        if cur == source:
            break
        cur = previous_nodes[cur]
    if path[-1] != source:
        return []
    # đảo ngược tại chỗ (không dùng reversed()/reverse())
    i, j = 0, len(path) - 1
    while i < j:
        path[i], path[j] = path[j], path[i]
        i += 1
        j -= 1
    return path


def find_shortest_path(graph, start_vertex, end_vertex):
    """Trả về (path_list, total_distance); ([], INF) nếu không có đường."""
    dist, prev = dijkstra(graph, start_vertex, target=end_vertex)
    if dist[end_vertex] == INF:
        return [], INF
    return reconstruct_path(prev, start_vertex, end_vertex), dist[end_vertex]


def print_path(path_list, total_distance, graph=None, unit="km"):
    """In 'Kho -> Ngã tư B -> Khách C (Tổng: 5.2 km)'."""
    if not path_list:
        print("Không có đường đi")
        return
    names = []
    for v in path_list:
        names.append(graph.get_name(v) if graph is not None else str(v))
    print("%s (Tổng: %.2f %s)" % (" -> ".join(names), total_distance, unit))

def run_tests(verbose=True):
    """
    Kiểm thử Dijkstra: đúng trên đồ thị nhỏ (tính tay), 
    khớp bản tuyến tính, heap đúng thứ tự."""
    import random
    from graph import Graph
    from graph import build_small_map, generate_grid_map
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    rng = random.Random(1)
    h = CustomMinHeap()
    vals = [rng.randint(0, 1000) for _ in range(500)]
    for v in vals:
        h.push(v, v)
    out = []
    while not h.is_empty():
        out.append(h.pop()[0])
    check(len(out) == 500 and all(out[i] <= out[i + 1] for i in range(499)), "Min-Heap pop tăng dần")

    g = build_small_map()
    path, d = find_shortest_path(g, 0, 7)
    check(d == 17.0 and path == [0, 2, 1, 3, 4, 5, 7], "đường ngắn nhất 0->7 = 17 (tính tay)")
    dist, _ = dijkstra(g, 0)
    check(dist[3] == 8.0 and dist[4] == 10.0, "khoảng cách tới đỉnh 3, 4")
    check(find_shortest_path(g, 3, 3) == ([3], 0), "nguồn trùng đích")

    iso = Graph()
    iso.add_vertex(0)
    iso.add_vertex(1)
    check(find_shortest_path(iso, 0, 1) == ([], INF), "không có đường đi")

    big = generate_grid_map(15, 15, seed=3)
    same = True
    for s in (0, 17, 100, 224):
        d1, _ = dijkstra(big, s)
        d2, _ = dijkstra_linear(big, s)
        for i in range(big.capacity):
            if abs(d1[i] - d2[i]) > 1e-9:
                same = False
    check(same, "Min-Heap và bản tuyến tính cho cùng kết quả")

    big.update_edge_weight(0, 1, 1000.0)       # tắc đường -> đường đi phải thay đổi
    p2, d2 = find_shortest_path(big, 0, 1)
    check(d2 < 1000.0 and p2 != [0, 1], "né đoạn đường bị tắc")
    if verbose:
        print("shortest_path:", "ĐẠT" if ok else "CÓ LỖI")
    return ok
