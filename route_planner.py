"""
route_planner.py - NHIỆM VỤ 04: Lộ trình giao nhiều điểm trong một chuyến (TSP)

  - build_cost_matrix       : ma trận khoảng cách thực tế bằng Dijkstra, (N+1) lần chạy
  - tsp_nearest_neighbor    : tham lam láng giềng gần nhất, O(N^2)
  - tsp_dynamic_programming : Held-Karp (bitmask DP), O(N^2 * 2^N) thời gian, O(N * 2^N) bộ nhớ
  - plan_multi_stop_route   : tự chọn thuật toán (N <= 12 -> DP chính xác, ngược lại -> tham lam)

Quy ước: điểm 0 trong ma trận là KHO (điểm xuất phát), các điểm 1..N là điểm giao.
Mặc định lộ trình khép kín (quay về kho); đặt return_to_start=False để chỉ tính đường đi hở.

Công thức Held-Karp (mask = tập khách đã thăm, j = khách cuối cùng):
    dp[{j}][j]      = cost[kho][j]
    dp[mask][j]     = min_{i in mask \\ {j}} ( dp[mask \\ {j}][i] + cost[i][j] )
    đáp án (khép kín) = min_j ( dp[tất cả][j] + cost[j][kho] )
"""
from shortest_path import dijkstra, reconstruct_path

INF = float("inf")

def build_cost_matrix(graph, delivery_points, keep_paths=False):
    """
    matrix[i][j] = khoảng cách ngắn nhất thực tế từ điểm i tới điểm j.
    delivery_points[0] thường là kho. 
    Chạy Dijkstra từ mỗi điểm: (N+1) * O((V+E) log V).
    keep_paths=True: trả thêm danh sách `previous` của 
    từng lần chạy để dựng đường đi chi tiết.
    """
    m = len(delivery_points)
    matrix = []
    prevs = []
    for i in range(m):
        dist, prev = dijkstra(graph, delivery_points[i])
        row = []
        for j in range(m):
            row.append(dist[delivery_points[j]])
        matrix.append(row)
        prevs.append(prev)
    if keep_paths:
        return matrix, prevs
    return matrix


def route_cost(cost_matrix, route):
    """Tổng chi phí của một chuỗi chỉ số điểm. O(len(route))."""
    total = 0
    for i in range(len(route) - 1):
        total += cost_matrix[route[i]][route[i + 1]]
    return total


def tsp_nearest_neighbor(cost_matrix, start_index=0, return_to_start=True):
    """
    Tham lam: từ điểm hiện tại đi tới điểm chưa thăm gần nhất. O(N^2).
    Trả về (route, total_cost); route gồm cả điểm đầu 
    (và điểm đầu lặp lại ở cuối nếu khép kín).
    Trả về ([], INF) nếu có điểm không thể tới.
    """
    n = len(cost_matrix)
    visited = [False] * n
    visited[start_index] = True
    route = [start_index]
    total = 0
    cur = start_index
    for _ in range(n - 1):
        best = -1
        best_cost = INF
        for j in range(n):
            if not visited[j] and cost_matrix[cur][j] < best_cost:
                best_cost = cost_matrix[cur][j]
                best = j
        if best == -1:
            return [], INF
        visited[best] = True
        route.append(best)
        total += best_cost
        cur = best
    if return_to_start and n > 1:
        back = cost_matrix[cur][start_index]
        if back == INF:
            return [], INF
        route.append(start_index)
        total += back
    return route, total


def tsp_dynamic_programming(cost_matrix, start_index=0, return_to_start=True):
    """
    Held-Karp bitmask DP: nghiệm tối ưu. Trả về (optimal_route, min_cost).
    Chỉ nên dùng khi số điểm giao N <= ~15 (bảng 2^N * N phần tử).
    """
    n = len(cost_matrix)
    others = []
    for i in range(n):
        if i != start_index:
            others.append(i)
    m = len(others)
    if m == 0:
        return [start_index], 0
    if m > 20:
        raise ValueError("Held-Karp chỉ phù hợp N <= 20 điểm giao (hiện có %d)" % m)
    full = (1 << m) - 1
    dp = [INF] * ((full + 1) * m)
    par = [-1] * ((full + 1) * m)
    for j in range(m):
        dp[(1 << j) * m + j] = cost_matrix[start_index][others[j]]
    for mask in range(1, full + 1):
        base = mask * m
        for j in range(m):
            if not (mask >> j) & 1:
                continue
            cur = dp[base + j]
            if cur == INF:
                continue
            row = cost_matrix[others[j]]
            for k in range(m):
                if (mask >> k) & 1:
                    continue
                nm = mask | (1 << k)
                val = cur + row[others[k]]
                if val < dp[nm * m + k]:
                    dp[nm * m + k] = val
                    par[nm * m + k] = j
    best_cost = INF
    best_last = -1
    for j in range(m):
        c = dp[full * m + j]
        if return_to_start:
            c += cost_matrix[others[j]][start_index]
        if c < best_cost:
            best_cost = c
            best_last = j
    if best_last == -1:
        return [], INF
    # truy vết ngược
    seq = []
    mask = full
    j = best_last
    while j != -1:
        seq.append(others[j])
        pj = par[mask * m + j]
        mask ^= (1 << j)
        j = pj
    route = [start_index]
    for i in range(len(seq) - 1, -1, -1):
        route.append(seq[i])
    if return_to_start:
        route.append(start_index)
    return route, best_cost


