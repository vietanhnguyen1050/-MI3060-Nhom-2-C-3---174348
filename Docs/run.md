# Hướng dẫn chạy chương trình và các tùy chọn (`Docs/run.md`)

Tài liệu này tổng hợp tất cả các lệnh chạy chương trình chính, kiểm thử, benchmark và biên dịch báo cáo trong dự án.

---

## 1. Chạy hệ thống điều phối End-to-End (`main.py`)

### Cú pháp tổng quát
```bash
python main.py <orders.csv> [tùy chọn]
```

### Danh sách các tùy chọn (Options)
| Tùy chọn | Mặc định | Ý nghĩa |
| :--- | :--- | :--- |
| `<orders.csv>` | *(Bắt buộc)* | Đường dẫn file CSV danh sách đơn hàng |
| `--map <file>` | `data/map_large.txt` | Đường dẫn file bản đồ `.txt` |
| `--shippers <số>` | `5` | Số lượng shipper trên bản đồ |
| `--capacity <số>` | `100.0` | Tải trọng tối đa của mỗi xe (kg) |
| `--batch <số>` | `10` | Số đơn tối đa rút mỗi chuyến (nếu $\le 12$ dùng TSP chính xác DP, $> 12$ dùng Tham lam) |
| `--warehouse <id>` | `0` | ID đỉnh kho xuất phát |
| `--report <file>` | `None` | Xuất bảng tổng kết trạng thái đơn ra file CSV |

### Ví dụ chạy thực tế với dữ liệu trong `data/`
```bash
# Chạy mặc định (10 đơn trên map_large.txt)
python main.py data/test_orders_10.csv

# Chạy trên bản đồ mô phỏng nội thành Hà Nội
python main.py data/test_orders_10.csv --map data/map_hanoi_realistic.txt

# Chạy 100 đơn trên bản đồ vừa, xuất báo cáo ra results/report_100.csv
python main.py data/test_orders_100.csv --map data/map_medium.txt --shippers 8 --capacity 150 --batch 10 --report results/report_100.csv

# Chạy 1000 đơn trên bản đồ lớn
python main.py data/test_orders_1000.csv --map data/map_large.txt --shippers 10 --capacity 200 --batch 12 --report results/report_1000.csv
```

---

## 2. Chạy kiểm thử và Benchmark (`test.py`)

### Cú pháp & Tùy chọn
| Lệnh | Ý nghĩa |
| :--- | :--- |
| `python test.py` | Chạy kiểm thử đúng đắn toàn bộ + benchmark đầy đủ (xuất CSV & ảnh PNG vào `results/` nếu có `matplotlib`) |
| `python test.py --quick` | Chạy kiểm thử đúng đắn + benchmark kích thước nhỏ (chạy nhanh) |
| `python test.py --no-bench` | Chỉ chạy kiểm thử đúng đắn các mô-đun và tích hợp toàn hệ thống |
| `python test.py --no-plot` | Không vẽ biểu đồ PNG (chỉ xuất số liệu CSV) |
| `python test.py --quick --no-plot` | Chạy benchmark nhanh và chỉ xuất số liệu CSV |

---

## 3. Chạy kiểm thử riêng từng mô-đun (`run_tests`)

Mỗi mô-đun đều có hàm `run_tests(verbose=True)` để kiểm thử độc lập:

```bash
# 1. Bản đồ & Đồ thị
python -c "import graph; graph.run_tests(True)"

# 2. Tìm đường ngắn nhất (Dijkstra & Min-Heap)
python -c "import shortest_path; shortest_path.run_tests(True)"

# 3. Phân công shipper gần nhất (BFS & Dijkstra dừng sớm)
python -c "import shipper_assign; shipper_assign.run_tests(True)"

# 4. Lập lộ trình nhiều điểm (TSP)
python -c "import route_planner; route_planner.run_tests(True)"

# 5. Hàng đợi đơn hàng (FIFO & Priority Queue)
python -c "import order_queue; order_queue.run_tests(True)"

# 6. Xếp hàng lên xe (Knapsack 0/1 & Stack LIFO)
python -c "import truck_loading; truck_loading.run_tests(True)"

# 7. Tra cứu & Theo dõi trạng thái đơn (Hash Table & Linked List)
python -c "import order_tracking; order_tracking.run_tests(True)"
```

---

## 4. Lệnh chạy nhanh từng chức năng đơn lẻ

### Tìm đường ngắn nhất giữa 2 điểm trên bản đồ
```bash
python -c "from graph import Graph; from shortest_path import find_shortest_path, print_path; g = Graph().load_from_file('data/map_hanoi_realistic.txt'); p, d = find_shortest_path(g, 0, 29); print_path(p, d, g)"
```

### Lập lộ trình giao nhiều điểm (TSP)
```bash
python -c "from graph import Graph; from route_planner import plan_multi_stop_route; g = Graph().load_from_file('data/map_hanoi_realistic.txt'); print(plan_multi_stop_route(g, 0, [3, 6, 9, 29]))"
```

### Hiển thị cấu trúc đồ thị bản đồ
```bash
python -c "from graph import Graph; Graph().load_from_file('data/map_small.txt').display()"
```

---

## 5. Biên dịch báo cáo LaTeX (`Latex/Main/BC_Nhom_2.tex`)

Chạy 2 lần liên tiếp để cập nhật đầy đủ mục lục và tham chiếu chéo:
```powershell
cd Latex\Main
pdflatex -interaction=nonstopmode BC_Nhom_2.tex
pdflatex -interaction=nonstopmode BC_Nhom_2.tex
```
