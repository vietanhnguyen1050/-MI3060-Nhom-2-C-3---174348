import random
import time

# Mức độ ưu tiên (số lớn = ưu tiên lớn)
PRIORITY_EXPRESS = 3   # Hỏa tốc
PRIORITY_FAST = 2      # Nhanh
PRIORITY_STANDARD = 1  # Tiêu chuẩn

# Đơn có priority_level >= ngưỡng này sẽ vào priority queue
EXPRESS_THRESHOLD = 2

class Order:
    def __init__(self, order_id, created_time, priority_level,
                 delivery_deadline, weight, volume, destination):
        self.order_id = order_id                    # ví dụ "ORD_001"
        self.created_time = created_time            # timestamp tạo đơn
        self.priority_level = priority_level        # 3 / 2 / 1
        self.delivery_deadline = delivery_deadline  # timestamp hạn chót giao
        self.weight = weight                        # khối lượng (kg)
        self.volume = volume                        # thể tích (m3)
        self.destination = destination              # nút trên đồ thị

    def __str__(self):
        return (f"{self.order_id} | P{self.priority_level} | "
                f"t={self.created_time} | -> {self.destination}")


class QueueNode:
    def __init__(self, data):
        self.data = data    # đối tượng Order
        self.next = None    # nút kế tiếp


class StandardOrderQueue:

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

    def dequeue(self):
        if self.is_empty(): raise IndexError("StandardOrderQueue rỗng")
        node = self.head
        self.head = node.next
        if self.head is None: self.tail = None
        self.size -= 1
        return node.data

    def peek(self): #Xem chứ không lấy ra
        if self.is_empty():raise IndexError("StandardOrderQueue rỗng")
        return self.head.data

    def is_empty(self):return self.size == 0

    def __len__(self):return self.size

class PriorityOrderQueue:

    def __init__(self):
        self.heap = []
        self.size = 0

    def _compare(self, order_a, order_b): #So sánh xem đơn a có được giao trước đơn b không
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

    def push(self, order):
        self.heap.append(order)
        self.size += 1
        self._sift_up(self.size - 1)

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

    def peek(self):
        if self.is_empty():
            raise IndexError("PriorityOrderQueue rỗng")
        return self.heap[0]

    def is_empty(self):
        return self.size == 0

    def __len__(self):
        return self.size
    
class OrderDispatcher:


    def __init__(self):
        self.express_queue = PriorityOrderQueue()    # hỏa tốc + nhanh
        self.standard_queue = StandardOrderQueue()   # tiêu chuẩn

    def add_order(self, order):
        if order.priority_level >= EXPRESS_THRESHOLD:
            self.express_queue.push(order)
        else:
            self.standard_queue.enqueue(order)

    def get_next_order(self):
        if not self.express_queue.is_empty():
            return self.express_queue.pop()
        if not self.standard_queue.is_empty():
            return self.standard_queue.dequeue()
        raise IndexError("Không còn đơn chờ xử lý")

    def peek_next_order(self):
        if not self.express_queue.is_empty():
            return self.express_queue.peek()
        if not self.standard_queue.is_empty():
            return self.standard_queue.peek()
        raise IndexError("Không còn đơn chờ xử lý")

    def is_empty(self):
        return self.express_queue.is_empty() and self.standard_queue.is_empty()

    def __len__(self):
        return len(self.express_queue) + len(self.standard_queue)


