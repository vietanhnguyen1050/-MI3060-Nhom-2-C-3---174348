"""
order_queue.py - NHIỆM VỤ 05: Hàng đợi đơn hàng chờ xử lý

  - StandardOrderQueue : hàng đợi FIFO bằng danh sách liên kết đơn (head/tail), O(1)
  - PriorityOrderQueue : hàng đợi ưu tiên bằng Binary Heap (max-heap theo
                         (priority_level giảm dần, created_time tăng dần)), push/pop O(log n)
  - OrderDispatcher    : đơn hạng >= EXPRESS_THRESHOLD vào heap, còn lại vào FIFO

Thay đổi so với bản gốc (để ghép với các module khác):
  - Order có thêm `pickup_location` (đỉnh lấy hàng, mặc định None = kho) và `value`
    (giá trị/độ cấp thiết dùng cho bài toán cái túi; mặc định = 10 * priority_level).
  - Phần mô phỏng/benchmark chuyển sang test.py; có thêm generate_orders và đọc/ghi CSV đơn hàng.
"""

# Mức độ ưu tiên (số lớn = ưu tiên lớn)
PRIORITY_EXPRESS = 3   # Hỏa tốc
PRIORITY_FAST = 2      # Nhanh
PRIORITY_STANDARD = 1  # Tiêu chuẩn

# Đơn có priority_level >= ngưỡng này sẽ vào priority queue
EXPRESS_THRESHOLD = 2


class Order:
    def __init__(self, order_id, created_time, priority_level,
                 delivery_deadline, weight, volume, destination,
                 pickup_location=None, value=None):
        self.order_id = order_id                    # ví dụ "ORD_001"
        self.created_time = created_time            # timestamp tạo đơn
        self.priority_level = priority_level        # 3 / 2 / 1
        self.delivery_deadline = delivery_deadline  # timestamp hạn chót giao
        self.weight = weight                        # khối lượng (kg)
        self.volume = volume                        # thể tích (m3)
        self.destination = destination              # nút (id đỉnh) trên đồ thị
        self.pickup_location = pickup_location      # nút lấy hàng (None = kho)
        # giá trị dùng cho Knapsack: mặc định tỷ lệ với mức ưu tiên
        self.value = value if value is not None else 10 * priority_level

    def __str__(self):
        return (f"{self.order_id} | P{self.priority_level} | "
                f"t={self.created_time} | -> {self.destination}")


class QueueNode:
    def __init__(self, data):
        self.data = data    # đối tượng Order
        self.next = None    # nút kế tiếp


