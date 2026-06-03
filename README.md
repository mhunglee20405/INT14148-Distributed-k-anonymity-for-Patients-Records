# ĐỒ ÁN: THUẬT TOÁN ẨN DANH K-ANONYMITY TRÊN KIẾN TRÚC Y TẾ PHÂN TÁN

## 1. Kiến Trúc Hệ Thống & Phân Mảnh Dữ Liệu (Distributed Context)

Hệ thống giả lập môi trường xuất bản dữ liệu y tế phân tán theo mô hình **Horizontal Fragmentation (Phân mảnh ngang)** nhằm bảo vệ quyền riêng tư của bệnh nhân ngay tại nguồn (Privacy-by-Design).

- **Node A (Trạm y tế A - Port 5001):** Quản lý độc lập nguồn dữ liệu cục bộ tại `data/site_a.csv`.
- **Node B (Trạm y tế B - Port 5002):** Quản lý độc lập nguồn dữ liệu cục bộ tại `data/site_b.csv`.
- **Coordinator (Bộ điều phối trung tâm):** Đóng vai trò thiết lập phiên kết nối, tính toán hợp nhất bảng tần suất toàn cục và ra quyết định xuất bản dữ liệu an toàn.

### Giao thức Tổng hợp Phân tán (Distributed Aggregation Protocol)

Hệ thống tuyệt đối không tập trung dữ liệu thô nhạy cảm về một chỗ để xử lý. Thay vào đó, quy trình tìm kiếm chiến lược ẩn danh tuân thủ giao thức an toàn:

1. Coordinator phát tán cấu hình tham số làm mờ (Strategy) xuống các Site.
2. Các Node tự chạy thuật toán làm mờ cục bộ và chỉ gửi trả về bảng đếm tần suất nhóm (Metadata), không gửi bản ghi chi tiết và thuộc tính bệnh lý.
3. Coordinator cộng gộp số đếm toàn mạng để kiểm tra điều kiện an toàn, nếu thỏa mãn mới tiến hành thu thập dữ liệu đã được làm mờ an toàn để xuất bản.

---

## 2. Mô Hình Mối Nguy Hại (Threat Model)

Hệ thống được thiết kế chủ động để phòng chống và chặn đứng hai vectơ tấn công kinh điển trong an toàn dữ liệu:

### Mối nguy hại 1: Nghe lén thông tin trên đường truyền mạng (Network Sniffing Attack)

- **Tình huống giả lập:** Hacker đặt một bộ dò gói tin (Sniffer) trên đường truyền kết nối giữa Node cục bộ và Bộ điều phối trung tâm trong quá trình hệ thống đang tìm kiếm giải pháp đồng thuận.
- **Mục tiêu chặn đứng:** Không cho phép hacker tiếp cận được bất kỳ hồ sơ y tế thô, danh tính cá nhân hoặc thông tin bệnh lý nhạy cảm (`Disease`) nào chạy trên mạng.

### Mối nguy hại 2: Tấn công liên kết danh tính trên dữ liệu công khai (Identity Linkage Attack)

- **Tình huống giả lập:** Sau khi file kết quả được xuất bản công khai, hacker sử dụng một nguồn dữ liệu nền biết trước từ môi trường bên ngoài (Vd: Biết mục tiêu là Nam, 25 tuổi, cư trú tại vùng có mã ZipCode 70001) để đối chiếu trực tiếp vào file kết quả nhằm suy diễn ra bệnh lý nhạy cảm của mục tiêu.
- **Mục tiêu chặn đứng:** Tung hỏa mù hacker bằng cách ép mục tiêu luôn bị hòa lẫn vào một nhóm tương đương có ít nhất k cá nhân mang thuộc tính nền giống hệt nhau nhưng có bệnh lý hoàn toàn khác biệt.

---

## 3. Bản Chất Toán Học & Đo Lường Bảo Mật (Privacy Math)

### Điều kiện K-Anonymity Toàn cục

Hệ thống áp dụng thuật toán kiểm tra tính ẩn danh toàn cục nghiêm ngặt. Một chiến lược làm mờ được coi là đạt chuẩn an toàn khi và chỉ khi:
Với mọi nhóm tương đương (Equivalence Class) được hình thành dựa trên tập thuộc tính định danh bán phần QI = {Age, Gender, ZipCode} sau khi cộng gộp số đếm từ tất cả các Node phân tán, tổng số lượng bản ghi (Count) phải thỏa mãn:

```text
Tổng số bản ghi trong nhóm (Count) >= K (với K = 5)
```