# ============================================================ Mô phỏng Chạy thử, code thật với các hệ thống khác thì sẽ xóa đoạn này đi, để cho nó chạy thì xóa ba dấu nháy ở đầu với cuối
"""DISTRICTS = ["Ba Dinh", "Hoan Kiem", "Dong Da", "Cau Giay", "Thanh Xuan",
             "Hai Ba Trung", "Tay Ho", "Long Bien", "Hoang Mai", "Ha Dong"]


def generate_orders(n, seed=2024):
    rng = random.Random(seed)
    orders = []
    t = int(time.time())
    for i in range(1, n + 1):
        t += rng.randint(1, 30)
        r = rng.random()
        if r < 0.10:
            level, limit = PRIORITY_EXPRESS, 3600        # hạn giao 1 giờ
        elif r < 0.35:
            level, limit = PRIORITY_FAST, 4 * 3600
        else:
            level, limit = PRIORITY_STANDARD, 24 * 3600
        orders.append(Order(
            order_id="ORD_%05d" % i,
            created_time=t,
            priority_level=level,
            delivery_deadline=t + limit,
            weight=round(rng.uniform(0.1, 50.0), 1),
            volume=round(rng.uniform(0.01, 2.0), 2),
            destination=rng.choice(DISTRICTS),
        ))
    return orders


def test_dispatch_order(n=10000):
    orders = generate_orders(n)
    dispatcher = OrderDispatcher()
    for o in orders:
        dispatcher.add_order(o)
    n_express = len(dispatcher.express_queue)
    n_standard = len(dispatcher.standard_queue)

    out = []
    while not dispatcher.is_empty():
        out.append(dispatcher.get_next_order())

    ok = (len(out) == n)
    # 1) toàn bộ đơn ưu tiên ra trước đơn tiêu chuẩn
    for i in range(n_express):
        if out[i].priority_level < EXPRESS_THRESHOLD:
            ok = False
    for i in range(n_express, n):
        if out[i].priority_level >= EXPRESS_THRESHOLD:
            ok = False
    # 2) nhóm ưu tiên: mức giảm dần, cùng mức thì created_time tăng dần
    for i in range(1, n_express):
        a, b = out[i - 1], out[i]
        if a.priority_level < b.priority_level:
            ok = False
        if a.priority_level == b.priority_level and a.created_time > b.created_time:
            ok = False
    # 3) nhóm tiêu chuẩn: đúng thứ tự đến (FIFO)
    for i in range(n_express + 1, n):
        if out[i - 1].created_time > out[i].created_time:
            ok = False

    print(f"[Mô phỏng {n} đơn] ưu tiên: {n_express}, tiêu chuẩn: {n_standard}")
    print("5 đơn đầu được rút ra:")
    for o in out[:5]:
        print("   ", o)
    print("Kết quả:", "ĐÚNG thứ tự ưu tiên" if ok else "SAI thứ tự")
    return ok


def _naive_pop_best(arr, compare):
    best = 0
    for j in range(1, len(arr)):
        if compare(arr[j], arr[best]):
            best = j
    order = arr[best]
    arr[best] = arr[-1]
    arr.pop()
    return order


def test_interleaved(n=1000):
    orders = generate_orders(n, seed=7)
    rng = random.Random(99)
    pq = PriorityOrderQueue()
    reference = []
    ok = True
    for o in orders:
        pq.push(o)
        reference.append(o)
        if rng.randint(1, 3) == 1:                      # ~1/3 lần có rút
            got = pq.pop()
            expected = _naive_pop_best(reference, pq._compare)
            if got is not expected:
                ok = False
    print(f"[Thêm/rút xen kẽ {n} đơn] so với duyệt mảng O(n):",
          "KHỚP" if ok else "LỆCH")
    return ok


# ============================================================ Đo hiệu năng
def benchmark_priority(sizes=(1000, 5000, 10000, 100000), naive_limit=10000):
    print("\n[Benchmark priority queue] thêm n đơn rồi rút hết (giây)")
    print(f"{'n':>8} | {'Heap':>10} | {'Duyệt mảng':>12}")
    for n in sizes:
        orders = generate_orders(n)

        pq = PriorityOrderQueue()
        t0 = time.perf_counter()
        for o in orders:
            pq.push(o)
        while not pq.is_empty():
            pq.pop()
        t_heap = time.perf_counter() - t0

        if n <= naive_limit:
            helper = PriorityOrderQueue()
            arr = []
            t0 = time.perf_counter()
            for o in orders:
                arr.append(o)
            while len(arr) > 0:
                _naive_pop_best(arr, helper._compare)
            t_naive = "%12.4f" % (time.perf_counter() - t0)
        else:
            t_naive = "%12s" % "quá chậm"
        print(f"{n:>8} | {t_heap:>10.4f} | {t_naive}")


def benchmark_fifo(sizes=(10000, 50000, 100000)):
    print("\n[Benchmark FIFO] thêm n đơn rồi lấy hết (giây)")
    print(f"{'n':>8} | {'Liên kết':>10} | {'list.pop(0)':>12}")
    for n in sizes:
        orders = generate_orders(n)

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
        print(f"{n:>8} | {t_linked:>10.4f} | {t_list:>12.4f}")


def demo():
    print("=== Demo nhỏ ===")
    d = OrderDispatcher()
    d.add_order(Order("ORD_001", 100, PRIORITY_STANDARD, 90000, 5.0, 0.1, "Cau Giay"))
    d.add_order(Order("ORD_002", 110, PRIORITY_EXPRESS, 3700, 2.0, 0.05, "Ba Dinh"))
    d.add_order(Order("ORD_003", 120, PRIORITY_FAST, 14500, 8.0, 0.3, "Dong Da"))
    d.add_order(Order("ORD_004", 130, PRIORITY_EXPRESS, 3730, 1.0, 0.02, "Hoan Kiem"))
    d.add_order(Order("ORD_005", 140, PRIORITY_STANDARD, 90100, 3.0, 0.2, "Thanh Xuan"))
    print("Đơn kế tiếp (peek):", d.peek_next_order())
    while not d.is_empty():
        print(d.get_next_order())
    print()


if __name__ == "__main__":
    demo()
    r1 = test_dispatch_order(10000)
    r2 = test_interleaved(1000)
    print("\nKIỂM THỬ:", "TẤT CẢ ĐẠT" if (r1 and r2) else "CÓ LỖI")
    benchmark_priority()
    benchmark_fifo()"""