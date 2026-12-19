# Tai nạn giao thông Chicago 2024: tỷ lệ KSI theo nhóm người, ánh sáng và đời xe

Đồ án cuối kỳ môn Python cho Khoa học Dữ liệu (MTH10605) của nhóm 14, lớp 24KDL. Nhóm ghép dữ liệu về vụ va chạm, phương tiện và người liên quan để phân tích mức độ nghiêm trọng của các vụ tai nạn được ghi nhận tại Chicago trong năm 2024.

## Cau hoi phan tich

Năm 2024 ở Chicago, tỷ lệ KSI chênh bao nhiêu điểm phần trăm giữa ban đêm và ban ngày theo nhóm người? Riêng người trên xe con, xe từ 15 năm tuổi trở lên có tỷ lệ KSI gấp bao nhiêu lần xe dưới 5 năm tuổi?

KSI (*killed or seriously injured*) gồm hai mức thương tật `FATAL` và `INCAPACITATING INJURY`. Tỷ lệ KSI bằng số người thuộc hai mức này chia cho số người đã biết mức thương tật trong từng nhóm. Nhóm chỉ so sánh các ô có ít nhất 300 người biết mức thương tật.

- **Ngày và đêm** được xác định theo ánh sáng tại hiện trường. So sánh này gồm người đi bộ, người đi xe đạp và người trên ô tô (`DRIVER` và `PASSENGER`). Nhóm chạng vạng và nhóm chưa rõ ánh sáng được thống kê riêng.
- **Tuổi xe** bằng 2024 trừ năm sản xuất. So sánh này dùng mọi điều kiện ánh sáng và chỉ xét người lái hoặc hành khách trên bốn loại xe con theo quy ước của nhóm gồm `PASSENGER`, `SPORT UTILITY VEHICLE (SUV)`, `VAN/MINI-VAN` và `PICKUP`.

## Nguon du lieu

Ba bảng lấy từ Chicago Data Portal qua Socrata, lọc theo `crash_date` từ ngày 01/01/2024 đến trước ngày 01/01/2025. Nhóm lưu các cột trong mục `cot_tai` của [cấu hình](cau_hinh.yaml) thành **13 tệp CSV** (122.982.865 byte).

| Bảng | Số dòng | Số cột | Khóa và dữ liệu dùng | Nguồn |
| --- | ---: | ---: | --- | --- |
| Vụ va chạm | 112.056 | 9 | `crash_record_id`, thời điểm, giờ và điều kiện ánh sáng | [Traffic Crashes - Crashes](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data) |
| Phương tiện | 228.316 | 8 | `vehicle_id`, loại và năm sản xuất xe | [Traffic Crashes - Vehicles](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3/about_data) |
| Người | 246.702 | 9 | `person_id`, `crash_record_id`, `vehicle_id`, nhóm người và mức thương tật | [Traffic Crashes - People](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d/about_data) |

Chương trình ghép bảng người với bảng vụ theo `crash_record_id` và với bảng phương tiện theo `vehicle_id`. Xem ý nghĩa các cột sử dụng trong [từ điển dữ liệu](tai_lieu/tu_dien_du_lieu.md).

Thành phố Chicago cung cấp dữ liệu theo hiện trạng. Dữ liệu có thể được cập nhật theo thời gian và người dùng tự chịu trách nhiệm khi sử dụng. [City of Chicago Data Terms of Use](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html)

> This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org, the official website of the City of Chicago.

## Cach chay

### Cài đặt và chạy toàn bộ

Mở PowerShell tại thư mục gốc của dự án. Nếu chưa có môi trường, cài Python 3.14.6 rồi chạy hai lệnh sau.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Khi đã cài thư viện và có đủ 13 CSV trong `data/raw/chicago/`, chạy **ngoại tuyến** bằng lệnh sau.

```powershell
.\.venv\Scripts\python.exe chay.py --giai-doan tat-ca
```

Nếu chưa có dữ liệu, kết nối mạng và chạy cùng lệnh. Bước `nap` tự tải các bảng từ Google Drive, kiểm tra SHA-256 và lưu bộ dữ liệu để dùng lại. Với bảng chưa cấu hình mã tệp Drive, chương trình sẽ dùng API Socrata. Dữ liệu trên API có thể thay đổi theo thời gian.

<details>
<summary>Tải thủ công và kiểm tra 13 tệp CSV</summary>

Tạo ba thư mục bên dưới, mở từng liên kết và lưu tệp theo đúng đường dẫn tương đối tính từ `data/raw/chicago/`. Cần đủ 3 trang vụ va chạm, 5 trang phương tiện và 5 trang người. Chỉ đặt các CSV của bộ này trong từng thư mục.

```powershell
New-Item -ItemType Directory -Force -Path data/raw/chicago/va_cham, data/raw/chicago/phuong_tien, data/raw/chicago/nguoi
```

