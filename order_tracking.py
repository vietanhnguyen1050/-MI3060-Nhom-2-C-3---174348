"""
order_tracking.py - NHIỆM VỤ 07: Tra cứu và theo dõi trạng thái đơn hàng

  - CustomHashTable (Separate Chaining, hàm băm đa thức, tự tái băm khi tải >= 0.75)
  - StatusHistory   (danh sách liên kết đơn có con trỏ tail: lịch sử trạng thái theo thời gian)
  - OrderTrackingSystem : create_order / update_order_status / track_order

Độ phức tạp:
    put / get / remove : O(1) kỳ vọng (O(L) tính hàm băm, L = độ dài mã đơn), O(N) xấu nhất
    _resize            : O(N), khấu hao O(1) mỗi lần put vì dung lượng nhân đôi
    append_status      : O(1);  get_full_history : O(K)  (K = số lần đổi trạng thái)

Hàm băm: h = (h * P + ord(c)) mod MOD (Horner), chỉ số bucket = h mod capacity.
Luồng trạng thái: CREATED -> QUEUED -> ASSIGNED -> LOADED -> IN_TRANSIT -> DELIVERED | FAILED
(chỉ được đi tiến; FAILED được phép từ mọi trạng thái chưa kết thúc).
"""
import time

STATUS_FLOW = ("CREATED", "QUEUED", "ASSIGNED", "LOADED", "IN_TRANSIT", "DELIVERED", "FAILED")
HASH_P = 131
HASH_MOD = 2305843009213693951  # 2^61 - 1


def _status_rank(status):
    for i in range(len(STATUS_FLOW)):
        if STATUS_FLOW[i] == status:
            return i
    return -1


# ---------------------------------------------------------------- lịch sử trạng thái
class StatusNode:
    def __init__(self, timestamp, status, note, updated_by):
        self.timestamp = timestamp
        self.status = status
        self.note = note
        self.updated_by = updated_by
        self.next = None


class StatusHistory:
    """Danh sách liên kết đơn có head/tail; chỉ thêm vào cuối (dòng thời gian bất biến)."""

    def __init__(self):
        self.head = None
        self.tail = None
        self.size = 0

    def append_status(self, status, note="", updated_by="system", timestamp=None):
        node = StatusNode(time.time() if timestamp is None else timestamp,
                          status, note, updated_by)
        if self.tail is None:
            self.head = self.tail = node
        else:
            self.tail.next = node
            self.tail = node
        self.size += 1

    def current_status(self):
        return self.tail.status if self.tail is not None else None

    def get_full_history(self):
        """Danh sách (timestamp, status, note, updated_by) từ cũ đến mới. O(K)."""
        result = []
        node = self.head
        while node is not None:
            result.append((node.timestamp, node.status, node.note, node.updated_by))
            node = node.next
        return result


# ---------------------------------------------------------------- bảng băm
class HashNode:
    def __init__(self, key, value, hash_code):
        self.key = key
        self.value = value
        self.hash_code = hash_code   # lưu sẵn để tái băm không phải tính lại
        self.next = None


