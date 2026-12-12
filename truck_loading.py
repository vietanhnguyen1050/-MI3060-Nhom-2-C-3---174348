"""
truck_loading.py - NHIỆM VỤ 06: Xếp hàng lên xe và tối ưu tải trọng

  - CustomStack      : ngăn xếp (LIFO) bằng danh sách liên kết đơn, push/pop/peek O(1)
  - knapsack_01      : Quy hoạch động Cái túi 0/1 (chọn đơn tối đa giá trị, tổng khối lượng <= tải trọng)
  - knapsack_greedy  : tham lam theo tỷ lệ giá trị/khối lượng (để so sánh, KHÔNG đảm bảo tối ưu)
  - knapsack_brute_force : vét cạn 2^N (kiểm chứng với N nhỏ)
  - load_truck / deliver_next_stop / load_truck_for_route : xếp theo thứ tự ngược lộ trình, dỡ theo LIFO

Công thức truy hồi:
    DP[i][w] = max( DP[i-1][w],  DP[i-1][w - w_i] + v_i )   với w >= w_i
Cài đặt mảng 1 chiều dp[w] (duyệt w giảm dần) => bộ nhớ giá trị O(W);
bảng cờ `take[i][w]` (bytearray) dùng để truy vết nghiệm: O(N*W) bit.

Khối lượng thực (kg, có phần lẻ) được đổi sang số nguyên theo `scale` (mặc định 0.1 kg),
làm tròn LÊN để không bao giờ chở quá tải.
"""

INF = float("inf")


class StackNode:
    def __init__(self, data):
        self.data = data   # kiện hàng / đơn hàng
        self.next = None   # phần tử bên dưới trong ngăn xếp


class CustomStack:
    """Ngăn xếp LIFO bằng danh sách liên kết đơn."""

    def __init__(self):
        self.top = None
        self._size = 0

    def push(self, order):
        node = StackNode(order)
        node.next = self.top
        self.top = node
        self._size += 1

    def pop(self):
        if self.top is None:
            raise IndexError("Thùng xe rỗng")
        node = self.top
        self.top = node.next
        self._size -= 1
        return node.data

    def peek(self):
        if self.top is None:
            raise IndexError("Thùng xe rỗng")
        return self.top.data

    def is_empty(self):
        return self.top is None

    def size(self):
        return self._size

    def __len__(self):
        return self._size

    def to_list(self):
        """Từ đỉnh (cửa thùng) xuống đáy, phục vụ hiển thị."""
        items = []
        node = self.top
        while node is not None:
            items.append(node.data)
            node = node.next
        return items


# ---------------------------------------------------------------- sắp xếp tự cài đặt
def _merge_sort(items, key, descending=False):
    """Sắp xếp trộn tự cài đặt (ổn định), O(n log n). Dùng cho phương án tham lam."""
    n = len(items)
    if n <= 1:
        return items[:]
    mid = n // 2
    left = _merge_sort(items[:mid], key, descending)
    right = _merge_sort(items[mid:], key, descending)
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        a, b = key(left[i]), key(right[j])
        take_left = (a >= b) if descending else (a <= b)
        if take_left:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    while i < len(left):
        result.append(left[i])
        i += 1
    while j < len(right):
        result.append(right[j])
        j += 1
    return result


def _units(weight, scale):
    """Đổi khối lượng thực sang số nguyên đơn vị, làm tròn lên."""
    x = weight * scale
    i = int(x)
    if i < x - 1e-9:
        i += 1
    return i


# ---------------------------------------------------------------- Knapsack
def knapsack_01(orders, max_capacity, scale=10):
    """
    Cái túi 0/1 bằng quy hoạch động có truy vết.
    Trả về (selected_orders, total_value, total_weight). 
    Thời gian O(N * W), W = max_capacity * scale.
    """
    n = len(orders)
    W = _units(max_capacity, scale) if max_capacity > 0 else 0
    wi = []
    vi = []
    for o in orders:
        wi.append(_units(o.weight, scale))
        vi.append(o.value)
    dp = [0] * (W + 1)
    take = []
    for i in range(n):
        row = bytearray(W + 1)
        wt = wi[i]
        val = vi[i]
        for w in range(W, wt - 1, -1):
            cand = dp[w - wt] + val
            if cand > dp[w]:
                dp[w] = cand
                row[w] = 1
        take.append(row)
    # truy vết
    chosen = []
    w = W
    for i in range(n - 1, -1, -1):
        if take[i][w]:
            chosen.append(orders[i])
            w -= wi[i]
    selected = []
    for i in range(len(chosen) - 1, -1, -1): # đảo về thứ tự ban đầu
        selected.append(chosen[i])
    total_value = 0
    total_weight = 0
    for o in selected:
        total_value += o.value
        total_weight += o.weight
    return selected, total_value, total_weight


