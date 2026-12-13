# TASK 3: PHÂN CÔNG SHIPPER GẦN NHẤT (`shipper_assign.py`)

## 1. Bài toán và yêu cầu
Khi cần lấy hàng tại một vị trí `pickup_location` (thường là kho trong `main.py`), hệ thống cần quét danh sách $K$ shipper đang hoạt động trên bản đồ để chọn ra shipper có trạng thái rảnh (`is_available == True`) và có đường đi tới điểm lấy hàng ngắn nhất, cùng tuyến đường di chuyển chi tiết.

---

## 2. So sánh cách làm và lựa chọn cấu trúc dữ liệu
Nhóm chọn phương án **tìm kiếm 1 lần từ điểm lấy hàng kèm dừng sớm (Early Exit)** sử dụng `CustomMinHeap` (cho Dijkstra có trọng số) và `CustomQueue` (hàng đợi FIFO danh sách liên kết đơn tự cài đặt cho BFS không trọng số).

| Phương pháp | Độ phức tạp | Hỗ trợ đường 1 chiều & trọng số | Lý do lựa chọn / không chọn |
| :--- | :--- | :--- | :--- |
| **1 lần Dijkstra ngược + Early Exit (Đã chọn)** | $O((\|V'\|+\|E'\|)\log\|V\| + K)$ | Đầy đủ | Chỉ chạy **1 lần** trên đồ thị đảo chiều và dừng ngay khi chạm shipper rảnh đầu tiên; không phụ thuộc $K$. |
| **1 lần BFS ngược + Early Exit** | $O(\|V\|+\|E\| + K)$ | Không dùng trọng số cạnh | Phù hợp khi xét khoảng cách theo số chặng/ngã tư. |
| Dijkstra $K$ lần (`find_nearest_shipper_k_dijkstra`) | $K \times O((\|V\|+\|E\|)\log\|V\|)$ | Đầy đủ | Cài đặt thêm để **đối chứng**; chậm đi gấp $K$ lần khi số shipper tăng. |
| Khoảng cách đường chim bay (Euclidean) | $O(K)$ | Sai trên mạng lưới đường | Không phản ánh đường vòng, ngõ cụt hay đường một chiều. |

---

## 3. Giải thích thuật toán và độ phức tạp
1. **Xác định đồ thị tìm kiếm (`_search_graph`)**: Vì cần tìm đường *từ shipper $\rightarrow$ điểm lấy hàng*, nếu xuất phát ngược từ `pickup_location` trên đồ thị có hướng thì phải đi trên `graph.reversed()`. Với đồ thị vô hướng thì giữ nguyên `graph`.
2. **Đánh dấu vị trí shipper (`_build_marker`)**: Tạo mảng `marker` kích thước `graph.capacity`; với mỗi shipper rảnh, ghi nhận vào `marker[s.current_location]` nếu ô đó chưa có ai (đảm bảo tie-break theo thứ tự danh sách). Chi phí $O(|V| + K)$.
3. **Lan truyền và Dừng sớm**:
   - `find_nearest_shipper_bfs`: Dùng `CustomQueue` lan truyền theo từng lớp `hops`; gặp đỉnh có `marker[u] is not None` thì trả về ngay.
   - `find_nearest_shipper_dijkstra`: Dùng `CustomMinHeap` lan truyền theo tổng trọng số; khi rút và chốt đỉnh `u` có `marker[u] is not None` thì trả về ngay.
4. **Truy vết (`_path_to_pickup`)**: Do `parent` lưu hướng trỏ ngược về `pickup_location`, chỉ cần lần theo `cur = parent[cur]` từ vị trí shipper là thu được đúng đường đi tới điểm lấy hàng mà không cần đảo mảng.

- **Độ phức tạp**: `CustomQueue` có `enqueue`/`dequeue` $O(1)$. Dijkstra dừng sớm đạt $O((|V'| + |E'|) \log |V| + K)$ với $|V'| \ll |V|$.

---

## 4. Giải thích mã nguồn cài đặt
- **Lớp `Shipper`**: Lưu `shipper_id`, `current_location`, `is_available`, `current_order`.
- **Lớp `Node` & `CustomQueue`**: Danh sách liên kết đơn có hai con trỏ `head`, `tail` giúp các thao tác hàng đợi đạt $O(1)$.
- **Tái sử dụng đồ thị đảo chiều**: Hàm `_search_graph(graph, reverse_graph)` nhận tham số `reverse_graph` (như cách `main.py` tính `rev = graph.reversed()` một lần ở đầu `run_pipeline`) để tránh đảo đồ thị lặp lại ở mỗi chuyến.
- **Quản lý trạng thái**: `assign_order_to_shipper` chuyển shipper sang bận; `release_shipper` trả lại trạng thái rảnh và cập nhật vị trí mới (trong `main.py` là đưa về `warehouse`).

---

## 5. Kết quả thử nghiệm và đánh giá
- **Kiểm thử đúng đắn (`shipper_assign.run_tests()`)**: Đối chiếu kết quả giữa Dijkstra 1 lần và Dijkstra $K$ lần trên cả đồ thị vô hướng và có hướng, kiểm tra BFS ít chặng và trường hợp không có shipper rảnh. Kết quả: `shipper_assign: ĐẠT`.
- **Kết quả benchmark thực tế (`python test.py --quick --no-plot` trên lưới $32 \times 32$, 4 truy vấn, `khớp = True`):**
  - $K = 5$ shipper: 1 lần ngược mất $0{,}000038$ s vs $K$ lần mất $0{,}020962$ s (tăng tốc $545{,}9\times$).
  - $K = 20$ shipper: $0{,}000143$ s vs $0{,}086647$ s (tăng tốc $605{,}1\times$).
  - $K = 50$ shipper: $0{,}000053$ s vs $0{,}212415$ s (tăng tốc $4007{,}8\times$).

---

## Phụ lục: Vị trí trong báo cáo & Cấu trúc thư mục
- **Vị trí trong `BC_Nhom_2.tex`**: Mục **2.4 -- Task 3: Phân công shipper gần nhất (`shipper_assign.py`)** (`2.4.1` – `2.4.5`).
- **Cấu trúc thư mục liên quan**:
```text
project-root/
│
├── shipper_assign.py        # File mã nguồn chính của nhiệm vụ này
├── graph.py                 # Lấy đồ thị bản đồ & đồ thị đảo chiều
├── shortest_path.py         # Tái sử dụng CustomMinHeap, dijkstra, reconstruct_path
├── Docs/
│   ├── task_3_shipper_assign.md
│   └── testing/
│       └── 03_shipper_assign.md
└── test.py                  # File chạy test kiểm thử & benchmark
```