class CustomHashTable:
    """Bảng băm nối kết (separate chaining) tự cài đặt."""

    def __init__(self, initial_capacity=16, max_load=0.75):
        self.capacity = initial_capacity
        self.buckets = [None] * initial_capacity
        self.size = 0
        self.max_load = max_load
        self.resize_count = 0

    @staticmethod
    def _hash_code(key):
        h = 0
        for ch in str(key):
            h = (h * HASH_P + ord(ch)) % HASH_MOD
        return h

    def _hash(self, key):
        return self._hash_code(key) % self.capacity

    def put(self, key, value):
        """Thêm hoặc cập nhật. Trả về True nếu là khóa mới."""
        code = self._hash_code(key)
        idx = code % self.capacity
        node = self.buckets[idx]
        while node is not None:
            if node.key == key:
                node.value = value
                return False
            node = node.next
        new = HashNode(key, value, code)
        new.next = self.buckets[idx]
        self.buckets[idx] = new
        self.size += 1
        if self.size / self.capacity >= self.max_load:
            self._resize(self.capacity * 2)
        return True

    def get(self, key, default=None):
        node = self.buckets[self._hash(key)]
        while node is not None:
            if node.key == key:
                return node.value
            node = node.next
        return default

    def contains(self, key):
        node = self.buckets[self._hash(key)]
        while node is not None:
            if node.key == key:
                return True
            node = node.next
        return False

    def __contains__(self, key):
        return self.contains(key)

    def remove(self, key):
        idx = self._hash(key)
        prev = None
        node = self.buckets[idx]
        while node is not None:
            if node.key == key:
                if prev is None:
                    self.buckets[idx] = node.next
                else:
                    prev.next = node.next
                self.size -= 1
                return True
            prev = node
            node = node.next
        return False

    def _resize(self, new_capacity):
        old = self.buckets
        self.buckets = [None] * new_capacity
        self.capacity = new_capacity
        for head in old:
            node = head
            while node is not None:
                nxt = node.next
                idx = node.hash_code % new_capacity
                node.next = self.buckets[idx]
                self.buckets[idx] = node
                node = nxt
        self.resize_count += 1

    def __len__(self):
        return self.size

    def values(self):
        result = []
        for head in self.buckets:
            node = head
            while node is not None:
                result.append(node.value)
                node = node.next
        return result

    def keys(self):
        result = []
        for head in self.buckets:
            node = head
            while node is not None:
                result.append(node.key)
                node = node.next
        return result

    def bucket_stats(self):
        """Thống kê va chạm: dict gồm load_factor, bucket dùng, số va chạm, chuỗi dài nhất, histogram."""
        used = 0
        longest = 0
        lengths = []
        for head in self.buckets:
            ln = 0
            node = head
            while node is not None:
                ln += 1
                node = node.next
            lengths.append(ln)
            if ln > 0:
                used += 1
            if ln > longest:
                longest = ln
        hist = [0] * (longest + 1)
        for ln in lengths:
            hist[ln] += 1
        return {"size": self.size, "capacity": self.capacity,
                "load_factor": self.size / self.capacity,
                "buckets_used": used, "collisions": self.size - used,
                "longest_chain": longest, "avg_chain_nonempty": (self.size / used) if used else 0,
                "histogram": hist, "resizes": self.resize_count}


# ---------------------------------------------------------------- hệ thống theo dõi
class TrackedOrder:
    def __init__(self, order_id, customer_info, order):
        self.order_id = order_id
        self.customer_info = customer_info
        self.order = order            # đối tượng Order (có thể None)
        self.shipper_id = None
        self.history = StatusHistory()


class OrderTrackingSystem:
    def __init__(self, initial_capacity=16):
        self.table = CustomHashTable(initial_capacity)

    def create_order(self, order_id, customer_info="", order=None, timestamp=None,
                     updated_by="system"):
        if self.table.contains(order_id):
            raise ValueError("Mã đơn %s đã tồn tại" % order_id)
        t = TrackedOrder(order_id, customer_info, order)
        t.history.append_status("CREATED", "Khách đặt hàng", updated_by, timestamp)
        self.table.put(order_id, t)
        return t

    def update_order_status(self, order_id, new_status, note="", updated_by="system",
                           timestamp=None, shipper_id=None):
        """Tra cứu O(1) rồi nối trạng thái mới O(1). ValueError nếu chuyển trạng thái sai luồng."""
        t = self.table.get(order_id)
        if t is None:
            raise KeyError("Không có đơn %s" % order_id)
        new_rank = _status_rank(new_status)
        if new_rank == -1:
            raise ValueError("Trạng thái không hợp lệ: %s" % new_status)
        cur_rank = _status_rank(t.history.current_status())
        if cur_rank >= _status_rank("DELIVERED"):
            raise ValueError("Đơn %s đã kết thúc (%s)" % (order_id, t.history.current_status()))
        if new_rank <= cur_rank:
            raise ValueError("Không thể chuyển %s -> %s" % (t.history.current_status(), new_status))
        if shipper_id is not None:
            t.shipper_id = shipper_id
        t.history.append_status(new_status, note, updated_by, timestamp)

    def track_order(self, order_id):
        """Trả về TrackedOrder (trạng thái hiện tại + toàn bộ lịch sử) hoặc None."""
        return self.table.get(order_id)

    def current_status(self, order_id):
        t = self.table.get(order_id)
        return t.history.current_status() if t is not None else None

    def print_timeline(self, order_id):
        t = self.table.get(order_id)
        if t is None:
            print("Không tìm thấy đơn", order_id)
            return
        print("Đơn %s | khách: %s | shipper: %s" % (order_id, t.customer_info or "-",
                                                  t.shipper_id or "-"))
        for (ts, st, note, by) in t.history.get_full_history():
            stamp = time.strftime("%H:%M:%S", time.localtime(ts)) if ts > 1e8 else str(ts)
            print("  [%s] %-10s %s (%s)" % (stamp, st, note, by))

    def count_by_status(self):
        """Đếm số đơn theo từng trạng thái hiện tại. O(N)."""
        counts = [0] * len(STATUS_FLOW)
        for t in self.table.values():
            counts[_status_rank(t.history.current_status())] += 1
        return counts


