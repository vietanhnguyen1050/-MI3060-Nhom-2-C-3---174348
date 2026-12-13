# Hướng dẫn cho AI hỗ trợ báo cáo

## Bối cảnh đề tài

Đây là báo cáo học phần **Cấu trúc dữ liệu và Giải thuật** của sinh viên, với
đề tài **Ứng dụng cấu trúc dữ liệu và thuật toán trong giao hàng nội thành**.
Đây là bài tập học thuật nhằm vận dụng kiến thức đã học, không phải tài liệu
thiết kế hay báo cáo nghiệm thu một sản phẩm logistics thương mại.

## Mức độ và cách trình bày

- Viết bằng tiếng Việt, văn phong báo cáo học thuật rõ ràng, vừa sức sinh viên.
- Giải thích thuật toán và cấu trúc dữ liệu theo từng bước; tránh giả định người
  viết có kinh nghiệm chuyên sâu hoặc dùng thuật ngữ nâng cao mà không giải thích.
- Không phóng đại phạm vi, mức độ hoàn thiện hay chất lượng của chương trình.
  Chỉ mô tả tính năng, kết quả và số liệu đã được xác nhận từ mã nguồn hoặc lần
  chạy thực tế.
- Không tự tạo kết quả đo hiệu năng, dữ liệu, trích dẫn hoặc tài liệu tham khảo.
  Nếu thiếu thông tin, ghi rõ chỗ cần nhóm bổ sung thay vì suy đoán.

## Phạm vi sản phẩm

Sản phẩm của đề tài dừng ở chương trình Python chạy trên terminal và đầu ra văn
bản của chương trình. Không mô tả hoặc ngầm khẳng định dự án có giao diện
GUI/web/mobile, thiết kế UI/UX, dịch vụ triển khai, định vị GPS, dữ liệu giao
thông trực tiếp hay khả năng vận hành như một sản phẩm thực tế, trừ khi mã nguồn
và tài liệu dự án chứng minh rõ có các thành phần đó.

## Nội dung chuyên môn

Các nội dung có thể thuộc phạm vi báo cáo, tùy theo mức độ đã được cài đặt:

- Mô hình hóa mạng lưới đường bằng đồ thị có trọng số.
- Tìm đường bằng Dijkstra; chỉ dùng BFS để tối ưu đường đi khi đồ thị không
  trọng số hoặc mọi cạnh có cùng trọng số.
- Phân công shipper theo vị trí, trạng thái và khả năng tiếp cận.
- Lập lộ trình nhiều điểm bằng láng giềng gần nhất; có thể so sánh với quay lui
  hoặc quy hoạch động ở quy mô nhỏ nếu có triển khai.
- Quản lý hàng chờ bằng queue/priority queue; xếp hàng bằng stack; lựa chọn kiện
  theo giới hạn tải trọng bằng bài toán cái túi.
- Tra cứu đơn bằng bảng băm và lưu lịch sử trạng thái bằng danh sách liên kết.
- Đọc/ghi dữ liệu và phân tích độ phức tạp, kiểm thử chương trình.

chỉ dừng ở mức ý tưởng. Phân biệt rõ nội dung **đã triển khai**, **đang khảo
sát** và **định hướng mở rộng**.

## Khi chỉnh sửa báo cáo LaTeX

- Giữ nguyên cấu trúc, nhãn mục, thông tin nhóm và định dạng hiện có nếu không
  được yêu cầu thay đổi.
- Tránh lặp ý giữa các chương; phần lý thuyết giải thích nguyên lý, phần thiết
  kế mô tả cách nhóm áp dụng, phần thử nghiệm nêu dữ liệu và kết quả thực tế.
- Chỉ đưa hình, bảng, mã nguồn hoặc ảnh chụp đầu ra terminal khi có nội dung
  tương ứng trong dự án.
- Sau khi sửa LaTeX, biên dịch bằng pdfLaTeX và kiểm tra lỗi, cảnh báo bố cục
  đáng chú ý, mục lục và PDF đầu ra.
