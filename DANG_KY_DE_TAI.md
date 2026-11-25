# Bản đăng ký đề tài — Hướng 3.10: Tai nạn giao thông Chicago 2024

MTH10605 · 25/11/2026

## 1. Câu hỏi phân tích

Nhóm: 14 · Lớp: 24KDL · Hướng đề tài 3.10 (dữ liệu mở về giao thông và tai nạn).

**Năm 2024 ở Chicago, tỷ lệ người bị thương nặng hoặc tử vong (KSI) chênh bao nhiêu điểm phần trăm giữa ban đêm và ban ngày đối với người đi bộ, người đi xe đạp và người trên ô tô? Riêng người trên xe con, xe từ 15 năm tuổi trở lên có tỷ lệ KSI gấp bao nhiêu lần xe dưới 5 năm tuổi?**

Câu trả lời là một bảng so sánh nhóm người × ngày/đêm kèm các con số: tỷ lệ KSI (%) từng ô, chênh lệch ngày–đêm (điểm %), và tỷ số KSI giữa xe đời cũ với xe đời mới (lần). KSI gồm mức thương tật `FATAL` và `INCAPACITATING INJURY`.

## 2. Nguồn dữ liệu

Ba bảng của cổng dữ liệu mở thành phố Chicago, lấy qua REST API Socrata có phân trang, lọc năm 2024.

