# Từ điển dữ liệu

Tài liệu mô tả ý nghĩa, kiểu dữ liệu, đơn vị đo và miền giá trị của từng cột trong các bảng dữ liệu thuộc dự án phân tích tai nạn giao thông Chicago năm 2024.

*(Ghi chú: Dấu `—` tại cột **Đơn vị** biểu thị các cột mã định danh, nhãn phân loại, cờ đúng/sai hoặc mốc ngày giờ không có đơn vị đo lường).*

---

## 1. Danh mục các bảng dữ liệu

Ba bảng đầu vào lấy các vụ tai nạn trong năm **2024** (`01/01/2024` – `31/12/2024`) từ City of Chicago Data Portal, do Sở Cảnh sát Chicago cung cấp ([Điều khoản sử dụng dữ liệu](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html), đã loại thông tin định danh cá nhân). Quy mô dưới đây là số của bộ dữ liệu 2024 mà nhóm đã tải và xử lý (số dòng đầu vào trùng với [notebook khảo sát](../notebooks/1.0-khao-sat-ban-dau.ipynb)), không phải số dòng cố định của nguồn đang cập nhật. Đường dẫn tệp là quy ước bàn giao của dự án.

| Tên bảng / Tệp lưu | Giai đoạn | Một dòng biểu diễn | Khóa chính | Quy mô năm 2024 |
| --- | --- | --- | --- | --- |
| `va_cham_tho` (`data/interim/va_cham_tho.pkl`) | Đầu vào ([`85ca-t3if`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data)) | Một vụ va chạm giao thông | `crash_record_id` | 112.056 dòng, 9 cột |
| `phuong_tien_tho` (`data/interim/phuong_tien_tho.pkl`) | Đầu vào ([`68nd-jvt3`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3/about_data)) | Một đơn vị tham gia vụ (xe, người đi bộ, xe đạp…) | `crash_unit_id` | 228.316 dòng, 8 cột |
| `nguoi_tho` (`data/interim/nguoi_tho.pkl`) | Đầu vào ([`u6pd-qa9d`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d/about_data)) | Một người liên quan trong vụ va chạm | `person_id` | 246.702 dòng, 9 cột |
| `nguoi_ghep` (`data/processed/nguoi_ghep.pkl`) | Sau làm sạch & ghép | Một người liên quan kèm thông tin vụ và xe | `ma_nguoi` | 246.702 dòng (bằng bảng người đầu vào), 17 cột |
| `b1_ksi_theo_nhom_anh_sang.csv` (`ket_qua/bang/`) | Tổng hợp phân tích | Một nhóm người × nhóm ánh sáng | (`nhom_nguoi`, `nhom_anh_sang`) | Tối đa 16 dòng, 6 cột |
| `b2_ksi_theo_doi_xe.csv` (`ket_qua/bang/`) | Tổng hợp phân tích | Một nhóm đời xe, kể cả nhóm để trống | `nhom_doi_xe` | Tối đa 5 dòng, 5 cột |
| `b0_xe_trung_khoa.csv` (`ket_qua/bang/`) | Đối chiếu chất lượng | Một dòng xe thuộc nhóm trùng khóa | — | 469 dòng, 10 cột |
| `b0_dong_khong_khop.csv` (`ket_qua/bang/`) | Đối chiếu chất lượng | Một người thiếu liên kết, theo từng lý do | — | 5.986 dòng, 18 cột |

---

## 2. Các bảng đầu vào (26 cột)