class StandardOrderQueue:
    """FIFO bằng danh sách liên kết đơn có con trỏ head và tail."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def enqueue(self, order):
        node = QueueNode(order)
        if self.tail is None:
            self.head = node
            self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1
        # Phân tích độ phức tạp: tạo node O(1), cập nhật con trỏ head/tail và size đều là O(1).
        # Kết luận: Time O(1), Space O(1) cho mỗi lần thêm.

    def dequeue(self):
        if self.is_empty():
            raise IndexError("StandardOrderQueue rỗng")
        node = self.head
        self.head = node.next
        if self.head is None:
            self.tail = None
        self.size -= 1
        return node.data
        # Phân tích độ phức tạp: kiểm tra rỗng O(1), dịch con trỏ head và giảm size O(1).
        # Kết luận: Time O(1), Space O(1).

    def peek(self):  # Xem chứ không lấy ra
        if self.is_empty():
            raise IndexError("StandardOrderQueue rỗng")
        return self.head.data
        # Phân tích độ phức tạp: truy cập trực tiếp head.data là O(1).
        # Kết luận: Time O(1), Space O(1).

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size


class PriorityOrderQueue:
    """Hàng đợi ưu tiên bằng Binary Heap (đỉnh heap = đơn cần giao trước)."""

    def __init__(self):
        self.heap = []
        self.size = 0

    def _compare(self, order_a, order_b):  #So sánh xem đơn a có được giao trước đơn b không
        if order_a.priority_level != order_b.priority_level:
            return order_a.priority_level > order_b.priority_level
        if order_a.created_time != order_b.created_time:
            return order_a.created_time < order_b.created_time
        return order_a.order_id < order_b.order_id

    def _sift_up(self, i):
        heap = self.heap
        while i > 0:
            parent = (i - 1) // 2
            if self._compare(heap[i], heap[parent]):
                heap[i], heap[parent] = heap[parent], heap[i]
                i = parent
            else:
                break
        """ 
        Phân tích độ phức tạp: mỗi bước nhảy lên cha chia đôi chỉ số (i // 2), 
        tối đa h = floor(log2(n)) bước; mỗi bước _compare O(1).
        Kết luận: Time O(log n), Space O(1).
        """

    def _sift_down(self, i):
        heap = self.heap
        n = self.size
        while True:
            left = 2 * i + 1
            right = 2 * i + 2
            best = i
            if left < n and self._compare(heap[left], heap[best]):
                best = left
            if right < n and self._compare(heap[right], heap[best]):
                best = right
            if best == i:
                break
            heap[i], heap[best] = heap[best], heap[i]
            i = best
        """ 
        Phân tích độ phức tạp: mỗi bước đi xuống con trái/phải, tối đa bằng chiều cao 
        cây heap h = floor(log2(n)); mỗi bước so sánh và hoán đổi O(1).
        Kết luận: Time O(log n), Space O(1).
        """

    def push(self, order):
        self.heap.append(order)
        self.size += 1
        """
        Phân tích độ phức tạp: tạo node O(1), cập nhật con trỏ head/tail và size đều là O(1).
        Kết luận: Time O(1), Space O(1) cho mỗi lần thêm.
        """
        self._sift_up(self.size - 1)
        """
        Phân tích độ phức tạp: append cuối mảng O(1) trung bình, gọi _sift_up mất O(log n).
        Kết luận: Time O(log n), Space O(1) phụ trợ.
        """

    def pop(self):
        if self.is_empty():
            raise IndexError("PriorityOrderQueue rỗng")
        heap = self.heap
        top = heap[0]
        last = heap.pop()
        self.size -= 1
        if self.size > 0:
            heap[0] = last
            self._sift_down(0)
        return top
        # Phân tích độ phức tạp: lấy phần tử đầu và pop cuối mảng O(1), gọi _sift_down(0) mất O(log n).
        # Kết luận: Time O(log n), Space O(1).

    def peek(self):
        if self.is_empty():
            raise IndexError("PriorityOrderQueue rỗng")
        return self.heap[0]

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size


class OrderDispatcher:
    """Bộ điều phối: rút cạn đơn ưu tiên trước, rồi mới tới đơn tiêu chuẩn."""

    def __init__(self):
        self.express_queue = PriorityOrderQueue()    # hỏa tốc + nhanh
        self.standard_queue = StandardOrderQueue()   # tiêu chuẩn

    def add_order(self, order):
        if order.priority_level >= EXPRESS_THRESHOLD:
            self.express_queue.push(order)
        else:
            self.standard_queue.enqueue(order)
        # Phân tích độ phức tạp: nhánh ưu tiên gọi push O(log n_pri), nhánh tiêu chuẩn gọi enqueue O(1).
        # Kết luận: Time O(log n_pri) (hoặc O(1) với đơn tiêu chuẩn), Space O(1).

    def get_next_order(self):
        if not self.express_queue.is_empty():
            return self.express_queue.pop()
        if not self.standard_queue.is_empty():
            return self.standard_queue.dequeue()
        raise IndexError("Không còn đơn chờ xử lý")
        # Phân tích độ phức tạp: rút từ express_queue mất O(log n_pri), hoặc từ standard_queue mất O(1).
        # Kết luận: Time O(log n_pri) (hoặc O(1) khi chỉ còn đơn tiêu chuẩn), Space O(1).

    def peek_next_order(self):
        if not self.express_queue.is_empty():
            return self.express_queue.peek()
        if not self.standard_queue.is_empty():
            return self.standard_queue.peek()
        raise IndexError("Không còn đơn chờ xử lý")
        # Phân tích độ phức tạp: rút từ express_queue mất O(log n_pri), hoặc từ standard_queue mất O(1).
        # Kết luận: Time O(log n_pri) (hoặc O(1) khi chỉ còn đơn tiêu chuẩn), Space O(1).

    def is_empty(self):
        return self.express_queue.is_empty() and self.standard_queue.is_empty()

    def __len__(self):
        return len(self.express_queue) + len(self.standard_queue)

# ---------------------------------------------------------------- CSDL đơn hàng (CSV) và sinh dữ liệu mẫu
# Định dạng CSV (dòng đầu là tiêu đề):
#   order_id,created_time,priority_level,delivery_deadline,weight,volume,destination[,pickup_location][,value]
# destination / pickup_location: id đỉnh (số nguyên) hoặc tên địa điểm trong bản đồ; hai cột cuối có thể trống.
def generate_orders(n, num_vertices, seed=2024, pickup=None):
    """Sinh n đơn ngẫu nhiên; destination là đỉnh trong [1, num_vertices - 1]."""
    import random
    rng = random.Random(seed)
    orders = []
    t = 1700000000
    for i in range(1, n + 1):
        t += rng.randint(1, 30)
        r = rng.random()
        if r < 0.10:
            level, limit = PRIORITY_EXPRESS, 3600
        elif r < 0.35:
            level, limit = PRIORITY_FAST, 4 * 3600
        else:
            level, limit = PRIORITY_STANDARD, 24 * 3600
        orders.append(Order("ORD_%05d" % i, t, level, t + limit,
                            round(rng.uniform(0.1, 50.0), 1), round(rng.uniform(0.01, 2.0), 2),
                            rng.randint(1, num_vertices - 1), pickup))
    return orders
    # Phân tích độ phức tạp: vòng lặp chạy đúng n lần, mỗi lần tạo 1 đối tượng Order và append vào list mất O(1).
    # Kết luận: Time O(n), Space O(n).


def save_orders_csv(orders, filepath):
    with open(filepath, "w", encoding="utf-8") as f:
        f.write("order_id,created_time,priority_level,delivery_deadline,weight,volume,"
                "destination,pickup_location,value\n")
        for o in orders:
            pk = "" if o.pickup_location is None else str(o.pickup_location)
            f.write("%s,%s,%s,%s,%s,%s,%s,%s,%s\n" % (
                o.order_id, o.created_time, o.priority_level, o.delivery_deadline,
                o.weight, o.volume, o.destination, pk, o.value))
    # Phân tích độ phức tạp: duyệt qua từng đơn trong danh sách n phần tử và ghi 1 dòng O(1).
    # Kết luận: Time O(n), Space O(1) phụ trợ.


def _resolve_vertex(token, graph):
    token = token.strip()
    if token == "":
        return None
    try:
        return int(token)
    except ValueError:
        if graph is None:
            raise ValueError("Không biết địa điểm '%s' (cần truyền graph để tra tên)" % token)
        v = graph.find_vertex_by_name(token)
        if v == -1:
            raise ValueError("Địa điểm '%s' không có trong bản đồ" % token)
        return v


def load_orders_csv(filepath, graph=None):
    """Đọc CSV đơn hàng -> danh sách Order. Dòng lỗi được báo và bỏ qua."""
    orders = []
    with open(filepath, "r", encoding="utf-8-sig") as f:
        lines = f.read().split("\n")
    first = True
    for lineno in range(len(lines)):
        line = lines[lineno].strip()
        if not line or line[0] == "#":
            continue
        if first:
            first = False
            if line.lower().startswith("order_id"):
                continue            # dòng tiêu đề
        p = line.split(",")
        try:
            dest = _resolve_vertex(p[6], graph)
            pickup = _resolve_vertex(p[7], graph) if len(p) > 7 else None
            value = float(p[8]) if len(p) > 8 and p[8].strip() != "" else None
            if graph is not None and not graph.has_vertex(dest):
                raise ValueError("destination %s không có trong bản đồ" % dest)
            orders.append(Order(p[0].strip(), float(p[1]), int(p[2]), float(p[3]),
                                float(p[4]), float(p[5]), dest, pickup, value))
        except (ValueError, IndexError) as ex:
            print("  [cảnh báo] bỏ qua dòng %d: %s" % (lineno + 1, ex))
    return orders
    """
    Phân tích độ phức tạp: đọc toàn bộ file và tách dòng O(L) với L là số dòng; 
    mỗi dòng split(',') và tạo Order mất O(1).
    Kết luận: Time O(L), Space O(L) để lưu danh sách lines và orders.
    """


def run_tests(verbose=True):
    """Kiểm thử hàng đợi: FIFO, thứ tự ưu tiên của heap, bộ điều phối với 5000 đơn ngẫu nhiên."""
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    q = StandardOrderQueue()
    for i in range(100):
        q.enqueue(Order("O%d" % i, i, 1, 0, 1, 1, 1))
    check(q.peek().order_id == "O0" and q.dequeue().order_id == "O0" and len(q) == 99, "FIFO")

    n = 5000
    orders = generate_orders(n, 100)
    d = OrderDispatcher()
    for o in orders:
        d.add_order(o)
    n_pri = len(d.express_queue)
    out = []
    while not d.is_empty():
        out.append(d.get_next_order())
    check(len(out) == n, "rút đủ đơn")
    for i in range(n_pri):
        check(out[i].priority_level >= EXPRESS_THRESHOLD, "đơn ưu tiên ra trước")
        if i > 0:
            a, b = out[i - 1], out[i]
            check(a.priority_level > b.priority_level or
                  (a.priority_level == b.priority_level and a.created_time <= b.created_time),
                  "thứ tự (ưu tiên giảm, thời gian tăng)")
            if not ok:
                break
    for i in range(n_pri + 1, n):
        check(out[i - 1].created_time <= out[i].created_time, "đơn tiêu chuẩn đúng thứ tự đến")
        if not ok:
            break
    try:
        d.get_next_order()
        check(False, "phải báo hết đơn")
    except IndexError:
        pass
    if verbose:
        print("order_queue:", "ĐẠT" if ok else "CÓ LỖI")
    return ok
