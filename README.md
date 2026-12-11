# Tai nạn giao thông Chicago 2024: tỷ lệ KSI theo nhóm người, ánh sáng và đời xe

Đồ án cuối kỳ môn Python cho Khoa học Dữ liệu (MTH10605) của nhóm 14, lớp 24KDL. Nhóm ghép dữ liệu về vụ va chạm, phương tiện và người liên quan để phân tích mức độ nghiêm trọng của các vụ tai nạn được ghi nhận tại Chicago trong năm 2024.

## Cau hoi phan tich

Năm 2024 ở Chicago, tỷ lệ KSI chênh bao nhiêu điểm phần trăm giữa ban đêm và ban ngày theo nhóm người? Riêng người trên xe con, xe từ 15 năm tuổi trở lên có tỷ lệ KSI gấp bao nhiêu lần xe dưới 5 năm tuổi?

KSI (*killed or seriously injured*) gồm hai mức thương tật `FATAL` và `INCAPACITATING INJURY`. Tỷ lệ KSI bằng số người thuộc hai mức này chia cho số người đã biết mức thương tật trong từng nhóm. So sánh ngày và đêm áp dụng cho người đi bộ, người đi xe đạp và người trên ô tô.

## Nguon du lieu

Ba bảng lấy từ Chicago Data Portal qua Socrata, lọc theo `crash_date` từ ngày 01/01/2024 đến trước ngày 01/01/2025. Số dòng và số cột dưới đây thuộc bộ CSV thô của nhóm.

| Bảng | Số dòng | Số cột | Khóa và dữ liệu dùng | Nguồn |
| --- | ---: | ---: | --- | --- |
| Vụ va chạm | 112.056 | 49 | `crash_record_id`, thời điểm, giờ và điều kiện ánh sáng | [Traffic Crashes - Crashes](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data) |
| Phương tiện | 228.316 | 71 | `vehicle_id`, loại và năm sản xuất xe | [Traffic Crashes - Vehicles](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3/about_data) |
| Người | 246.702 | 29 | `person_id`, `crash_record_id`, `vehicle_id`, nhóm người và mức thương tật | [Traffic Crashes - People](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d/about_data) |

Chương trình ghép bảng người với bảng vụ theo `crash_record_id` và với bảng phương tiện theo `vehicle_id`. Xem ý nghĩa các cột sử dụng trong [từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md).

Thành phố Chicago cung cấp dữ liệu theo hiện trạng. Dữ liệu có thể được cập nhật theo thời gian và người dùng tự chịu trách nhiệm khi sử dụng. [City of Chicago Data Terms of Use](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html)

> This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org, the official website of the City of Chicago.

## Cach chay

### Cài đặt

Cài Python 3.14 rồi mở PowerShell ở thư mục gốc của kho. Tạo môi trường ảo và cài các phiên bản thư viện đã ghim.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Tải dữ liệu

Tải ba CSV của nhóm để tái lập các số liệu trong README. Tạo các thư mục tương ứng và lưu mỗi CSV thành `trang_001.csv` theo bảng dưới. Mỗi thư mục chứa một bản CSV của bộ dữ liệu này.

