"""
graph.py - NHIỆM VỤ 01: Cấu trúc đồ thị bản đồ giao hàng (Graph Model)

Đồ thị có trọng số G = (V, E, W) biểu diễn bằng DANH SÁCH KỀ tự cài đặt:
  - Mỗi đỉnh u giữ con trỏ `head` tới một danh sách liên kết đơn các `Edge`.
  - Không dùng networkx / collections / heapq.

Đỉnh được định danh bằng số nguyên không âm (0, 1, 2, ...) để truy cập mảng O(1);
tên địa điểm (ví dụ "Kho trung tam") lưu kèm trong mảng `_names`.

Độ phức tạp (V = số đỉnh, E = số cạnh, deg(u) = bậc của u):
    add_vertex            O(1) khấu hao
    add_edge              O(1)   (chèn đầu danh sách, KHÔNG kiểm tra cạnh trùng)
    get_neighbors         O(1) trả về đầu danh sách, duyệt hết O(deg(u))
    get_weight            O(deg(u))
    update_edge_weight    O(deg(u)) (+ O(deg(v)) nếu vô hướng)
    remove_edge           O(deg(u)) (+ O(deg(v)) nếu vô hướng)
    remove_vertex         O(V + E)
    load_from_file        O(V + E)
    is_connected          O(V + E)
    Bộ nhớ                O(V + E)

Định dạng file bản đồ (.txt):
    # dòng bắt đầu bằng '#' là chú thích
    DIRECTED 0                 (0 = vô hướng, 1 = có hướng; mặc định 0)
    V <id> <tên địa điểm>      (tên có thể bỏ trống)
    E <u> <v> <trọng số> <tên đường>   (tên đường có thể bỏ trống)
"""

INF = float("inf")


class Edge:
    """Một cạnh (cung) u -> target, là nút của danh sách liên kết đơn."""

    __slots__ = ("target", "weight", "road_name", "next")

    def __init__(self, target, weight, road_name="", next_edge=None):
        self.target = target        # đỉnh đích
        self.weight = weight        # trọng số (km hoặc phút)
        self.road_name = road_name  # tên đường / thông tin phụ
        self.next = next_edge       # cạnh kế tiếp trong danh sách kề của u