Khi đọc từ tệp CSV gốc, cả **26 cột đều đọc dạng chuỗi (`dtype=str`)** để giữ nguyên chữ số `0` ở đầu các mã số; chỉ ô rỗng `""` được coi là thiếu (`NA`), còn các chữ `"NA"` hoặc `"N/A"` giữ nguyên mặt chữ. Ký hiệu `string` trong các bảng đầu vào chỉ kiểu chuỗi khi nạp; không phải ép dtype pandas của bảng sau ghép. Cột *Miền giá trị* ghi miền hợp lệ theo [cau_hinh.yaml](../cau_hinh.yaml) và các nhãn có trong dữ liệu năm 2024. Khi làm sạch, giá trị số/ngày giờ sai kiểu hoặc ngoài miền được chuyển thành thiếu; nhãn thương tật ngoài danh sách `lam_sach.muc_thuong_hop_le` làm chương trình dừng với `LoiDoAn`. Khâu làm sạch không kiểm định và không sửa mã định danh hay ZIP.

### 2.1. Bảng vụ va chạm — `va_cham_tho` (9 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `crash_record_id` | `string` | — | Chuỗi mã 128 ký tự, duy nhất | Mã vụ va chạm (khóa chính). |
| `crash_date` | `string` | — | Chuỗi ngày giờ ISO 8601 trong năm `2024` | Ngày giờ xảy ra vụ theo báo cáo, giữ giờ địa phương của nguồn. Năm được lọc từ nguồn tải; khâu làm sạch không đổi múi giờ và không kiểm lại năm. |
| `crash_hour` | `string` | giờ | Số nguyên `0` – `23` | Giờ xảy ra vụ trong ngày. |
| `lighting_condition` | `string` | — | 5 nhãn ánh sáng (mục 4.3) và `UNKNOWN` (mục 4.5) | Điều kiện ánh sáng tại hiện trường. |
| `weather_condition` | `string` | — | `CLEAR`, `RAIN`, `SNOW`, `CLOUDY/OVERCAST`, `FREEZING RAIN/DRIZZLE`, `FOG/SMOKE/HAZE`, `SLEET/HAIL`, `BLOWING SNOW`, `SEVERE CROSS WIND GATE`, `BLOWING SAND, SOIL, DIRT`, `OTHER` và `UNKNOWN` (mục 4.5) | Điều kiện thời tiết lúc xảy ra vụ. |
| `report_type` | `string` | — | `ON SCENE`, `NOT ON SCENE (DESK REPORT)` hoặc thiếu | Hình thức tiếp nhận báo cáo (tại hiện trường hoặc khai tại bàn). |
| `posted_speed_limit` | `string` | dặm/giờ (mph) | Số không âm là bội của 5, không có cận trên (dữ liệu 2024: `0` – `70`); `0` là giá trị gác. Giá trị không phải bội của 5 bị đổi thành `NA` | Giới hạn tốc độ trên biển báo tại vị trí vụ (không phải tốc độ xe chạy). |
| `latitude` | `string` | độ thập phân | Số thực `41,6` – `42,1`, gồm hai cận (khung bao kiểm tra Chicago) | Vĩ độ vị trí vụ va chạm. |
| `longitude` | `string` | độ thập phân | Số thực `−88,0` – `−87,5`, gồm hai cận (khung bao kiểm tra Chicago) | Kinh độ vị trí vụ va chạm. |