| Tệp cần tải | Nơi lưu trong kho | Kích thước (byte) |
| --- | --- | ---: |
| [CSV vụ va chạm](https://drive.google.com/file/d/1QJj6iBIkqomFIxx9AvZAfKutGwDPQ9gW/view) | `data/raw/chicago/va_cham/trang_001.csv` | 62.084.644 |
| [CSV phương tiện](https://drive.google.com/file/d/1PBsbw-dh8aixSFffAYCtb5Cx4HomCOiN/view) | `data/raw/chicago/phuong_tien/trang_001.csv` | 73.314.604 |
| [CSV người](https://drive.google.com/file/d/18OlJqLBOLgCT_DjL3FeeOXTa6ib2N94d/view) | `data/raw/chicago/nguoi/trang_001.csv` | 75.953.327 |

Kiểm tra mã SHA-256 của ba tệp theo thứ tự vụ, phương tiện, người.

```powershell
Get-FileHash -Algorithm SHA256 data/raw/chicago/va_cham/trang_001.csv
Get-FileHash -Algorithm SHA256 data/raw/chicago/phuong_tien/trang_001.csv
Get-FileHash -Algorithm SHA256 data/raw/chicago/nguoi/trang_001.csv
```

```text
be27a5d454e7131d3c07f43a02e923f0e4f7468a90943342ebc7cc08145f095a
a36ec3f98e2cc18556afff390e240850a9ede4720017b17c376b27245295da19
588fae6e6b3e312f6c1f1b9f1691b0be7e510d386bd9326d90cf1f62ae8e9d2c
```

Nếu bảng chưa có CSV, giai đoạn `nap` dùng mạng để tải theo mục `drive` trong cấu hình, hoặc dùng API Socrata khi bảng đó chưa có mã tệp Drive. Dùng ba CSV đã kiểm tra mã băm ở trên để tái lập đúng bản dữ liệu đã phân tích.

### Chạy chương trình

Chạy toàn bộ chương trình bằng một lệnh. Khi đã đặt đủ ba CSV như trên, lệnh chạy được ngoại tuyến.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca
```

Để chạy từng bước, thực hiện theo thứ tự:

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan nap
.\.venv\Scripts\python.exe chay.py --giai-doan lam-sach
.\.venv\Scripts\python.exe chay.py --giai-doan phan-tich
.\.venv\Scripts\python.exe chay.py --giai-doan bieu-do
```

`nap` đọc các CSV trong từng thư mục nguồn và tạo ba bảng trung gian. `lam-sach` làm sạch ba bảng đó rồi ghép thành bảng người. `phan-tich` đọc bảng đã ghép, xuất các bảng KSI và tạo JSON tổng hợp. `bieu-do` đọc bảng đã ghép và JSON, xuất các hình rồi ghi danh sách hình vào JSON. Nếu chạy lại riêng `phan-tich`, chạy tiếp `bieu-do` để cập nhật danh sách hình.

### Cấu hình

`--cau-hinh` mặc định dùng `cau_hinh.yaml` ở gốc kho. Để dùng bản cấu hình khác, thay đường dẫn trong lệnh dưới đây.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

| Mục trong YAML | Thiết lập |
| --- | --- |
| `duong_dan` | Vị trí dữ liệu thô, tệp trung gian, bảng đã ghép, bảng kết quả, hình, JSON và nhật ký. Các đường dẫn được tính từ thư mục gốc. |
| `nam`, `api`, `drive` | Năm lọc dữ liệu, mã bảng và tham số phân trang Socrata, mã tệp Drive và SHA-256. Dùng dữ liệu thô tương ứng khi đổi năm. |
| `cot_tai`, `cot_bat_buoc`, `lam_sach` | Cột cần đọc, cột bắt buộc, mã biểu thị giá trị thiếu, miền hợp lệ và lược đồ ghép. |
| `phan_tich` | Mức thương tật được tính là KSI, cách chia nhóm, mốc tuổi xe và mẫu số tối thiểu (mặc định 300 người). |
| `bieu_do`, `seed` | Danh sách hình, độ phân giải PNG và giá trị seed cố định lưu trong tệp tổng hợp. |

### Kiểm thử

Chạy `pytest -q` trong môi trường ảo. Có thể gọi trực tiếp từ PowerShell mà không cần kích hoạt môi trường.

```powershell
.\.venv\Scripts\pytest.exe -q
```

Bộ kiểm thử dùng dữ liệu mẫu và chạy được ngoại tuyến.

## Cau truc thu muc

| Đường dẫn | Nội dung |
| --- | --- |
| `chay.py` | Điều phối nạp, làm sạch và ghép, phân tích, vẽ biểu đồ. |
| `cau_hinh.yaml` | Đường dẫn, nguồn dữ liệu, quy tắc làm sạch, ngưỡng phân tích và cấu hình biểu đồ. |
| `src/tai_nan_giao_thong/` | Các lớp và sáu hàm công khai của gói. |
| `tests/` | Kiểm thử bằng pytest và các CSV nhỏ trong `tests/du_lieu_mau/`. |
| `notebooks/` | Notebook khảo sát ban đầu trên dữ liệu thô. |
| `tai_lieu/` | Từ điển dữ liệu và nơi đặt báo cáo, slide khi đóng gói. |
| `data/raw/`, `data/external/` | Dữ liệu thô và dữ liệu bổ sung đặt cục bộ. |
| `data/interim/`, `data/processed/` | Ba bảng thô dạng pickle và bảng người đã ghép. |
| `ket_qua/` | Bảng đối soát, bảng phân tích, hình, JSON tổng hợp và nhật ký. |
| `requirements.txt`, `pyproject.toml` | Phiên bản thư viện đã ghim và cấu hình Ruff. |
| `PHAN_CONG.md` | Phân công mô-đun và lớp của từng thành viên. |

### Phân công

| MSSV | Thành viên | Mô-đun phụ trách |
| --- | --- | --- |
| 24280014 | Mai Phú Huy | `nap.py`, `lop_co_so.py`, `cau_hinh.py` |
| 24280108 | Đặng Minh Tiến | `lam_sach.py` |
| 24280035 | Phạm Đăng Khiêm | `phan_tich.py` |
| 24280075 | Bùi Nguyễn Minh Khang | `bieu_do.py`, `chay.py`, `__init__.py` |

## Danh sach lop

| Tên lớp | Tệp nguồn | Trách nhiệm |
| --- | --- | --- |
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra cấu hình YAML. |
| `NguonDuLieu` | `lop_co_so.py` | Định nghĩa giao diện đọc dữ liệu và cung cấp cách đọc CSV dùng chung. |
| `NguonVaCham` | `nap.py` | Nạp CSV vụ va chạm theo cấu hình. |
| `NguonPhuongTien` | `nap.py` | Nạp CSV phương tiện theo cấu hình. |
| `NguonNguoi` | `nap.py` | Nạp CSV người liên quan theo cấu hình. |
| `BoTaiDuLieu` | `nap.py` | Tải dữ liệu từ Drive hoặc Socrata và quản lý bộ đệm tải. |
| `BoLamSach` | `lam_sach.py` | Định nghĩa quy trình làm sạch chung cho ba bảng. |
| `BoLamSachVaCham` | `lam_sach.py` | Kiểm và chuẩn hóa ngày giờ, tốc độ và tọa độ. |
| `BoLamSachPhuongTien` | `lam_sach.py` | Kiểm năm xe, xử lý nhóm trùng và tạo bảng đối soát. |
| `BoLamSachNguoi` | `lam_sach.py` | Kiểm tuổi, chuẩn hóa thành phố và xác định trạng thái KSI. |
| `BoThongKeLamSach` | `lam_sach.py` | Tính bốn thống kê làm sạch từ các bảng trước và sau xử lý. |
| `BoGhepNguon` | `lam_sach.py` | Ghép theo mức người và ghi nhận các khóa không khớp. |
| `BoPhanNhom` | `phan_tich.py` | Tạo nhóm người, nhóm ánh sáng và nhóm đời xe theo cấu hình. |
| `BoPhanTich` | `phan_tich.py` | Tổng hợp số người, số KSI, tỷ lệ KSI và trả lời câu hỏi phân tích. |
| `BieuDo` | `bieu_do.py` | Định nghĩa giao diện vẽ biểu đồ từ bảng tổng hợp. |
| `BieuDoKsiTheoAnhSang` | `bieu_do.py` | Vẽ tỷ lệ KSI ngày và đêm cho ba nhóm người. |
| `BieuDoKsiTheoDoiXe` | `bieu_do.py` | Vẽ tỷ lệ KSI theo đời xe và đường tham chiếu chung của xe con. |
| `BieuDoKsiTheoGio` | `bieu_do.py` | Vẽ tỷ lệ KSI và mẫu số theo giờ ở hai ô riêng. |
| `BoVeBieuDo` | `bieu_do.py` | Gọi bộ phân tích, tạo và lưu các hình PNG theo cấu hình. |
| `LoiDoAn` | `lop_co_so.py` | Là lớp cơ sở của các ngoại lệ nghiệp vụ. |
| `ThieuCotError` | `lop_co_so.py` | Báo thiếu cột cần thiết. |
| `BangRongError` | `lop_co_so.py` | Báo bảng đầu vào rỗng. |
| `CotToanGiaTriThieuError` | `lop_co_so.py` | Báo cột bắt buộc chỉ chứa giá trị thiếu. |
| `KhoaTrungError` | `lop_co_so.py` | Báo khóa không hợp lệ khi xử lý nhóm trùng hoặc ghép bảng. |
| `LoiNguonDuLieu` | `lop_co_so.py` | Báo lỗi đọc hoặc tải dữ liệu nguồn. |
| `LoiCauHinh` | `lop_co_so.py` | Báo tệp hoặc giá trị cấu hình không hợp lệ. |
| `_TrinhDocDoiSo` | `chay.py` (gốc kho) | Báo lỗi tham số dòng lệnh trên một dòng. |

## Quyet dinh lam sach du lieu

| Khuyết tật gặp phải | Cách xử lý | Lý do chọn cách đó |
| --- | --- | --- |
| Ô trống và nhãn chỉ sự thiếu như `UNKNOWN` | Chuyển nhãn thiếu thành `NA` theo từng cột. Giữ người thiếu mức thương tật trong bảng đã ghép và loại khỏi mẫu số KSI. | Số người chưa rõ mức thương tật được theo dõi riêng. |
| Dòng xe trùng `(crash_record_id, unit_no)` | Ưu tiên mã xe được bảng người tham chiếu và dòng có thông tin. Giữ nhóm còn mâu thuẫn để đối soát trong `b0_xe_trung_khoa.csv`. | Bảo toàn liên kết người–xe và truy vết được quyết định giữ từng dòng. |
| Kiểu dữ liệu và miền giá trị sai | Giữ mã định danh ở dạng chuỗi. Ép ngày giờ, tuổi và năm xe về kiểu phù hợp, rồi đặt giá trị ngoài miền cấu hình thành thiếu. | Giữ khóa ghép ổn định và chỉ dùng giá trị hợp lệ để phân nhóm. |
| Biến thể tên thành phố và nhãn danh mục thiếu nhất quán | Chuẩn hóa khoảng trắng, chữ hoa và dùng bảng ánh xạ thành phố đã duyệt trong YAML. | Gom các cách viết của cùng một danh mục theo quy tắc có thể kiểm tra lại. |
| Người thiếu hoặc không khớp khóa vụ, khóa xe | Ghép trái có kiểm tra quan hệ nhiều–một, lưu lý do trong `b0_dong_khong_khop.csv`. | Giữ một dòng cho mỗi người và theo dõi phần dữ liệu chưa liên kết được. |

Trên bộ dữ liệu của nhóm, chương trình ghi nhận 369.331 ô thiếu, loại 166 dòng xe trùng khóa, xử lý 1.174 giá trị sai kiểu hoặc ngoài miền và chuẩn hóa 2.063 giá trị danh mục. Các số này nằm trong mục `thong_ke_lam_sach` của JSON.

## Ket qua chinh

Số liệu lấy từ `ket_qua/tom_tat.json` và hai bảng KSI do chương trình sinh ra trên bộ CSV của nhóm. Bảng dưới làm tròn đến hai chữ số thập phân. Chênh lệch được tính từ tỷ lệ gốc.

| Nhóm người | Ban ngày | Ban đêm | Đêm trừ ngày (điểm phần trăm) |
| --- | ---: | ---: | ---: |
| Đi bộ | 13,56% (277/2.043) | 16,94% (167/986) | +3,38 |
| Đi xe đạp | 6,76% (112/1.657) | 10,63% (51/480) | +3,87 |
| Trên ô tô | 0,45% (700/155.689) | 0,98% (609/62.201) | +0,53 |

Ở người trên xe con, tỷ lệ KSI là **0,558%** với xe dưới 5 năm tuổi (256/45.909) và **0,812%** với xe từ 15 năm tuổi trở lên (319/39.280). Tỷ lệ của nhóm xe cũ gấp **1,46 lần** nhóm xe mới.

Bảng ghép giữ đủ **246.702 người**. Có **39 người** thiếu mức thương tật, **12.555 người** có ánh sáng chưa rõ và **16.600 người trên xe con** thiếu năm sản xuất xe. So sánh chính chỉ dùng nhóm ngày và đêm có ít nhất 300 người biết mức thương tật. Kết quả mô tả các vụ được ghi nhận và có thể chịu ảnh hưởng của các yếu tố như tốc độ, loại đường và cách ghi nhận vụ va chạm.

### Tệp đầu ra

| Đường dẫn | Nội dung |
| --- | --- |
| `ket_qua/bang/` | Hai bảng đối soát xe trùng khóa và dòng ghép không khớp, hai bảng KSI theo nhóm người và ánh sáng hoặc theo đời xe. |
| `ket_qua/hinh/` | Ba hình PNG về KSI theo nhóm người và ánh sáng, theo đời xe và theo giờ. |
| `ket_qua/tom_tat.json` | Số liệu trả lời câu hỏi, thống kê làm sạch, thông tin lần chạy và danh sách tệp kết quả. |
| `ket_qua/nhat_ky.log` | Nhật ký lần chạy gần nhất, gồm thời điểm và thời lượng từng giai đoạn, số dòng, tình trạng tải dữ liệu, cảnh báo và lỗi. |

## Moi truong

Đã chạy trên **Windows 11 (26H2)** với **Python 3.14.4**. Các thư viện chính gồm pandas, Matplotlib, PyYAML, Requests và pytest. Phiên bản chính xác của từng gói được ghi trong [requirements.txt](requirements.txt).
