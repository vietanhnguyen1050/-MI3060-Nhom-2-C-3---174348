# TASK 7: TRA CỨU VÀ THEO DÕI TRẠNG THÁI ĐƠN (`order_tracking.py`)

## 1. Bài toán và yêu cầu
Hệ thống cần lưu trữ toàn bộ đơn hàng đang vận hành để tra cứu tức thời theo mã đơn `order_id`, đồng thời ghi nhận đầy đủ dòng thời gian các lần thay đổi trạng thái (từ lúc tạo đơn đến khi giao thành công hoặc thất bại) và ngăn chặn việc cập nhật trạng thái sai luồng nghiệp vụ.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
Nhóm kết hợp hai cấu trúc dữ liệu tự cài đặt:
- **`CustomHashTable` (Bảng băm nối kết -- Separate Chaining)**: Lưu ánh xạ `order_id` $\rightarrow$ `TrackedOrder`.
- **`StatusHistory` (Danh sách liên kết đơn có `head` và `tail`)**: Lưu chuỗi sự kiện trạng thái của từng đơn theo đúng trình tự thời gian.

| Cấu trúc tra cứu | Tra cứu theo `order_id` | Thêm đơn mới | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **Bảng băm Separate Chaining (Đã chọn)** | $O(1)$ kỳ vọng | $O(1)$ khấu hao | Tra cứu nhanh nhất theo khóa đẳng thức, dễ cài đặt xóa (`remove`) và thống kê va chạm. |
| Mảng / Danh sách tuyến tính | $O(N)$ | $O(1)$ | Phải quét tuyến tính, chậm đi nhanh chóng khi $N$ lên hàng chục nghìn đơn. |
| Cây tìm kiếm nhị phân (BST/AVL) | $O(\log N)$ | $O(\log N)$ | Chậm hơn $O(1)$ và phức tạp cân bằng cây không cần thiết. |
| Kiểu `dict` sẵn có của Python | $O(1)$ | $O(1)$ | Không dùng làm cấu trúc tra cứu chính theo yêu cầu tự cài đặt của học phần. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Hàm băm đa thức Horner (`_hash_code`)**: Với `HASH_P = 131` và `HASH_MOD = 2^61 - 1`, tính:
   $$h = (h \times 131 + \mathrm{ord}(c)) \bmod (2^{61} - 1)$$
   Chỉ số bucket là `h % capacity`.
2. **Tái băm động (`_resize`)**: Khi hệ số tải $\alpha = \mathrm{size} / \mathrm{capacity} \ge 0{,}75$, nhân đôi dung lượng `capacity * 2` và phân phối lại toàn bộ `HashNode` vào `node.hash_code % new_capacity`.
3. **Kiểm soát luồng trạng thái (`STATUS_FLOW`)**: Trạng thái hợp lệ đi tiến theo thứ tự `CREATED` (0) $\rightarrow$ `QUEUED` (1) $\rightarrow$ `ASSIGNED` (2) $\rightarrow$ `LOADED` (3) $\rightarrow$ `IN_TRANSIT` (4) $\rightarrow$ `DELIVERED` (5) | `FAILED` (6). Hàm `_status_rank` chặn chuyển lùi hoặc cập nhật đơn đã kết thúc.

- **Độ phức tạp**: `put`, `get`, `contains`, `remove` đạt $O(1)$ kỳ vọng ($O(N)$ trường hợp xấu nhất); `_resize` tốn $O(N)$ nhưng khấu hao vào `put` vẫn là $O(1)$. `StatusHistory.append_status` đạt $O(1)$, `get_full_history` đạt $O(K)$ ($K$ là số mốc trạng thái).

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `HashNode` & `CustomHashTable`**: Mỗi `HashNode` lưu sẵn `hash_code` để khi `_resize` không cần tính lại hàm băm từ chuỗi khóa. Phương thức `bucket_stats()` xuất thống kê chi tiết (`load_factor`, `collisions`, `longest_chain`, `histogram`, `resizes`).
- **Lớp `StatusNode` & `StatusHistory`**: `current_status()` chỉ cần đọc `self.tail.status` trong $O(1)$; `get_full_history()` duyệt từ `head` đến `tail` để trả về dòng thời gian bất biến.
- **Lớp `TrackedOrder` & `OrderTrackingSystem`**: Cung cấp các API `create_order`, `update_order_status`, `track_order`, `print_timeline` và `count_by_status`.

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`order_tracking.run_tests()`)**: Kiểm tra chuỗi `put`/`get`/`remove`/cập nhật đè và `_resize` trên 500 khóa, kiểm tra chặn chuyển trạng thái sai luồng và đếm trạng thái. Kết quả: `order_tracking: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot`, 200 lần tra cứu ngẫu nhiên):**

| $N$ đơn | Bảng băm (s) | Tuyến tính (s) | Hệ số tải $\alpha$ | Chuỗi tối đa | Va chạm |
| :---: | :---: | :---: | :---: | :---: | :---: |
| 1000 | 0,00036 | 0,0042 | 0,488 | 4 | 200 |
| 10000 | 0,00029 | 0,0295 | 0,610 | 5 | 2416 |
| 30000 | 0,00035 | 0,0759 | 0,458 | 6 | 5468 |

Thời gian tra cứu giữ ổn định quanh `0,00035 s` khi $N$ tăng tới `30.000` (nhanh hơn tìm kiếm tuyến tính trên $200$ lần), hệ số tải luôn dưới ngưỡng `0,75` và chuỗi va chạm dài nhất chỉ là `6`.

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.8 -- Task 7: Tra cứu và theo dõi trạng thái đơn (`order_tracking.py`)** (`2.8.1` – `2.8.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── order_tracking.py        # File mã nguồn chính của nhiệm vụ này
├── order_queue.py           # Liên kết thông tin Order
├── Docs/
│   ├── task_7_order_tracking.md
│   └── testing/
│       └── 07_order_tracking.md
└── test.py                  # File chạy test kiểm thử & benchmark
```