def knapsack_greedy(orders, max_capacity):
    """
    Tham lam theo value/weight giảm dần. O(N log N). 
    Không đảm bảo tối ưu với bài 0/1.
    """
    ranked = _merge_sort(orders, lambda o: o.value / o.weight if o.weight > 0 else INF,
                         descending=True)
    selected = []
    total_value = 0
    total_weight = 0
    for o in ranked:
        if total_weight + o.weight <= max_capacity + 1e-9:
            selected.append(o)
            total_value += o.value
            total_weight += o.weight
    return selected, total_value, total_weight


def knapsack_brute_force(orders, max_capacity, scale=10):
    """
    Vét cạn 2^N tập con (dùng số nguyên như DP để so sánh công bằng). 
    Chỉ cho N <= ~20.
    """
    n = len(orders)
    W = _units(max_capacity, scale) if max_capacity > 0 else 0
    wi = [_units(o.weight, scale) for o in orders]
    best = [0]

    def rec(i, cap, val):
        if val > best[0]:
            best[0] = val
        if i == n:
            return
        rec(i + 1, cap, val)
        if wi[i] <= cap:
            rec(i + 1, cap - wi[i], val + orders[i].value)

    rec(0, W, 0)
    return best[0]


# ---------------------------------------------------------------- xếp / dỡ
def order_orders_by_route(selected_orders, route_vertices):
    """
    Sắp các đơn theo thứ tự ghé thăm của lộ trình (đơn cùng điểm giao đứng liền nhau).
    route_vertices: các đỉnh điểm giao theo thứ tự ghé (không gồm kho). O(R * K).
    """
    ordered = []
    for v in route_vertices:
        for o in selected_orders:
            if o.destination == v:
                ordered.append(o)
    return ordered


def load_truck(truck_stack, ordered_stops):
    """
    Đẩy hàng vào thùng theo thứ tự NGƯỢC lộ trình: push(D_k) ... push(D_1).
    ordered_stops = [D_1, ..., D_k] theo thứ tự giao. Sau khi xếp, D_1 nằm ở đỉnh ngăn xếp.
    """
    for i in range(len(ordered_stops) - 1, -1, -1):
        truck_stack.push(ordered_stops[i])


def deliver_next_stop(truck_stack):
    """Rút kiện hàng trên cùng (đơn cần giao tại điểm dừng kế tiếp)."""
    return truck_stack.pop()


def load_truck_for_route(truck_stack, selected_orders, route_vertices):
    """Sắp đơn theo lộ trình rồi xếp lên xe. Trả về danh sách đơn theo thứ tự giao."""
    ordered = order_orders_by_route(selected_orders, route_vertices)
    load_truck(truck_stack, ordered)
    return ordered

def run_tests(verbose=True):
    """Kiểm thử Stack LIFO, Knapsack DP (so với vét cạn), thứ tự xếp/dỡ theo lộ trình."""
    import random
    from order_queue import Order
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    s = CustomStack()
    for i in range(4):
        s.push(i)
    check(s.peek() == 3 and s.pop() == 3 and s.size() == 3, "Stack LIFO")
    while not s.is_empty():
        s.pop()
    try:
        s.pop()
        check(False, "pop ngăn xếp rỗng phải lỗi")
    except IndexError:
        pass

    rng = random.Random(6)
    for trial in range(20):
        n = rng.randint(1, 12)
        orders = [Order("O%d" % i, i, 1, 0, round(rng.uniform(0.5, 30), 1), 0.1, i,
                        value=rng.randint(1, 100)) for i in range(n)]
        cap = rng.randint(10, 80)
        sel, val, wt = knapsack_01(orders, cap)
        check(wt <= cap + 1e-9, "không quá tải (trial %d)" % trial)
        check(val == knapsack_brute_force(orders, cap), "DP = vét cạn (trial %d)" % trial)
        check(knapsack_greedy(orders, cap)[1] <= val, "tham lam không vượt DP")
    # phản ví dụ tham lam: DP phải thắng
    items = [Order("A", 1, 1, 0, 10, 0.1, 1, value=60), Order("B", 2, 1, 0, 20, 0.1, 2, value=100),
             Order("C", 3, 1, 0, 30, 0.1, 3, value=120)]
    check(knapsack_01(items, 50)[1] == 220 and knapsack_greedy(items, 50)[1] == 160,
          "ví dụ kinh điển: DP 220, tham lam 160")

    # xếp / dỡ theo lộ trình
    orders = [Order("D%d" % i, i, 1, 0, 1.0, 0.1, dest) for i, dest in enumerate([8, 4, 6, 4])]
    truck = CustomStack()
    ordered = load_truck_for_route(truck, orders, [6, 4, 8])
    delivered = []
    while not truck.is_empty():
        delivered.append(deliver_next_stop(truck).destination)
    check(delivered == [6, 4, 4, 8] and [o.destination for o in ordered] == delivered,
          "dỡ hàng đúng thứ tự giao (LIFO)")
    if verbose:
        print("truck_loading:", "ĐẠT" if ok else "CÓ LỖI")
    return ok