### 2.2. Bảng phương tiện / đơn vị — `phuong_tien_tho` (8 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `crash_unit_id` | `string` | — | Chuỗi mã định danh duy nhất | Mã bản ghi đơn vị tham gia (khóa chính bảng thô; số lớn hơn không có nghĩa cập nhật sau). |
| `crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm mà đơn vị này tham gia (khóa ngoại tham chiếu `va_cham_tho.crash_record_id`). |
| `unit_no` | `string` | — | Số nguyên dạng chuỗi (dữ liệu 2024: `"0"` – `"18"`) | Cùng với `crash_record_id` tạo khóa nhóm để kiểm tra các dòng có thể trùng. |
| `vehicle_id` | `string` | — | Chuỗi mã xe. Các mã khác `NA` phải duy nhất sau làm sạch và khi ghép. Mã có thể thiếu ở đơn vị không phải xe. | Mã phương tiện dùng nối với bảng người. |
| `unit_type` | `string` | — | `DRIVER`, `PARKED`, `PEDESTRIAN`, `BICYCLE`, `DRIVERLESS`, `NON-MOTOR VEHICLE`, `DISABLED VEHICLE`, `NON-CONTACT VEHICLE`, `EQUESTRIAN` hoặc thiếu | Phân loại đơn vị tham gia vụ va chạm. |
| `vehicle_type` | `string` | — | `PASSENGER`, `SPORT UTILITY VEHICLE (SUV)`, `VAN/MINI-VAN`, `PICKUP`, `TRUCK - SINGLE UNIT`, `SINGLE UNIT TRUCK WITH TRAILER`, `TRACTOR W/ SEMI-TRAILER`, `TRACTOR W/O SEMI-TRAILER`, `BUS OVER 15 PASS.`, `BUS UP TO 15 PASS.`, `MOTORCYCLE (OVER 150CC)`, `MOTOR DRIVEN CYCLE`, `MOPED OR MOTORIZED BICYCLE`, `AUTOCYCLE`, `3-WHEELED MOTORCYCLE (2 REAR WHEELS)`, `ALL-TERRAIN VEHICLE (ATV)`, `RECREATIONAL OFF-HIGHWAY VEHICLE (ROV)`, `FARM EQUIPMENT`, `OTHER VEHICLE WITH TRAILER`, `OTHER`, `UNKNOWN/NA` (mục 4.5) hoặc thiếu | Loại phương tiện cơ giới. |
| `vehicle_year` | `string` | năm | Hợp lệ: số nguyên `1950` – `2025`; giá trị ngoài miền (nguồn có `1900`, `9999`) đổi thành `NA` khi làm sạch | Năm đời xe (model year) do nguồn ghi nhận. |
| `make` | `string` | — | Tên hãng xe viết hoa, ví dụ `TOYOTA`, `FORD` (459 giá trị khác nhau trong dữ liệu 2024); nhãn báo thiếu xem mục 4.5 | Hãng sản xuất phương tiện. |

### 2.3. Bảng người liên quan — `nguoi_tho` (9 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `person_id` | `string` | — | Chuỗi mã định danh duy nhất | Mã bản ghi người (khóa chính); hai dòng giống nhau nhưng khác `person_id` vẫn là hai người riêng. |
| `crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm mà người này có liên quan (khóa ngoại tham chiếu `va_cham_tho.crash_record_id`). |
| `vehicle_id` | `string` | — | Chuỗi mã xe hoặc thiếu (có thể thiếu với người đi bộ, xe đạp) | Mã phương tiện gắn với người (khóa ngoại theo liên kết của dự án: `phuong_tien_tho.vehicle_id`). |
| `person_type` | `string` | — | 6 nhãn: `DRIVER`, `PASSENGER`, `PEDESTRIAN`, `BICYCLE`, `NON-MOTOR VEHICLE`, `NON-CONTACT VEHICLE` (mục 4.2) | Vai trò của người tham gia giao thông. |
| `injury_classification` | `string` | — | 5 nhãn mức thương tật (mục 4.1) hoặc thiếu | Mức độ thương tật do cảnh sát ghi nhận (không phải chẩn đoán y khoa). |
| `age` | `string` | năm tuổi | Số nguyên `0` – `110` (người lái: `1` – `110`, vì tuổi `0` của người lái được coi là thiếu) hoặc thiếu | Tuổi của người liên quan tại thời điểm xảy ra vụ. |
| `sex` | `string` | — | `M` (nam), `F` (nữ); nhãn thiếu trong nguồn: `X` | Giới tính ghi nhận trong biên bản. |
| `city` | `string` | — | Tên thành phố viết hoa; nhãn thiếu trong nguồn: `UNKNOWN`, `UNK` | Thành phố cư trú của người liên quan (không phải địa điểm xảy ra vụ). |
| `zipcode` | `string` | — | Chuỗi mã bưu chính, phần lớn 5 chữ số như `60601`, hoặc thiếu; giữ nguyên như nguồn | Mã bưu chính nơi cư trú. Chỉ dùng khi khảo sát đối chiếu tên thành phố; khâu làm sạch không sửa và không đưa sang `nguoi_ghep`. |