class RoutePlan:
    """Kết quả lập lộ trình."""

    def __init__(self, method, stop_order, full_path, total_cost, cost_matrix, points):
        self.method = method            # "DP (Held-Karp)" hoặc "Tham lam (Nearest Neighbor)"
        self.stop_order = stop_order    # đỉnh các điểm giao theo thứ tự ghé (không gồm kho)
        self.full_path = full_path      # chuỗi đỉnh chi tiết trên bản đồ, từ kho
        self.total_cost = total_cost
        self.cost_matrix = cost_matrix
        self.points = points            # [kho, điểm giao 1, ...] (đã loại trùng)

    def __str__(self):
        return "%s: kho -> %s (tổng %.2f)" % (
            self.method, " -> ".join(str(v) for v in self.stop_order), self.total_cost)


def plan_multi_stop_route(graph, warehouse, customer_stops, return_to_warehouse=True,
                          exact_limit=12, method="auto"):
    """
    Lập lộ trình giao nhiều điểm.
    method: "auto" (N <= exact_limit -> DP, ngược lại tham lam), "dp" hoặc "greedy".
    Điểm giao trùng nhau hoặc trùng kho được gộp thành một điểm dừng.
    Trả về RoutePlan; total_cost = INF và đường đi rỗng nếu có điểm không tới được.
    """
    points = [warehouse]
    for v in customer_stops:
        dup = False
        for p in points:
            if p == v:
                dup = True
                break
        if not dup:
            points.append(v)
    n_customers = len(points) - 1
    matrix, prevs = build_cost_matrix(graph, points, keep_paths=True)

    if method == "dp" or (method == "auto" and n_customers <= exact_limit):
        route, cost = tsp_dynamic_programming(matrix, 0, return_to_warehouse)
        name = "DP (Held-Karp)"
    else:
        route, cost = tsp_nearest_neighbor(matrix, 0, return_to_warehouse)
        name = "Tham lam (Nearest Neighbor)"

    if not route:
        return RoutePlan(name, [], [], INF, matrix, points)

    stop_order = []
    full_path = [warehouse]
    for i in range(len(route) - 1):
        a, b = route[i], route[i + 1]
        seg = reconstruct_path(prevs[a], points[a], points[b])
        for t in range(1, len(seg)):
            full_path.append(seg[t])
        if b != 0:
            stop_order.append(points[b])
    return RoutePlan(name, stop_order, full_path, cost, matrix, points)


def brute_force_tsp(cost_matrix, start_index=0, return_to_start=True):
    """Vét cạn O(N!) bằng đệ quy - chỉ dùng kiểm chứng DP với N nhỏ (<= 8)."""
    n = len(cost_matrix)
    best = [INF, []]
    visited = [False] * n
    visited[start_index] = True

    def rec(cur, count, cost, path):
        if cost >= best[0]:
            return
        if count == n:
            total = cost
            if return_to_start and n > 1:
                total += cost_matrix[cur][start_index]
            if total < best[0]:
                best[0] = total
                best[1] = path[:]
            return
        for j in range(n):
            if not visited[j]:
                visited[j] = True
                path.append(j)
                rec(j, count + 1, cost + cost_matrix[cur][j], path)
                path.pop()
                visited[j] = False

    rec(start_index, 1, 0, [start_index])
    route = best[1]
    if return_to_start and n > 1 and route:
        route = route + [start_index]
    return route, best[0]

def run_tests(verbose=True):
    """
    Kiểm thử TSP: DP khớp vét cạn, tham lam không tốt hơn DP, 
    wrapper chọn đúng thuật toán.
    """
    import random
    from graph import build_small_map, generate_grid_map
    ok = True

    def check(cond, msg):
        nonlocal ok
        if not cond:
            ok = False
            print("  [LỖI]", msg)

    rng = random.Random(8)
    for n in (3, 4, 5, 6, 7):
        for closed in (True, False):
            m = [[0 if i == j else rng.randint(1, 50) for j in range(n)] for i in range(n)]
            r_dp, c_dp = tsp_dynamic_programming(m, 0, closed)
            _, c_bf = brute_force_tsp(m, 0, closed)
            r_nn, c_nn = tsp_nearest_neighbor(m, 0, closed)
            check(c_dp == c_bf, "DP = vét cạn (n=%d, khép kín=%s)" % (n, closed))
            check(route_cost(m, r_dp) == c_dp, "chi phí lộ trình DP nhất quán")
            check(c_nn >= c_dp, "tham lam không thể tốt hơn tối ưu")
            check(r_dp[0] == 0 and (not closed or r_dp[-1] == 0), "lộ trình bắt đầu/kết thúc ở kho")
            check(len(r_dp) == n + (1 if closed else 0), "thăm đủ các điểm")

    g = build_small_map()
    plan = plan_multi_stop_route(g, 0, [3, 5, 6, 7])
    check(plan.method.startswith("DP") and plan.total_cost == 35.0, "lộ trình mẫu bản đồ nhỏ = 35")
    check(plan.full_path[0] == 0 and plan.full_path[-1] == 0, "đường chi tiết khép kín")
    plan2 = plan_multi_stop_route(g, 0, [3, 3, 5, 0])
    check(len(plan2.stop_order) == 2, "gộp điểm trùng")
    big = generate_grid_map(20, 20, seed=2)
    stops = [rng.randint(1, 399) for _ in range(15)]
    check(plan_multi_stop_route(big, 0, stops).method.startswith("Tham lam"), "N > 12 dùng tham lam")
    check(plan_multi_stop_route(big, 0, stops[:6]).method.startswith("DP"), "N nhỏ dùng DP")
    if verbose:
        print("route_planner:", "ĐẠT" if ok else "CÓ LỖI")
    return ok