class Graph:
    """Đồ thị có trọng số (vô hướng hoặc có hướng) dạng danh sách kề."""

    def __init__(self, directed=False):
        self.directed = directed
        self._adj = []        # _adj[u] = Edge đầu danh sách kề của u (hoặc None)
        self._exists = []     # _exists[u] = True nếu đỉnh u tồn tại
        self._names = []      # tên địa điểm của đỉnh u
        self.num_vertices = 0  # số đỉnh đang tồn tại
        self.num_edges = 0     # số cạnh logic (cạnh vô hướng chỉ tính 1)

    # ------------------------------------------------------------ đỉnh
    @property
    def capacity(self):
        """Giá trị id lớn nhất + 1 (kích thước các mảng dist/parent của thuật toán)."""
        return len(self._adj)

    def add_vertex(self, vertex_id, name=""):
        """Thêm đỉnh. O(1) khấu hao. Trả về True nếu là đỉnh mới."""
        if not isinstance(vertex_id, int) or vertex_id < 0:
            raise ValueError("vertex_id phải là số nguyên không âm")
        while len(self._adj) <= vertex_id:
            self._adj.append(None)
            self._exists.append(False)
            self._names.append("")
        if self._exists[vertex_id]:
            if name:
                self._names[vertex_id] = name
            return False
        self._exists[vertex_id] = True
        self._names[vertex_id] = name
        self.num_vertices += 1
        return True

    def has_vertex(self, u):
        return isinstance(u, int) and 0 <= u < len(self._adj) and self._exists[u]

    def get_name(self, u):
        """Tên địa điểm; nếu không có tên trả về chính id dạng chuỗi."""
        if self.has_vertex(u) and self._names[u]:
            return self._names[u]
        return str(u)

    def find_vertex_by_name(self, name):
        """Tìm đỉnh theo tên (duyệt tuyến tính O(V)). Trả về -1 nếu không có."""
        for u in range(len(self._adj)):
            if self._exists[u] and self._names[u] == name:
                return u
        return -1

    def vertices(self):
        """Danh sách id các đỉnh đang tồn tại. O(V)."""
        result = []
        for u in range(len(self._adj)):
            if self._exists[u]:
                result.append(u)
        return result

    def remove_vertex(self, u):
        """Xóa đỉnh u cùng mọi cạnh liên quan. O(V + E). Trả về True nếu xóa được."""
        if not self.has_vertex(u):
            return False
        # cung đi ra từ u
        out_arcs = 0
        e = self._adj[u]
        while e is not None:
            out_arcs += 1
            e = e.next
        # cung đi vào u (quét mọi đỉnh khác)
        in_arcs = 0
        for w in range(len(self._adj)):
            if w != u and self._exists[w]:
                in_arcs += self._remove_arcs(w, u)
        self._adj[u] = None
        self._exists[u] = False
        self._names[u] = ""
        self.num_vertices -= 1
        if self.directed:
            self.num_edges -= out_arcs + in_arcs
        else:
            self.num_edges -= out_arcs   # mỗi cạnh vô hướng đếm qua cung u -> t
        return True

    # ------------------------------------------------------------ cạnh
    def add_edge(self, u, v, weight, road_name=""):
        """Thêm cạnh u-v (hoặc u->v nếu có hướng). O(1).

        Không kiểm tra cạnh trùng (cho phép đường song song); trọng số phải >= 0.
        """
        if not self.has_vertex(u) or not self.has_vertex(v):
            raise ValueError("Đỉnh %s hoặc %s chưa tồn tại" % (u, v))
        if weight < 0:
            raise ValueError("Trọng số phải không âm (Dijkstra yêu cầu w >= 0)")
        self._adj[u] = Edge(v, weight, road_name, self._adj[u])
        if not self.directed and u != v:
            self._adj[v] = Edge(u, weight, road_name, self._adj[v])
        self.num_edges += 1

    def _remove_arcs(self, u, v):
        """Xóa mọi cung u -> v. Trả về số cung đã xóa. O(deg(u))."""
        removed = 0
        prev = None
        e = self._adj[u]
        while e is not None:
            if e.target == v:
                if prev is None:
                    self._adj[u] = e.next
                else:
                    prev.next = e.next
                removed += 1
            else:
                prev = e
            e = e.next
        return removed

    def remove_edge(self, u, v):
        """Xóa mọi cạnh u-v (cả chiều ngược nếu vô hướng). Trả về số cạnh logic đã xóa."""
        if not self.has_vertex(u) or not self.has_vertex(v):
            return 0
        removed = self._remove_arcs(u, v)
        if not self.directed and u != v:
            self._remove_arcs(v, u)
        self.num_edges -= removed
        return removed

    def get_neighbors(self, u):
        """Trả về Edge đầu danh sách kề của u (None nếu không có).

        Cách duyệt:  e = g.get_neighbors(u);  while e: ...; e = e.next
        """
        return self._adj[u]

    def neighbors_list(self, u):
        """Tiện ích gỡ lỗi: danh sách [(v, weight), ...]. O(deg(u))."""
        result = []
        e = self._adj[u]
        while e is not None:
            result.append((e.target, e.weight))
            e = e.next
        return result

    def degree(self, u):
        d = 0
        e = self._adj[u]
        while e is not None:
            d += 1
            e = e.next
        return d

    def get_weight(self, u, v):
        """Trọng số nhỏ nhất của các cạnh u -> v; INF nếu không có. O(deg(u))."""
        if not self.has_vertex(u):
            return INF
        best = INF
        e = self._adj[u]
        while e is not None:
            if e.target == v and e.weight < best:
                best = e.weight
            e = e.next
        return best

    def has_edge(self, u, v):
        return self.get_weight(u, v) != INF

    def _set_weight(self, u, v, new_weight):
        count = 0
        e = self._adj[u]
        while e is not None:
            if e.target == v:
                e.weight = new_weight
                count += 1
            e = e.next
        return count

    def update_edge_weight(self, u, v, new_weight):
        """Cập nhật trọng số động (kẹt xe / thông thoáng). O(deg(u) + deg(v)).

        Trả về True nếu tìm thấy cạnh.
        """
        if new_weight < 0:
            raise ValueError("Trọng số phải không âm")
        if not self.has_vertex(u) or not self.has_vertex(v):
            return False
        found = self._set_weight(u, v, new_weight)
        if not self.directed and u != v:
            self._set_weight(v, u, new_weight)
        return found > 0

    def reversed(self):
        """Đồ thị đảo chiều mọi cung. Vô hướng: trả về chính nó. O(V + E)."""
        if not self.directed:
            return self
        rg = Graph(directed=True)
        for u in range(len(self._adj)):
            if self._exists[u]:
                rg.add_vertex(u, self._names[u])
        for u in range(len(self._adj)):
            if self._exists[u]:
                e = self._adj[u]
                while e is not None:
                    rg.add_edge(e.target, u, e.weight, e.road_name)
                    e = e.next
        return rg

    # ------------------------------------------------------------ liên thông
    def count_components(self):
        """Số thành phần liên thông (với đồ thị có hướng: liên thông yếu). O(V + E)."""
        n = len(self._adj)
        rev = self.reversed() if self.directed else None
        visited = [False] * n
        components = 0
        for s in range(n):
            if not self._exists[s] or visited[s]:
                continue
            components += 1
            queue = [s]          # hàng đợi mảng + chỉ số đầu: dequeue O(1)
            visited[s] = True
            head = 0
            while head < len(queue):
                u = queue[head]
                head += 1
                e = self._adj[u]
                while e is not None:
                    if not visited[e.target]:
                        visited[e.target] = True
                        queue.append(e.target)
                    e = e.next
                if rev is not None:
                    e = rev._adj[u]
                    while e is not None:
                        if not visited[e.target]:
                            visited[e.target] = True
                            queue.append(e.target)
                        e = e.next
        return components

    def is_connected(self):
        """True nếu bản đồ liên thông (không có vùng bị cô lập)."""
        return self.count_components() <= 1

    # ------------------------------------------------------------ file I/O
    def load_from_file(self, filepath):
        """Đọc đồ thị từ file .txt (xem định dạng ở đầu file). O(V + E)."""
        self.__init__(self.directed)
        pending_edges = []
        with open(filepath, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line[0] == "#":
                    continue
                parts = line.split()
                tag = parts[0]
                if tag == "DIRECTED":
                    self.directed = (parts[1] == "1")
                elif tag == "V":
                    name = " ".join(parts[2:]).replace("_", " ")
                    self.add_vertex(int(parts[1]), name)
                elif tag == "E":
                    road = " ".join(parts[4:]).replace("_", " ")
                    pending_edges.append((int(parts[1]), int(parts[2]), float(parts[3]), road))
        # thêm cạnh sau khi đã biết hướng và đủ đỉnh
        for (u, v, w, road) in pending_edges:
            self.add_edge(u, v, w, road)
        return self

    def save_to_file(self, filepath):
        """Ghi đồ thị ra file .txt cùng định dạng. O(V + E)."""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("# Ban do giao hang: V = dinh, E = canh (u v trong_so ten_duong)\n")
            f.write("DIRECTED %d\n" % (1 if self.directed else 0))
            for u in range(len(self._adj)):
                if self._exists[u]:
                    f.write("V %d %s\n" % (u, self._names[u].replace(" ", "_")))
            for u in range(len(self._adj)):
                if not self._exists[u]:
                    continue
                e = self._adj[u]
                while e is not None:
                    if self.directed or u <= e.target:   # vô hướng: ghi mỗi cạnh một lần
                        f.write("E %d %d %s %s\n" % (u, e.target, repr(e.weight),
                                                    e.road_name.replace(" ", "_")))
                    e = e.next

    # ------------------------------------------------------------ hiển thị
    def display(self, max_vertices=20):
        """In danh sách kề (tối đa max_vertices đỉnh đầu) phục vụ gỡ lỗi."""
        kind = "có hướng" if self.directed else "vô hướng"
        print("Đồ thị %s: |V|=%d, |E|=%d" % (kind, self.num_vertices, self.num_edges))
        shown = 0
        for u in range(len(self._adj)):
            if not self._exists[u]:
                continue
            if shown >= max_vertices:
                print("  ... (còn %d đỉnh nữa)" % (self.num_vertices - shown))
                break
            items = ""
            e = self._adj[u]
            while e is not None:
                items += " -> %s(%.2f)" % (self.get_name(e.target), e.weight)
                e = e.next
            print("  [%d] %s:%s" % (u, self.get_name(u), items if items else " (không có cạnh)"))
            shown += 1

# ---------------------------------------------------------------- sinh bản đồ mẫu (phục vụ kiểm thử)
def generate_grid_map(rows, cols, diag_prob=0.8, seed=1, directed=False):
    """Bản đồ lưới rows x cols (id = r * cols + c) + đường chéo ngẫu nhiên. Đỉnh 0 là kho.

    32x32, diag_prob=0.8 -> 1024 đỉnh, ~3100 cạnh.
    """
    import random
    rng = random.Random(seed)
    g = Graph(directed=directed)
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            g.add_vertex(u, "Kho trung tam" if u == 0 else "Nut %d" % u)
    for r in range(rows):
        for c in range(cols):
            u = r * cols + c
            if c + 1 < cols:
                g.add_edge(u, u + 1, round(rng.uniform(0.3, 3.0), 2), "Duong %d-%d" % (u, u + 1))
            if r + 1 < rows:
                g.add_edge(u, u + cols, round(rng.uniform(0.3, 3.0), 2), "Duong %d-%d" % (u, u + cols))
            if r + 1 < rows and c + 1 < cols and rng.random() < diag_prob:
                g.add_edge(u, u + cols + 1, round(rng.uniform(0.5, 4.5), 2), "Duong cheo %d" % u)
            if r + 1 < rows and c > 0 and rng.random() < diag_prob * 0.5:
                g.add_edge(u, u + cols - 1, round(rng.uniform(0.5, 4.5), 2), "Duong cheo2 %d" % u)
    return g


def build_small_map():
    """Bản đồ 8 đỉnh kiểm tra bằng tay: đường ngắn nhất 0 -> 7 dài 17 (0-2-1-3-4-5-7)."""
    g = Graph()
    names = ["Kho", "Nga tu A", "Nga tu B", "Nga tu C", "Nga tu D",
             "Nga tu E", "Khach F", "Khach G"]
    for i in range(8):
        g.add_vertex(i, names[i])
    edges = [(0, 1, 4), (0, 2, 2), (1, 2, 1), (1, 3, 5), (2, 3, 8), (2, 4, 10),
             (3, 4, 2), (3, 5, 6), (4, 5, 3), (4, 6, 7), (5, 7, 4), (6, 7, 1)]
    for (u, v, w) in edges:
        g.add_edge(u, v, float(w), "Duong %d-%d" % (u, v))
    return g


def run_tests(verbose=True):
    """Kiểm thử đồ thị: thêm/xóa, cập nhật trọng số, liên thông, đọc/ghi file. Trả về True nếu đạt."""
    import os
    import tempfile
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    g = Graph()
    for i in range(5):
        g.add_vertex(i, "N%d" % i)
    g.add_edge(0, 1, 2.0, "a")
    g.add_edge(1, 2, 3.0, "b")
    g.add_edge(2, 3, 1.0, "c")
    check(g.num_vertices == 5 and g.num_edges == 3, "đếm đỉnh/cạnh")
    check(g.get_weight(1, 0) == 2.0 and g.get_weight(0, 3) == INF, "get_weight")
    check(g.degree(1) == 2, "bậc đỉnh")
    check(g.count_components() == 2 and not g.is_connected(), "phát hiện đỉnh cô lập")
    check(g.update_edge_weight(0, 1, 7.5) and g.get_weight(1, 0) == 7.5, "cập nhật trọng số hai chiều")
    check(not g.update_edge_weight(0, 3, 1.0), "cập nhật cạnh không tồn tại")
    check(g.remove_edge(1, 2) == 1 and g.num_edges == 2 and not g.has_edge(2, 1), "xóa cạnh")
    check(g.remove_vertex(3) and g.num_vertices == 4 and not g.has_edge(2, 3), "xóa đỉnh")
    try:
        g.add_edge(0, 1, -1.0)
        check(False, "phải từ chối trọng số âm")
    except ValueError:
        pass
    # đồ thị có hướng + đảo chiều
    d = Graph(directed=True)
    for i in range(3):
        d.add_vertex(i)
    d.add_edge(0, 1, 1.0)
    d.add_edge(1, 2, 1.0)
    r = d.reversed()
    check(d.has_edge(0, 1) and not d.has_edge(1, 0), "đồ thị có hướng")
    check(r.has_edge(1, 0) and not r.has_edge(0, 1), "đảo chiều đồ thị")
    check(d.is_connected(), "liên thông yếu của đồ thị có hướng")
    # đọc/ghi file
    path = os.path.join(tempfile.gettempdir(), "graph_roundtrip_test.txt")
    g.save_to_file(path)
    h = Graph().load_from_file(path)
    check(h.num_vertices == g.num_vertices and h.num_edges == g.num_edges, "ghi rồi đọc lại file")
    check(h.get_weight(0, 1) == 7.5 and h.get_name(2) == "N2", "dữ liệu sau khi đọc lại")
    os.remove(path)
    if verbose:
        print("graph:", "ĐẠT" if ok else "CÓ LỖI")
    return ok