---

## 3. Bảng sau ghép và các bảng kết quả

### 3.1. Bảng phân tích chính — `nguoi_ghep` (17 cột)

Bảng người được ghép trái (`left join`) với bảng vụ theo `crash_record_id` và bảng phương tiện sau làm sạch theo `vehicle_id`, giữ nguyên toàn bộ số dòng người. Cách xử lý các nhóm xe trùng khóa được mô tả ở mục 3.3. Bảy cột đầu vào không đưa sang bảng này (`posted_speed_limit`, `latitude`, `longitude`, `crash_unit_id`, `unit_no`, `make`, `zipcode`) chỉ dùng ở khâu kiểm tra chất lượng dữ liệu và khảo sát.

Tên và kiểu bên dưới là đầu ra của `BoGhepNguon.ghep` với cấu hình của dự án (`lam_sach.kieu_cot_dau_ra` và `lam_sach.doi_ten_cot`). Trong cột gốc, `nguoi`, `va_cham`, `phuong_tien` chỉ các bảng tương ứng sau làm sạch. Khóa khác `NA` phải duy nhất ở phía bảng vụ/xe; khóa `NA` bên phải không được ghép với khóa `NA` của người. Mã phía người vẫn được giữ khi không tìm thấy vụ hoặc xe; các thuộc tính bổ sung từ phía không khớp là thiếu.