| Bảng | Số dòng 2024 | Khoá | Trường dùng |
| --- | ---: | --- | --- |
| [Traffic Crashes – Crashes](https://data.cityofchicago.org/d/85ca-t3if) | 112.056 vụ | `crash_record_id` | Ngày giờ, điều kiện ánh sáng, thời tiết, tốc độ giới hạn |
| [Traffic Crashes – Vehicles](https://data.cityofchicago.org/d/68nd-jvt3) | 228.316 đơn vị | `vehicle_id`; (`crash_record_id`, `unit_no`) | Loại đơn vị, loại xe, hãng, năm sản xuất |
| [Traffic Crashes – People](https://data.cityofchicago.org/d/u6pd-qa9d) | 246.702 người | `person_id`; khoá ngoài `crash_record_id`, `vehicle_id` | Loại người, mức thương tật, tuổi |

Giấy phép: [Data Terms of Use của City of Chicago](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html), dữ liệu công bố công khai; sản phẩm dẫn xuất ghi kèm đoạn miễn trừ của thành phố. Mô tả tập dữ liệu nêu đã loại mọi thông tin định danh cá nhân.

Bảng người được ghép trái với bảng vụ theo `crash_record_id` và với bảng phương tiện theo `vehicle_id`. Thiếu bảng vụ thì không có điều kiện ánh sáng; thiếu bảng phương tiện thì không có đời xe; thiếu bảng người thì không có mức thương tật từng người.

## 3. Bằng chứng đạt mục 3.11

| Điều kiện | Bằng chứng (số liệu khảo sát bằng pandas) |
| --- | --- |
| 1. Hai nguồn ghép bằng khoá | Ba bảng khác lược đồ, cùng trang công bố, ghép theo khoá. Khoá khớp 100%; hai phép ghép `many_to_one` giữ nguyên 246.702 dòng |
| 2. Tệp ≥ 5 MB hoặc API phân trang | Có cả hai: API phân trang `$limit`/`$offset` (50.000 dòng mỗi trang) và mỗi bảng 70–85 MB khi lưu CSV |
| 3. ≥ 20.000 dòng sau khi hợp nhất | 246.702 dòng mức người |
| 4. ≥ 3/4 khuyết tật | Đủ cả 4: **thiếu** (70.305 người thiếu tuổi, 37.715 xe thiếu năm, giá trị gác `UNKNOWN` ở ánh sáng, thời tiết); **trùng** (236 dòng xe dư theo khoá vụ–số thứ tự xe, 139 nhóm là dòng rỗng kèm dòng đầy đủ); **kiểu sai** (mã `vehicle_id`, tuổi, năm xe bị đọc thành số thực; 136 năm xe vượt 2025 như `9999`; 321 mã bưu chính như `UNKNOWN`, `606041`); **danh mục chưa chuẩn hoá** (88 cách viết sai của CHICAGO như `CHICAG`, `CHICGO`) |
| 5. Có cột ngày giờ, giấy phép cho phép học tập | Cột `crash_date`. Dữ liệu công bố công khai theo Terms of Use, đã loại thông tin định danh |

## 4. Dự kiến danh sách lớp

| Lớp | Tệp | Trách nhiệm |
| --- | --- | --- |
| `NguonDuLieu(ABC)` → `NguonVaCham`, `NguonPhuongTien`, `NguonNguoi` | `lop_co_so.py`, `nap.py` | Đọc thư mục trang CSV của một bảng qua cùng giao diện `doc()`, mỗi lớp con khai báo cột và kiểu riêng |
| `BoTaiDuLieu` | `nap.py` | Tải đủ mọi trang của ba bảng qua API vào `data/raw/` khi chưa có, lần sau dùng bộ đệm |
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra `cau_hinh.yaml` |
| `BoLamSach(ABC)` → `BoLamSachVaCham`, `BoLamSachPhuongTien`, `BoLamSachNguoi`; `BoThongKeLamSach` | `lam_sach.py` | Khuôn làm sạch chung và quy tắc riêng từng bảng; đếm bốn loại khuyết tật đã xử lý |
| `BoGhepNguon` | `lam_sach.py` | Ghép người với vụ và xe, bảo đảm không nhân dòng, ghi lại dòng không khớp |
| `BoPhanNhom`, `BoPhanTich` | `phan_tich.py` | Gán nhóm người, ánh sáng, đời xe; tổng hợp và tính các con số trả lời câu hỏi |
| `BieuDo(ABC)` → 3 lớp con, `BoVeBieuDo` | `bieu_do.py` | Mỗi lớp con vẽ một biểu đồ; `BoVeBieuDo` lưu PNG từ 150 dpi |
| `LoiDoAn(Exception)` và các lớp con | `lop_co_so.py` | Mọi lỗi do chương trình chủ động phát ra |

Đối chiếu mục 5.1:

- **Phương thức đặc biệt:** `__repr__` và `__len__` của `NguonDuLieu`, dùng khi ghi nhật ký; `CauHinh.__getitem__`.
- **Quan hệ chứa:** `BoPhanTich` nhận `CauHinh` và `BoPhanNhom` qua `__init__`.
- **`@classmethod`:** `BoLamSach.cho_bang()` chọn lớp làm sạch theo cột khoá của bảng.
- **`@staticmethod`:** quy tắc chọn dòng giữ lại trong nhóm xe trùng khoá.
- **`@property`:** `BoGhepNguon.so_dong_khong_khop`.

Công việc đòi thiết kế lớp: ba bảng cùng một khuôn làm sạch nhưng khác quy tắc riêng, quy tắc chọn dòng trong nhóm xe trùng khoá, và tải API phân trang có bộ đệm.

## 5. Phân công

| MSSV | Thành viên | Mô-đun và lớp | Tài liệu và đầu ra | Slide |
| --- | --- | --- | --- | --- |
| 24280035 | Khiêm | `nap.py`, `lop_co_so.py`, `cau_hinh.py`: các lớp nguồn, `BoTaiDuLieu`, `CauHinh`, các lớp ngoại lệ | Notebook khảo sát, `test_nap.py`, bản đăng ký | 1–3 |
| 24280108 | Tiến | `lam_sach.py`: `BoLamSach` và 3 lớp con, `BoThongKeLamSach`, `BoGhepNguon` | `tu_dien_du_lieu.md`, `test_lam_sach.py`, sơ đồ lớp | 4–6 |
| 24280014 | Huy | `phan_tich.py`: `BoPhanNhom`, `BoPhanTich` | `ket_qua/bang/`, `tom_tat.json`, `test_phan_tich.py`, đối chiếu số liệu | 10–11 |
| 24280075 | Khang | `bieu_do.py`, `chay.py`: `BieuDo` và các lớp con, `BoVeBieuDo` | Biểu đồ, `test_bieu_do.py`, README, `SLIDE.pdf`, demo | 7–9 |

Mỗi người viết ít nhất 2 kiểm thử cho hàm công khai mình phụ trách và có từ 10 commit trở lên trên nhánh riêng.
