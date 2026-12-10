# Hướng dẫn đọc số liệu từ các file CSV kết quả (`results/`)

Các file `.csv` trong thư mục này do [test.py](../test.py) xuất ra sau khi chạy benchmark hiệu năng. Mọi cột thời gian đều tính bằng **giây (s)**; giá trị **trống** nghĩa là phương pháp đối chứng quá chậm nên đã được bỏ qua ở kích thước lớn.

---

## 1. `bench_dijkstra.csv` — Tìm đường ngắn nhất
| Cột | Ý nghĩa |
| :--- | :--- |
| `V` | Số đỉnh của đồ thị lưới |
| `E` | Số cạnh của đồ thị lưới |
| `minheap_s` | Thời gian chạy 1 lần `dijkstra` dùng `CustomMinHeap` (giây) |
| `linear_s` | Thời gian chạy 1 lần `dijkstra_linear` quét mảng tuyến tính (giây) |

**Cách đọc:** So sánh tỷ lệ `linear_s / minheap_s` khi `V` tăng để thấy sự khác biệt giữa $O((|V|+|E|)\log|V|)$ và $O(|V|^2)$.

---

## 2. `bench_priority_queue.csv` — Hàng đợi ưu tiên
| Cột | Ý nghĩa |
| :--- | :--- |
| `n` | Số lượng đơn hàng thêm vào rồi rút hết |
| `heap_s` | Thời gian xử lý của `PriorityOrderQueue` (Binary Heap) |
| `array_scan_s` | Thời gian xử lý khi dùng mảng thường quét tuyến tính mỗi lần rút |

**Cách đọc:** Với `n` lớn (như `20000`), `array_scan_s` để trống vì $O(n^2)$ quá chậm, trong khi `heap_s` tăng rất nhẹ theo $O(n \log n)$.

---

## 3. `bench_fifo.csv` — Hàng đợi tiêu chuẩn (FIFO)
| Cột | Ý nghĩa |
| :--- | :--- |
| `n` | Số lượng đơn hàng `enqueue` rồi `dequeue` |
| `linked_queue_s` | Thời gian của `StandardOrderQueue` (danh sách liên kết) |
| `list_pop0_s` | Thời gian khi dùng `list.append` + `list.pop(0)` của Python |

**Cách đọc:** `linked_queue_s` tăng tuyến tính $O(n)$ (mỗi thao tác $O(1)$), còn `list_pop0_s` tăng bậc hai $O(n^2)$ do phải dồn mảng mỗi lần `pop(0)`.

---

## 4. `bench_shipper.csv` — Phân công shipper gần nhất
| Cột | Ý nghĩa |
| :--- | :--- |
| `K` | Số lượng shipper trên bản đồ |
| `one_dijkstra_s` | Thời gian chạy **1 lần** Dijkstra ngược dừng sớm từ điểm lấy hàng |
| `k_dijkstra_s` | Thời gian chạy **$K$ lần** Dijkstra từ từng shipper |
| `same_result` | `True` nếu cả hai cách chọn ra cùng một shipper |

**Cách đọc:** `one_dijkstra_s` gần như không đổi khi `K` tăng, còn `k_dijkstra_s` tăng tỷ lệ thuận theo `K`.

---

## 5. `bench_tsp.csv` — Lập lộ trình nhiều điểm (TSP)
| Cột | Ý nghĩa |
| :--- | :--- |
| `N` | Số điểm giao hàng trong một chuyến (không tính kho) |
| `dp_s` | Thời gian chạy Quy hoạch động Held-Karp (giây) |
| `greedy_s` | Thời gian chạy Tham lam Nearest Neighbor (giây) |
| `gap_avg_percent` | Độ lệch quãng đường trung bình (%) của Tham lam so với nghiệm tối ưu DP |
| `gap_max_percent` | Độ lệch lớn nhất (%) quan sát được trong các lần thử |

**Cách đọc:** `dp_s` cho thấy ngưỡng chuyển `exact_limit = 12` là hợp lý (chạy nhanh ở $N \le 10$ và cho nghiệm tối ưu $0\%$ sai lệch), còn `gap_avg_percent` cho biết mức đánh đổi chất lượng khi dùng Tham lam.

---

## 6. `bench_knapsack.csv` — Tối ưu tải trọng xe (Cái túi 0/1)
| Cột | Ý nghĩa |
| :--- | :--- |
| `N` | Số đơn hàng ứng viên |
| `dp_s` | Thời gian chạy Quy hoạch động `knapsack_01` (giây) |
| `dp_value` | Tổng giá trị tối ưu mà DP chọn được |
| `greedy_value` | Tổng giá trị mà phương pháp Tham lam (`value/weight`) chọn được |
| `bruteforce_s` | Thời gian chạy Vét cạn $2^N$ (chỉ đo với $N \le 20$) |

**Cách đọc:** Kiểm tra `dp_value >= greedy_value` (DP luôn đạt tối ưu, Tham lam có thể bị hụt giá trị ở `N` lớn) và so sánh `dp_s` với `bruteforce_s` tại `N = 20`.

---

## 7. `bench_hash.csv` & `hash_histogram.csv` — Bảng băm tra cứu đơn
| File / Cột | Ý nghĩa |
| :--- | :--- |
| `N` | Số lượng mã đơn hàng lưu trong bảng băm |
| `insert_s` | Tổng thời gian chèn `N` mã đơn vào `CustomHashTable` |
| `200_lookups_hash_s` | Thời gian tra cứu 200 mã ngẫu nhiên bằng `CustomHashTable` |
| `200_lookups_linear_s` | Thời gian tra cứu 200 mã ngẫu nhiên bằng tìm kiếm tuyến tính |
| `load_factor` | Hệ số tải $\alpha = \mathrm{size} / \mathrm{capacity}$ (luôn giữ $< 0.75$) |
| `longest_chain` | Độ dài danh sách liên kết dài nhất tại một bucket |
| `collisions` | Tổng số phần tử bị đụng độ (`size - buckets_used`) |
| `resizes` | Số lần bảng băm tự động nhân đôi kích thước |
| `chain_length`, `buckets` *(trong `hash_histogram.csv`)* | Số lượng bucket có đúng `chain_length` phần tử |

**Cách đọc:** `200_lookups_hash_s` giữ ổn định $O(1)$ khi `N` tăng mạnh, trong khi `200_lookups_linear_s` tăng tuyến tính theo `N`.