| STT | Tên cột | Cột gốc | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `ma_nguoi` | `nguoi.person_id` | `string` | — | Chuỗi mã người; trùng mã thì bước ghép phát `KhoaTrungError` | Mã định danh bản ghi người (khóa chính). |
| 2 | `ma_vu` | `nguoi.crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm của người liên quan (khóa ngoại nối với bảng vụ). |
| 3 | `ma_xe` | `nguoi.vehicle_id` | `string` | — | Chuỗi mã xe hoặc `NA` | Mã phương tiện của người (khóa ngoại nối với bảng phương tiện; `NA` nếu đi bộ, xe đạp…). |
| 4 | `loai_nguoi` | `nguoi.person_type` | `category` | — | Các nhãn vai trò (mục 4.2) hoặc `NA` | Vai trò người tham gia giao thông đã chuẩn hóa. |
| 5 | `muc_thuong` | `nguoi.injury_classification` | `category` | — | 5 nhãn thương tật (mục 4.1) hoặc `NA` | Mức độ thương tật đã chuẩn hóa. |
| 6 | `la_ksi` | *(tính từ `muc_thuong`)* | `boolean` | — | `True`, `False` hoặc `NA` | `True` nếu tử vong hoặc thương nặng; `NA` khi thiếu `muc_thuong`. |
| 7 | `tuoi` | `nguoi.age` | `Int64` | năm tuổi | Số nguyên `0` – `110` (người lái: `1` – `110`) hoặc `NA` | Tuổi của người liên quan sau làm sạch. |
| 8 | `gioi_tinh` | `nguoi.sex` | `category` | — | `M`, `F` hoặc `NA` | Giới tính sau khi đổi `X` thành `NA`. |
| 9 | `thanh_pho` | `nguoi.city` | `string` | — | Tên thành phố in hoa (81 biến thể → `CHICAGO`) hoặc `NA` | Thành phố cư trú đã chuẩn hóa. |
| 10 | `thoi_diem` | `va_cham.crash_date` | `datetime64[ns]` | — | Ngày giờ trong năm `2024` hoặc `NaT` | Thời điểm xảy ra vụ va chạm. |
| 11 | `gio` | `va_cham.crash_hour` | `Int8` | giờ | Số nguyên `0` – `23` hoặc `NA` | Giờ xảy ra vụ trong ngày (lấy từ `crash_hour`, không tính lại từ `thoi_diem`). |
| 12 | `anh_sang` | `va_cham.lighting_condition` | `category` | — | 5 nhãn ánh sáng (mục 4.3) hoặc `NA` | Điều kiện ánh sáng sau khi đổi nhãn báo thiếu thành `NA`. |
| 13 | `thoi_tiet` | `va_cham.weather_condition` | `category` | — | Các nhãn của `weather_condition` (mục 2.1) trừ `UNKNOWN`, hoặc `NA` | Điều kiện thời tiết sau khi đổi nhãn báo thiếu thành `NA`. |
| 14 | `loai_bao_cao` | `va_cham.report_type` | `category` | — | `ON SCENE`, `NOT ON SCENE (DESK REPORT)` hoặc `NA` | Hình thức tiếp nhận báo cáo vụ va chạm. |
| 15 | `loai_don_vi` | `phuong_tien.unit_type` | `category` | — | Các nhãn của `unit_type` (mục 2.2) hoặc `NA` | Loại đơn vị phương tiện khớp theo `ma_xe`. Dữ liệu 2024 chỉ có `DRIVER`, `PARKED`, `DRIVERLESS`, `DISABLED VEHICLE`, `NON-CONTACT VEHICLE`, vì người đi bộ và đi xe đạp không có mã xe. |
| 16 | `loai_xe` | `phuong_tien.vehicle_type` | `category` | — | Các nhãn của `vehicle_type` (mục 2.2) trừ `UNKNOWN/NA`, hoặc `NA` | Loại phương tiện sau khi đổi nhãn báo thiếu thành `NA`. |
| 17 | `nam_xe` | `phuong_tien.vehicle_year` | `Int64` | năm | Số nguyên `1950` – `2025` hoặc `NA` | Năm đời xe đã làm sạch. |

Khâu làm sạch chỉ kiểm tra danh sách nhãn đối với mức thương tật. Các cột phân loại khác được cắt khoảng trắng, viết hoa, đổi giá trị gác thành `NA` rồi giữ nguyên nhãn của nguồn. Khi phân nhóm, vai trò ngoài 4 nhãn chính hoặc bị thiếu được gom `khac` (mục 4.2), ánh sáng ngoài 5 nhãn hoặc bị thiếu được gom `khong_ro` (mục 4.3).

### 3.2. Các cột phân nhóm và bảng tổng hợp KSI (`b1_*.csv`, `b2_*.csv`)

Bảng `b1` là kết quả `tong_hop` theo (`nhom_nguoi`, `nhom_anh_sang`); bảng `b2` là kết quả `tong_hop` theo `nhom_doi_xe`. Cả hai có thêm bốn cột `so_nguoi`, `so_ksi`, `ty_le_ksi_pct`, `du_nguong`.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nhom_nguoi` | `string` | — | `di_bo`, `xe_dap`, `tren_o_to`, `khac` | Nhóm người tham gia gom từ `loai_nguoi` (mục 4.2). |
| `nhom_anh_sang` | `string` | — | `ngay`, `dem`, `chang_vang`, `khong_ro` | Nhóm ánh sáng gom từ `anh_sang` (mục 4.3; thiếu ánh sáng → `khong_ro`). |
| `nhom_doi_xe` | `string` | — | `0-4`, `5-9`, `10-14`, `15+` hoặc thiếu | Nhóm tuổi xe (`2024 - nam_xe`, tính bằng năm), chỉ gán cho người `tren_o_to` đi trên 4 loại xe con (mục 4.4). |
| `so_nguoi` | `int64` | người | Số nguyên `≥ 0` | Số người có dữ liệu mức thương tật (`la_ksi` khác `NA`) trong nhóm — mẫu số tỷ lệ KSI. |
| `so_ksi` | `int64` | người | Số nguyên từ `0` đến `so_nguoi` | Số người tử vong hoặc thương nặng (`la_ksi = True`) trong nhóm — tử số tỷ lệ KSI. |
| `ty_le_ksi_pct` | `float64` | % | Số thực `0,0` – `100,0` khi mẫu số dương; mẫu số 0 không có tỷ lệ xác định | Phần trăm người bị thương nặng hoặc tử vong: `100 × so_ksi / so_nguoi`. |
| `du_nguong` | `bool` | — | `True`, `False` | `True` khi `so_nguoi >= 300` (`phan_tich.so_nguoi_toi_thieu` trong cấu hình), tức nhóm đủ cỡ mẫu. |