# ---------------------------------------------------------------- kiểm thử
def run_tests(verbose=True):
    """Kiểm thử bảng băm, resize, xóa, lịch sử trạng thái. Trả về True nếu đạt."""
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    h = CustomHashTable(4)
    for i in range(1000):
        h.put("ORD_%05d" % i, i)
    check(len(h) == 1000, "kích thước bảng băm")
    check(h.resize_count > 0 and h.size / h.capacity < 0.75, "tự tái băm giữ tải < 0.75")
    check(all(h.get("ORD_%05d" % i) == i for i in range(1000)), "tra cứu sau resize")
    check(h.get("KHONG_CO") is None, "tra cứu khóa không tồn tại")
    check(h.put("ORD_00005", 555) is False and h.get("ORD_00005") == 555, "cập nhật khóa cũ")
    check(h.remove("ORD_00007") and not h.contains("ORD_00007") and len(h) == 999, "xóa khóa")
    check(h.remove("ORD_00007") is False, "xóa khóa không tồn tại")
    check(len(h.keys()) == 999, "liệt kê khóa")

    s = OrderTrackingSystem()
    s.create_order("ORD_1", "Nguyen Van A", timestamp=1)
    s.update_order_status("ORD_1", "QUEUED", timestamp=2)
    s.update_order_status("ORD_1", "ASSIGNED", "SHP_001", timestamp=3, shipper_id="SHP_001")
    s.update_order_status("ORD_1", "DELIVERED", timestamp=4)
    t = s.track_order("ORD_1")
    names = [x[1] for x in t.history.get_full_history()]
    check(names == ["CREATED", "QUEUED", "ASSIGNED", "DELIVERED"], "lịch sử trạng thái")
    check(s.current_status("ORD_1") == "DELIVERED" and t.shipper_id == "SHP_001", "trạng thái hiện tại")
    for bad in (("ORD_1", "QUEUED"), ("ORD_1", "FAILED")):
        try:
            s.update_order_status(*bad)
            check(False, "phải từ chối đơn đã kết thúc")
        except ValueError:
            pass
    s.create_order("ORD_2")
    try:
        s.update_order_status("ORD_2", "LOADED")
        s.update_order_status("ORD_2", "QUEUED")
        check(False, "phải từ chối đi lùi")
    except ValueError:
        pass
    try:
        s.create_order("ORD_2")
        check(False, "phải từ chối mã trùng")
    except ValueError:
        pass
    try:
        s.update_order_status("NOPE", "QUEUED")
        check(False, "phải báo đơn không tồn tại")
    except KeyError:
        pass
    if verbose:
        print("order_tracking:", "ĐẠT" if ok else "CÓ LỖI")
    return ok