| Tệp trên Drive và đường dẫn lưu | Byte | SHA-256 |
| --- | ---: | --- |
| [va_cham/trang_001.csv](https://drive.google.com/file/d/1uZBopf9Bk01FQ2bUUW-qzL6LXRVQjl6h/view) | 12039176 | `70b17d48fdc9dc53823d2e22f75729058bd33c534e4c94d0de90da44f42c55c8` |
| [va_cham/trang_002.csv](https://drive.google.com/file/d/1_QRxsEAfyWtOzpLwlOgiZquVWvDSbCWV/view) | 12075888 | `534545faf46a219a335c101cd47687dcf37b90339785eaa9fc857d55880b1f8b` |
| [va_cham/trang_003.csv](https://drive.google.com/file/d/1bXrWsocsMpJKzQi5FJBl-MOHzxE-VAhn/view) | 2899517 | `acece535a604b9401a6a5a8cbb1af33a605f04823502e402235597d9303bb841` |
| [phuong_tien/trang_001.csv](https://drive.google.com/file/d/1HsZarldJ6mLXVzAjlCpr2bfygWAWSnmB/view) | 9742321 | `96dee70dbfc9b90bf6e36d227845b6f7926455176ee1fbb8634bbd79304dab68` |
| [phuong_tien/trang_002.csv](https://drive.google.com/file/d/17nUWukamrHtIE1UvsVloy1GwPeRqiQxc/view) | 9741529 | `a6c76698750928b50646f6dd441e568c171a6370642cc531dc069e126e1e4401` |
| [phuong_tien/trang_003.csv](https://drive.google.com/file/d/1aO-XRkWJjjqTsNzT8kxjkm6FFT9lpr9_/view) | 9730936 | `66aeb63f9e51acf4e6840af3e19a9fc6cfd6f7ea42bb62e875d9e7d8c8f984b1` |
| [phuong_tien/trang_004.csv](https://drive.google.com/file/d/1WtvmI6P6StAtToGtAEbKsrnKCEEVUIN-/view) | 9745926 | `6554f16cd5b64843920e643852ef16e19ba72d18603c4d0cc3f11a4891e4f199` |
| [phuong_tien/trang_005.csv](https://drive.google.com/file/d/1g71OHkt0GdgPoUZ_PFfqZrcK1H1AnkEH/view) | 5520947 | `673559db8d85b98c8e97165b8a23d45b80425530b98167c4b84df61b6599abbe` |
| [nguoi/trang_001.csv](https://drive.google.com/file/d/1bY-qbyy9He9GbfNFddINkvQukUX-F5Tk/view) | 10434738 | `0811b7ecaf93dfd41f98b7f084ec501e5be2be37abf5dbc18fe28c962d3eba18` |
| [nguoi/trang_002.csv](https://drive.google.com/file/d/16kTLt-tHH-RuLCRLchxM1ZbmXj8BirRK/view) | 10430873 | `b878c253a1a439cd67953a12e5643fd1da27517d11289fb07e3202d9c494db74` |
| [nguoi/trang_003.csv](https://drive.google.com/file/d/1SGx1WMSbFm_ZINszMo5q9mZyEP0NnygY/view) | 10431259 | `21ecd8d4aebc50d392d19d2ee682b966e89b616cdf928fd58173043c2e71b970` |
| [nguoi/trang_004.csv](https://drive.google.com/file/d/18SzMtFgRZvXtJnrIB8aBn2aR-hQHjc6n/view) | 10434569 | `3ed58991a91a5f750c391e7ee8a2e2a6fe4ebb03f136592b95f2afce6adde597` |
| [nguoi/trang_005.csv](https://drive.google.com/file/d/1TZbYTX1BbYNkZcJ0jbPNqVtRgcafTqFW/view) | 9755186 | `1863bee32dddd479bc8cef2f99d4a05f499be75a2c6a4214683b54d1432591b7` |

Nếu tự đặt CSV mà không có danh mục `_hoan_tat.json`, chương trình đọc ngay các trang có sẵn. Hãy đối chiếu đủ 13 đường dẫn, kích thước và mã băm trước khi chạy.

```powershell
Get-ChildItem data/raw/chicago/*/trang_*.csv -File |
    Sort-Object FullName |
    ForEach-Object {
        $hash = (Get-FileHash -LiteralPath $_.FullName -Algorithm SHA256).Hash.ToLowerInvariant()
        "{0}/{1} {2} {3}" -f $_.Directory.Name, $_.Name, $_.Length, $hash
    }
```

</details>

### Chạy từng giai đoạn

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

### Kiểm thử và khảo sát

Bộ kiểm thử dùng dữ liệu mẫu và chạy được ngoại tuyến.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

`ruff` dùng để kiểm tra và định dạng mã nguồn, còn `ipykernel` dùng để chạy notebook. Cả hai là công cụ phát triển, không bắt buộc khi chạy `python chay.py --giai-doan tat-ca`.

Hai lệnh Ruff sau là tùy chọn. Chúng kiểm tra mã và định dạng với giới hạn 100 ký tự mỗi dòng, giữ nguyên nội dung tệp.

```powershell
.\.venv\Scripts\ruff.exe check --line-length 100 notebooks src tests chay.py
.\.venv\Scripts\ruff.exe format --check --line-length 100 notebooks src tests chay.py
```

Khi đã có đủ CSV, mở [notebook khảo sát](notebooks/1.0-khao-sat-ban-dau.ipynb) trong trình soạn thảo hỗ trợ Jupyter, chọn Python của `.venv` làm kernel rồi chạy các ô theo thứ tự. Notebook lưu bảng khảo sát vào `data/interim/khao_sat_chicago/`.

## Cau truc thu muc

| Đường dẫn | Nội dung |
| --- | --- |
| `chay.py` | Điều phối nạp, làm sạch và ghép, phân tích, vẽ biểu đồ. |
| `cau_hinh.yaml` | Đường dẫn, nguồn dữ liệu, quy tắc làm sạch, ngưỡng phân tích và cấu hình biểu đồ. |
| `src/tai_nan_giao_thong/` | Các lớp và sáu hàm công khai của gói. |
| `tests/` | Kiểm thử bằng pytest và các CSV nhỏ trong `tests/du_lieu_mau/`. |
| `notebooks/` | Notebook khảo sát ban đầu trên dữ liệu thô. |
| `tai_lieu/` | Từ điển dữ liệu, báo cáo `BAO_CAO.pdf` và slide `SLIDE.pdf`. |
| `data/raw/chicago/` | Dữ liệu thô trong ba thư mục `va_cham/`, `phuong_tien/` và `nguoi/`. |
| `data/external/` | Thư mục dành cho dữ liệu bổ sung, để trống vì dự án dùng ba bảng trên. Có thể vắng trong bản sao Git. |
| `data/interim/`, `data/processed/` | Ba bảng thô dạng pickle và bảng người đã ghép. |
| `ket_qua/` | Bảng đối soát, bảng phân tích, hình, JSON tổng hợp và nhật ký. |
| `requirements.txt` | Phiên bản thư viện và công cụ đã ghim. |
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

**Tỷ lệ KSI ban đêm cao hơn ban ngày ở cả ba nhóm.** Người đi xe đạp có mức chênh lớn nhất (+3,87 điểm phần trăm). Người đi bộ có tỷ lệ KSI cao nhất ở cả hai thời điểm.

Đối chiếu với `ket_qua/tom_tat.json` và hai tệp `b1_ksi_theo_nhom_anh_sang.csv`, `b2_ksi_theo_doi_xe.csv` trong `ket_qua/bang/`. Số trong ngoặc là số ca KSI trên số người đã biết mức thương tật. Chênh lệch dùng tỷ lệ trước khi làm tròn.

| Nhóm người | Ban ngày | Ban đêm | Đêm trừ ngày (điểm phần trăm) |
| --- | ---: | ---: | ---: |
| Đi bộ | 13,56% (277/2.043) | 16,94% (167/986) | +3,38 |
| Đi xe đạp | 6,76% (112/1.657) | 10,63% (51/480) | +3,87 |
| Trên ô tô | 0,45% (700/155.689) | 0,98% (609/62.201) | +0,53 |

Ở người trên xe con, tỷ lệ KSI là **0,558%** với xe dưới 5 năm tuổi (256/45.909) và **0,812%** với xe từ 15 năm tuổi trở lên (319/39.280). Tỷ lệ của nhóm xe cũ gấp **1,46 lần** nhóm xe mới.

Bảng ghép giữ đủ **246.702 người**. Có **39 người** thiếu mức thương tật, **12.555 người** có ánh sáng chưa rõ và **16.600 người trên xe con** thiếu năm sản xuất xe. Kết quả mô tả các vụ được ghi nhận và có thể chịu ảnh hưởng của các yếu tố như tốc độ, loại đường và cách ghi nhận vụ va chạm.

### Tệp đầu ra

| Đường dẫn | Nội dung |
| --- | --- |
| `ket_qua/bang/` | Hai bảng đối soát xe trùng khóa và dòng ghép không khớp, hai bảng KSI theo nhóm người và ánh sáng hoặc theo đời xe. |
| `ket_qua/hinh/` | Ba hình PNG về KSI theo nhóm người và ánh sáng, theo đời xe và theo giờ. |
| `ket_qua/tom_tat.json` | Số liệu trả lời câu hỏi, thống kê làm sạch, thông tin lần chạy và danh sách tệp kết quả. |
| `ket_qua/nhat_ky.log` | Nhật ký lần chạy gần nhất, gồm thời điểm và thời lượng từng giai đoạn, số dòng, tình trạng tải dữ liệu, cảnh báo và lỗi. |

## Moi truong

Đã chạy trên **Windows 11 Home 26H2** với **Python 3.14.6**. Các thư viện chính gồm pandas, Matplotlib, PyYAML, Requests và pytest. Phiên bản chính xác của từng gói được ghi trong [requirements.txt](requirements.txt).