*Ghi chú:* Các nhóm có `du_nguong = False` (`so_nguoi < 300`) là nhóm cỡ mẫu nhỏ, không dùng cho kết luận chính. Trong kết quả của `tra_loi_cau_hoi`, các chỉ số dạng `..._pct` là phần trăm, chênh lệch KSI đêm – ngày tính theo **điểm phần trăm**, tỷ số KSI giữa xe `15+` năm và xe `0-4` năm tính theo **lần**; chỉ số không đủ dữ liệu nhận chuỗi `khong_du_du_lieu`, tỷ số có mẫu bằng 0 nhận `khong_xac_dinh`.

### 3.3. Hai bảng đối chiếu chất lượng dữ liệu (`b0_*.csv`)

- **`b0_xe_trung_khoa.csv`** ghi mọi dòng thuộc nhóm trùng khóa `(crash_record_id, unit_no)`. Tệp gồm 8 cột của bảng phương tiện sau khi chuẩn hóa danh mục, đổi nhãn báo thiếu sang `NA` và làm sạch năm xe, cùng hai cột `duoc_giu` và `ly_do_xu_ly`.
- **`b0_dong_khong_khop.csv`:** giữ 17 cột của `nguoi_ghep` và thêm cột `ly_do` (một người xuất hiện nhiều dòng nếu thuộc nhiều lý do).

| Tên cột thêm | Thuộc tệp | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- | --- |
| `duoc_giu` | `b0_xe_trung_khoa.csv` | `boolean` (tệp CSV ghi `True`/`False`) | — | `True`, `False` | `True` cho dòng được giữ, `False` cho dòng bị loại. Mọi dòng trong nhóm cần đối chiếu đều có giá trị `True`. |
| `ly_do_xu_ly` | `b0_xe_trung_khoa.csv` | `string` | — | `giu_dong_dai_dien`, `loai_dong_trung`, `giu_nhom_can_doi_chieu` | `giu_dong_dai_dien` đánh dấu dòng đại diện được giữ. `loai_dong_trung` đánh dấu dòng bị loại khi đã chọn được đại diện. `giu_nhom_can_doi_chieu` đánh dấu từng dòng được giữ trong nhóm chưa thể chọn đại diện an toàn. |
| `ly_do` | `b0_dong_khong_khop.csv` | `string` | — | `khong_khop_va_cham`, `khong_co_ma_xe`, `khong_tim_thay_xe` | Nguyên nhân thiếu liên kết: không khớp vụ; không có mã xe (hợp lệ với đi bộ/xe đạp); hoặc có mã xe nhưng không tìm thấy xe. |

Khi không thể chọn một dòng đại diện an toàn, bước làm sạch giữ toàn bộ nhóm để đối chiếu, kể cả khi nhiều dòng có mã xe được người tham chiếu.

Trước khi xử lý nhóm xe, bước kiểm tra bảng phát `ThieuCotError` nếu thiếu cột đầu vào và `CotToanGiaTriThieuError` nếu một cột bắt buộc toàn `NA`. Khi xử lý nhóm xe trùng, các dòng phải có cùng một cặp khóa `(crash_record_id, unit_no)` đầy đủ. Nếu nhóm không đáp ứng điều kiện này hoặc một `vehicle_id` khác `NA` vẫn bị trùng sau làm sạch, bước làm sạch phát `KhoaTrungError`.

