# KIẾN TRÚC TỔNG THỂ DỰ ÁN VÀ LỘ TRÌNH VIẾT BÁO CÁO

---

## 1. TỔNG QUAN & PHẠM VI SẢN PHẨM
- **Đề tài**: Ứng dụng cấu trúc dữ liệu và giải thuật trong giao hàng nội thành (học phần *Cấu trúc dữ liệu và Giải thuật*).
- **Phạm vi thực tế đã triển khai**:
  - Chương trình Python chạy trên **terminal (CLI)** và xuất kết quả dưới dạng **văn bản** (`main.py`) hoặc bảng/biểu đồ kiểm thử (`test.py` xuất ra `results/*.csv`, `results/*.png`).
  - Toàn bộ cấu trúc dữ liệu và thuật toán lõi được **tự cài đặt bằng Python thuần**, không sử dụng thư viện cấu trúc dữ liệu/đồ thị có sẵn (`networkx`, `heapq`, `collections.deque`, `dict` làm bảng băm chính cho tra cứu đơn...).
- **Phân định rõ phạm vi** (theo `Latex/Main/READMELATEX.md`):
  - **Đã triển khai**: 7 module độc lập (`graph.py`, `shortest_path.py`, `shipper_assign.py`, `route_planner.py`, `order_queue.py`, `truck_loading.py`, `order_tracking.py`), kịch bản tích hợp end-to-end (`main.py`), và bộ kiểm thử + benchmark (`test.py`).
  - **Định hướng mở rộng (chưa cài đặt)**: Giao diện đồ họa (GUI/web/mobile), kết nối GPS hoặc dữ liệu giao thông thời gian thực.

---

## 2. THỨ TỰ SẮP XẾP ĐƯA VÀO BÁO CÁO (`BC_Nhom_2.tex`)

Để tránh lặp ý giữa lý thuyết, thiết kế và thử nghiệm, 7 nhiệm vụ được sắp xếp theo trình tự logic **từ nền tảng đồ thị $\rightarrow$ thuật toán định tuyến $\rightarrow$ xử lý đơn hàng & xếp dỡ $\rightarrow$ theo dõi lịch sử** và phân bổ vào Chương 2 của báo cáo như sau:

| Thứ tự viết | File Tài Liệu | Module | Nội dung đưa vào Mục 2.1 (Thuật toán) | Nội dung đưa vào Mục 2.2 (Thiết kế & Code) | Nội dung đưa vào Mục 2.3 (Thử nghiệm) |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **1** | [task_1_graph.md](./task_1_graph.md) | `graph.py` | Biểu diễn đồ thị có trọng số (Danh sách kề tự cài đặt) | `Edge`, `Graph`, đọc/ghi file `.txt` | `graph.run_tests()`, `generate_grid_map` |
| **2** | [task_2_shortest_path.md](./task_2_shortest_path.md) | `shortest_path.py` | Min-Heap & thuật toán Dijkstra (lazy deletion) | `CustomMinHeap`, `dijkstra`, `dijkstra_linear` | `bench_dijkstra` (Heap vs Tuyến tính) |
| **3** | [task_3_shipper_assign.md](./task_3_shipper_assign.md) | `shipper_assign.py` | BFS & Dijkstra dừng sớm trên đồ thị ngược | `CustomQueue`, `Shipper`, `_search_graph` | `bench_shipper` (1 lần vs $K$ lần) |
| **4** | [task_4_route_planner.md](./task_4_route_planner.md) | `route_planner.py` | Ma trận khoảng cách, TSP Held-Karp DP vs Nearest Neighbor | `build_cost_matrix`, `plan_multi_stop_route` | `bench_tsp` (thời gian & gap % sai số) |
| **5** | [task_5_order_queue.md](./task_5_order_queue.md) | `order_queue.py` | Queue liên kết FIFO & Binary Max-Heap | `StandardOrderQueue`, `PriorityOrderQueue`, `OrderDispatcher`, CSV | `bench_order_queue`, chạy với `testcases/*.csv` |
| **6** | [task_6_truck_loading.md](./task_6_truck_loading.md) | `truck_loading.py` | Quy hoạch động Cái túi 0/1 & Ngăn xếp Stack LIFO | `CustomStack`, `knapsack_01`, `load_truck_for_route` | `bench_knapsack` (DP vs Tham lam vs Vét cạn) |
| **7** | [task_7_order_tracking.md](./task_7_order_tracking.md) | `order_tracking.py` | Bảng băm Separate Chaining (Horner) & Danh sách liên kết | `CustomHashTable`, `StatusHistory`, `OrderTrackingSystem` | `bench_hash` (tra cứu & thống kê va chạm) |

---

## 3. LUỒNG TÍCH HỢP END-TO-END TRONG `main.py`

Khi viết mục **2.2.2 Lưu đồ và quy trình xử lý** trong `BC_Nhom_2.tex`, luồng tích hợp thực tế của `run_pipeline()` diễn ra như sau:

```text
[Đầu vào: bản đồ .txt + danh sách đơn hàng .csv]
        │
        ▼
[1. Tiếp nhận đơn]   dijkstra(graph, warehouse) lọc đơn tới được & vừa tải trọng
                     -> OrderTrackingSystem ghi CREATED -> QUEUED
                     -> OrderDispatcher đưa vào PriorityOrderQueue / StandardOrderQueue
        │
        ▼  (Lặp từng chuyến cho đến khi hàng đợi rỗng)
[2. Rút lô đơn]      OrderDispatcher lấy tối đa batch_size đơn ưu tiên cao nhất
        │
        ▼
[3. Chọn shipper]    find_nearest_shipper_dijkstra(...) trên đồ thị đảo chiều tìm shipper rảnh gần kho nhất
        │
        ▼
[4. Chọn tải trọng]  knapsack_01(batch, capacity) chọn đơn tối đa giá trị; đơn dư trả lại hàng đợi
                     -> Cập nhật trạng thái ASSIGNED
        │
        ▼
[5. Lập lộ trình]    plan_multi_stop_route(...) (DP nếu <= 12 điểm, Tham lam nếu > 12 điểm)
        │
        ▼
[6. Xếp & Giao hàng] load_truck_for_route(...) đẩy vào CustomStack theo thứ tự ngược lộ trình (LOADED -> IN_TRANSIT)
                     -> Lần lượt deliver_next_stop() (pop LIFO), tính giờ đến, kiểm tra trễ hạn -> DELIVERED
```

*(Lưu ý thiết kế thực tế: trong `main.py`, bước chọn đơn bằng `knapsack_01` được thực hiện **trước** `plan_multi_stop_route` để lộ trình chỉ đi qua các điểm có đơn thực sự được xếp lên xe.)*

---

## 4. KẾT QUẢ KIỂM THỬ TỔNG THỂ ĐÃ XÁC NHẬN
Khi chạy `python test.py --no-bench`, toàn bộ kiểm thử đúng đắn của cả 7 module và bài test tích hợp toàn hệ thống (`test_integration`) đều cho kết quả **ĐẠT**.
Để bổ sung bảng số liệu thực nghiệm và biểu đồ PNG vào Chương 2.3 của báo cáo, nhóm chạy thêm:
```bash
python test.py
```
Kết quả thực tế sẽ được xuất ra thư mục `results/` (`bench_*.csv` và `bench_*.png`).