Thống kê `ban_ghi_trung` đếm số dòng thực sự bị loại, tính bằng `len(truoc) - len(sau)`. Mọi dòng trong nhóm giữ lại để đối chiếu vẫn được tính vào `len(sau)`.

---

## 4. Bảng giải thích mã danh mục

### 4.1. Mức thương tật (`injury_classification` / `muc_thuong`)

| Mã trong dữ liệu | Giá trị `la_ksi` | Ý nghĩa |
| --- | --- | --- |
| `FATAL` | `True` | Tử vong. |
| `INCAPACITATING INJURY` | `True` | Thương tật nặng làm mất khả năng vận động bình thường tại hiện trường. |
| `NONINCAPACITATING INJURY` | `False` | Thương tật nhìn thấy rõ nhưng chưa thuộc mức thương nặng nêu trên. |
| `REPORTED, NOT EVIDENT` | `False` | Người liên quan báo bị đau/thương nhưng không thấy biểu hiện rõ khi lập biên bản. |
| `NO INDICATION OF INJURY` | `False` | Không có dấu hiệu bị thương. |
| `NA` *(thiếu dữ liệu)* | `NA` | Thiếu thông tin mức thương tật (loại khỏi mẫu số `so_nguoi` và báo cáo riêng). |

### 4.2. Vai trò người tham gia (`person_type` / `loai_nguoi`)

| Mã trong dữ liệu | Nhóm `nhom_nguoi` | Ý nghĩa |
| --- | --- | --- |
| `PEDESTRIAN` | `di_bo` | Người đi bộ *(nhóm so sánh chính)*. |
| `BICYCLE` | `xe_dap` | Người đi xe đạp *(nhóm so sánh chính)*. |
| `DRIVER` | `tren_o_to` | Người cầm lái phương tiện cơ giới *(nhóm so sánh chính)*. |
| `PASSENGER` | `tren_o_to` | Hành khách đi cùng trên phương tiện *(nhóm so sánh chính)*. |
| `NON-MOTOR VEHICLE` | `khac` | Người đi phương tiện thô sơ khác ngoài xe đạp. |
| `NON-CONTACT VEHICLE` | `khac` | Người thuộc phương tiện liên quan gián tiếp, không va chạm trực tiếp. |
| Nhãn khác hoặc thiếu | `khac` | Các vai trò còn lại ngoài 4 nhãn đầu. |

### 4.3. Điều kiện ánh sáng (`lighting_condition` / `anh_sang`)

| Mã trong dữ liệu | Nhóm `nhom_anh_sang` | Ý nghĩa |
| --- | --- | --- |
| `DAYLIGHT` | `ngay` | Ánh sáng ban ngày *(dùng cho so sánh ngày – đêm chính)*. |
| `DARKNESS` | `dem` | Trời tối *(dùng cho so sánh ngày – đêm chính)*. |
| `DARKNESS, LIGHTED ROAD` | `dem` | Trời tối, đường có chiếu sáng *(dùng cho so sánh ngày – đêm chính)*. |
| `DAWN` | `chang_vang` | Bình minh (rạng sáng). |
| `DUSK` | `chang_vang` | Hoàng hôn (chập tối). |
| `NA` *(gồm `UNKNOWN` đã đổi)* | `khong_ro` | Không rõ ánh sáng *(loại khỏi so sánh ngày – đêm chính)*. |

### 4.4. Loại xe con và nhóm đời xe (`nhom_doi_xe`)

Chỉ gán cho người `tren_o_to` đi trên 4 loại xe con: `PASSENGER` (xe con), `SPORT UTILITY VEHICLE (SUV)`, `VAN/MINI-VAN`, `PICKUP` (bán tải). Tuổi xe `tuoi_xe = nam - nam_xe`, với `nam = 2024` và các mốc tuổi lấy từ `phan_tich.moc_doi_xe` trong cấu hình:

| Mã `nhom_doi_xe` | Khoảng `tuoi_xe` (năm) | Khoảng `nam_xe` tương ứng | Ý nghĩa |
| --- | --- | --- | --- |
| `0-4` | `0` – `4` | `2020` – `2024` | Xe dưới 5 năm tuổi *(nhóm xe đời mới)*. |
| `5-9` | `5` – `9` | `2015` – `2019` | Xe từ 5 đến 9 năm tuổi. |
| `10-14` | `10` – `14` | `2010` – `2014` | Xe từ 10 đến 14 năm tuổi. |
| `15+` | `≥ 15` | `1950` – `2009` | Xe từ 15 năm tuổi trở lên *(nhóm xe đời cũ)*. |

*(Xe đời `2025` là năm hợp lệ khi làm sạch nhưng có `tuoi_xe = -1`, không thuộc mốc nào nên `nhom_doi_xe` là `NA` (680 người trên xe con trong dữ liệu 2024). Trong `b2`, những người này nằm chung dòng để trống với người không thuộc diện xét và người thiếu năm đời xe; `so_nguoi_thieu_nam_xe` chỉ đếm `nam_xe` là `NA`, không gồm xe đời 2025.)*

### 4.5. Các nhãn mang nghĩa thiếu (đổi thành `NA` khi làm sạch) và lưu ý riêng

| Bảng | Tên cột | Giá trị trong nguồn được đổi thành `NA` |
| --- | --- | --- |
| `va_cham_tho` | `lighting_condition`, `weather_condition` | `UNKNOWN`, `OTHER (EXPLAIN IN NARRATIVE)` *(giữ nhãn `OTHER` của thời tiết)* |
| `va_cham_tho` | `posted_speed_limit` | `0` |
| `phuong_tien_tho` | `vehicle_type` | `UNKNOWN/NA`, `OTHER (EXPLAIN IN NARRATIVE)` *(giữ nhãn `OTHER` của loại xe)* |
| `phuong_tien_tho` | `make` | `UNKNOWN`, `OTHER (EXPLAIN IN NARRATIVE)` |
| `nguoi_tho` | `city` | `UNKNOWN`, `UNK` |
| `nguoi_tho` | `sex` | `X` |

- **Chuẩn hóa chữ và tên thành phố:** các cột phân loại được cắt khoảng trắng thừa hai đầu và đổi sang chữ in hoa; riêng `city` ánh xạ 81 tên biến thể (gồm 77 cách gõ sai/dư ký tự và 4 khu phố thuộc Chicago: `FOREST GLENN`, `JEFFERSON PARK`, `LAKE MEADOWS`, `NORWOOD PARK`) về `CHICAGO` (danh sách đầy đủ trong [cau_hinh.yaml](../cau_hinh.yaml)).
- **Tọa độ ngoài khung:** nếu một tọa độ đã chuyển được sang số nằm ngoài khung bao kiểm tra Chicago thì cả cặp `(latitude, longitude)` được đặt thành `NA`. Một chiều không chuyển được chỉ thành `NA` ở chiều đó nếu chiều còn lại hợp lệ.
- **Khóa nối người – phương tiện (`vehicle_id`):** dự án nối hai cột cùng tên `vehicle_id`, không nối với `crash_unit_id`. Trong dữ liệu 2024, cả 240.716 mã xe khác thiếu của bảng người đều có trong `Vehicles.vehicle_id`, còn chỉ 145.112 mã trùng với một `crash_unit_id` (xem thêm [notebook khảo sát](../notebooks/1.0-khao-sat-ban-dau.ipynb)). Kết quả ghép dữ liệu 2024, sau khi bỏ 166 dòng xe trùng: giữ đủ 246.702 người; 240.716 người có mã xe đều tìm thấy xe, 5.986 người không có mã xe, không người nào thiếu vụ va chạm.
