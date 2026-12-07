# Từ điển dữ liệu

Tài liệu mô tả ý nghĩa, kiểu dữ liệu, đơn vị đo và miền giá trị của từng cột trong các bảng dữ liệu thuộc dự án phân tích tai nạn giao thông Chicago năm 2024.

*(Ghi chú: Dấu `—` tại cột **Đơn vị** biểu thị các cột mã định danh, nhãn phân loại, cờ đúng/sai hoặc mốc ngày giờ không có đơn vị đo lường).*

---

## 1. Danh mục các bảng dữ liệu

Ba bảng đầu vào lấy các vụ tai nạn trong năm **2024** (`01/01/2024` – `31/12/2024`) từ City of Chicago Data Portal, do Sở Cảnh sát Chicago cung cấp ([Điều khoản sử dụng dữ liệu](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html), đã loại thông tin định danh cá nhân). Quy mô đầu vào dưới đây là số ghi nhận trên ảnh chụp khảo sát của nhóm trong [notebook khảo sát](../notebooks/1.0-khao-sat-ban-dau.ipynb), không phải số dòng cố định của nguồn đang cập nhật. Đường dẫn tệp là quy ước bàn giao của dự án.

| Tên bảng / Tệp lưu | Giai đoạn | Một dòng biểu diễn | Khóa chính | Quy mô năm 2024 |
| --- | --- | --- | --- | --- |
| `va_cham_tho` (`data/interim/va_cham_tho.pkl`) | Đầu vào ([`85ca-t3if`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Crashes/85ca-t3if/about_data)) | Một vụ va chạm giao thông | `crash_record_id` | 112.056 dòng, 9 cột |
| `phuong_tien_tho` (`data/interim/phuong_tien_tho.pkl`) | Đầu vào ([`68nd-jvt3`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-Vehicles/68nd-jvt3/about_data)) | Một đơn vị tham gia vụ (xe, người đi bộ, xe đạp…) | `crash_unit_id` | 228.316 dòng, 8 cột |
| `nguoi_tho` (`data/interim/nguoi_tho.pkl`) | Đầu vào ([`u6pd-qa9d`](https://data.cityofchicago.org/Transportation/Traffic-Crashes-People/u6pd-qa9d/about_data)) | Một người liên quan trong vụ va chạm | `person_id` | 246.702 dòng, 9 cột |
| `nguoi_ghep` (`data/processed/nguoi_ghep.pkl`) | Sau làm sạch & ghép | Một người liên quan kèm thông tin vụ và xe | `ma_nguoi` | Giữ số dòng bảng người đầu vào, 17 cột |
| `b1_ksi_theo_nhom_anh_sang.csv`, `b2_ksi_theo_doi_xe.csv` (`ket_qua/bang/`) | Tổng hợp phân tích | Một nhóm phân tích tỷ lệ thương nặng/tử vong (KSI) | Các cột chia nhóm | Theo từng bảng nhóm |
| `b0_xe_trung_khoa.csv`, `b0_dong_khong_khop.csv` (`ket_qua/bang/`) | Đối chiếu chất lượng | Một dòng thuộc nhóm xe trùng khóa / một trường hợp thiếu liên kết | — | Theo kết quả kiểm tra |

---

## 2. Các bảng đầu vào (26 cột)

Khi đọc từ tệp CSV gốc, cả **26 cột đều đọc dạng chuỗi (`dtype=str`)** để giữ nguyên chữ số `0` ở đầu các mã số; chỉ ô rỗng `""` được coi là thiếu (`NA`), còn các chữ `"NA"` hoặc `"N/A"` giữ nguyên mặt chữ. Ký hiệu `string` trong các bảng đầu vào chỉ kiểu chuỗi khi nạp; không phải ép dtype pandas của bảng sau ghép. Cột *Miền giá trị* ghi miền theo quy ước hoặc nhãn đã quan sát. Các trường số/ngày giờ sai kiểu hoặc ngoài miền được kiểm tra sẽ chuyển thành thiếu; nhãn thương tật chưa được duyệt phát lỗi để đối chiếu. Mã định danh và ZIP không tự được kiểm định hoặc sửa mọi giá trị ngoại lai.

### 2.1. Bảng vụ va chạm — `va_cham_tho` (9 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `crash_record_id` | `string` | — | Chuỗi mã định danh duy nhất | Mã vụ va chạm (khóa chính). |
| `crash_date` | `string` | — | Chuỗi ngày giờ ISO 8601; phạm vi nghiên cứu năm `2024` | Ngày giờ xảy ra vụ theo báo cáo; phần làm sạch không tự gán/chuyển múi giờ hoặc kiểm lại năm. |
| `crash_hour` | `string` | giờ | Số nguyên `0` – `23` | Giờ xảy ra vụ trong ngày. |
| `lighting_condition` | `string` | — | 5 nhãn ánh sáng (mục 4.3); nhãn báo thiếu xem mục 4.5 | Điều kiện ánh sáng tại hiện trường. |
| `weather_condition` | `string` | — | `CLEAR`, `RAIN`, `SNOW`, `OTHER`…; nhãn báo thiếu xem mục 4.5 | Điều kiện thời tiết lúc xảy ra vụ. |
| `report_type` | `string` | — | `ON SCENE`, `NOT ON SCENE (DESK REPORT)`, `AMENDED`… (có thể thiếu) | Hình thức tiếp nhận báo cáo (tại hiện trường hoặc khai tại bàn). |
| `posted_speed_limit` | `string` | dặm/giờ (mph) | Bội không âm của 5; nhãn nguồn `0` là giá trị gác đổi thành `NA`; không đặt cận trên 70 trong quy tắc | Giới hạn tốc độ trên biển báo tại vị trí vụ (không phải tốc độ xe chạy). |
| `latitude` | `string` | độ thập phân | Số thực `41,6` – `42,1`, gồm hai cận (khung bao kiểm tra Chicago) | Vĩ độ vị trí vụ va chạm. |
| `longitude` | `string` | độ thập phân | Số thực `−88,0` – `−87,5`, gồm hai cận (khung bao kiểm tra Chicago) | Kinh độ vị trí vụ va chạm. |

### 2.2. Bảng phương tiện / đơn vị — `phuong_tien_tho` (8 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `crash_unit_id` | `string` | — | Chuỗi mã định danh duy nhất | Mã bản ghi đơn vị tham gia (khóa chính bảng thô; số lớn hơn không có nghĩa cập nhật sau). |
| `crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm mà đơn vị này tham gia (khóa ngoại tham chiếu `va_cham_tho.crash_record_id`). |
| `unit_no` | `string` | — | Chuỗi số thứ tự đơn vị trong vụ (`"1"`, `"2"`…) | Cùng với `crash_record_id` tạo khóa nhóm để kiểm tra các dòng có thể trùng. |
| `vehicle_id` | `string` | — | Chuỗi mã xe. Các mã khác `NA` phải duy nhất sau làm sạch và khi ghép. Mã có thể thiếu ở đơn vị không phải xe. | Mã phương tiện dùng nối với bảng người. |
| `unit_type` | `string` | — | `DRIVER`, `PARKED`, `PEDESTRIAN`, `BICYCLE`… | Phân loại đơn vị tham gia vụ va chạm. |
| `vehicle_type` | `string` | — | `PASSENGER`, `PICKUP`, `OTHER`… (mục 4.4); nhãn báo thiếu xem mục 4.5 | Loại phương tiện cơ giới. |
| `vehicle_year` | `string` | năm | Số nguyên `1950` – `2025` (nguồn có lẫn năm nhập sai như `9999`) | Năm đời xe (model year) do nguồn ghi nhận. |
| `make` | `string` | — | Tên hãng xe viết hoa (`TOYOTA`, `FORD`…); nhãn báo thiếu xem mục 4.5 | Hãng sản xuất phương tiện. |

### 2.3. Bảng người liên quan — `nguoi_tho` (9 cột)

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `person_id` | `string` | — | Chuỗi mã định danh duy nhất | Mã bản ghi người (khóa chính); hai dòng giống nhau nhưng khác `person_id` vẫn là hai người riêng. |
| `crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm mà người này có liên quan (khóa ngoại tham chiếu `va_cham_tho.crash_record_id`). |
| `vehicle_id` | `string` | — | Chuỗi mã xe hoặc thiếu (có thể thiếu với người đi bộ, xe đạp) | Mã phương tiện gắn với người (khóa ngoại theo liên kết của dự án: `phuong_tien_tho.vehicle_id`). |
| `person_type` | `string` | — | 6 nhãn đã quan sát trong ảnh chụp khảo sát (mục 4.2); nhãn khác được gom `khac` | Vai trò của người tham gia giao thông. |
| `injury_classification` | `string` | — | 5 nhãn mức thương tật (mục 4.1); có thể thiếu | Mức độ thương tật do cảnh sát ghi nhận (không phải chẩn đoán y khoa). |
| `age` | `string` | năm tuổi | Số nguyên `0` – `110` (người lái: `1` – `110`, tuổi `0` là mặc định thiếu) | Tuổi của người liên quan tại thời điểm xảy ra vụ. |
| `sex` | `string` | — | `M` (nam), `F` (nữ); nhãn thiếu trong nguồn: `X` | Giới tính ghi nhận trong biên bản. |
| `city` | `string` | — | Tên thành phố viết hoa; nhãn thiếu trong nguồn: `UNKNOWN`, `UNK` | Thành phố cư trú của người liên quan (không phải địa điểm xảy ra vụ). |
| `zipcode` | `string` | — | Chuỗi mã bưu chính; ZIP 5 chữ số như `60601` được dùng khảo sát, chưa tự kiểm định/sửa mã | Mã bưu chính nơi cư trú (chỉ dùng khảo sát đối chiếu tên thành phố). |

---

## 3. Bảng sau ghép và các bảng kết quả

### 3.1. Bảng phân tích chính — `nguoi_ghep` (17 cột)

Bảng người được ghép trái (`left join`) với bảng vụ theo `crash_record_id` và bảng phương tiện sau làm sạch theo `vehicle_id`, giữ nguyên toàn bộ số dòng người. Cách xử lý các nhóm xe trùng khóa được mô tả ở mục 3.3. Bảy cột đầu vào không đưa sang bảng này (`posted_speed_limit`, `latitude`, `longitude`, `crash_unit_id`, `unit_no`, `make`, `zipcode`) chỉ dùng ở khâu kiểm tra chất lượng dữ liệu và khảo sát.

Tên và kiểu bên dưới là lược đồ bàn giao đã kiểm thử với cấu hình đầy đủ. Trong cột gốc, `nguoi`, `va_cham`, `phuong_tien` chỉ các bảng tương ứng sau làm sạch. Khóa khác `NA` phải duy nhất ở phía bảng vụ/xe; khóa `NA` bên phải không được ghép với khóa `NA` của người. Mã phía người vẫn được giữ khi không tìm thấy vụ hoặc xe; các thuộc tính bổ sung từ phía không khớp là thiếu.

| STT | Tên cột | Cột gốc | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| ---: | --- | --- | --- | --- | --- | --- |
| 1 | `ma_nguoi` | `nguoi.person_id` | `string` | — | Các mã khác `NA` phải duy nhất; mã thiếu cần đối chiếu nguồn | Mã định danh bản ghi người (khóa chính theo lược đồ). |
| 2 | `ma_vu` | `nguoi.crash_record_id` | `string` | — | Chuỗi mã vụ | Mã vụ va chạm của người liên quan (khóa ngoại nối với bảng vụ). |
| 3 | `ma_xe` | `nguoi.vehicle_id` | `string` | — | Chuỗi mã xe hoặc `NA` | Mã phương tiện của người (khóa ngoại nối với bảng phương tiện; `NA` nếu đi bộ, xe đạp…). |
| 4 | `loai_nguoi` | `nguoi.person_type` | `category` | — | Các nhãn vai trò (mục 4.2) hoặc `NA` | Vai trò người tham gia giao thông đã chuẩn hóa. |
| 5 | `muc_thuong` | `nguoi.injury_classification` | `category` | — | 5 nhãn thương tật (mục 4.1) hoặc `NA` | Mức độ thương tật đã chuẩn hóa. |
| 6 | `la_ksi` | *(tính từ `muc_thuong`)* | `boolean` | — | `True`, `False` hoặc `NA` | `True` nếu tử vong hoặc thương nặng; `NA` khi thiếu `muc_thuong`. |
| 7 | `tuoi` | `nguoi.age` | `Int64` | năm tuổi | Số nguyên `0` – `110` (người lái: `1` – `110`) hoặc `NA` | Tuổi của người liên quan sau làm sạch. |
| 8 | `gioi_tinh` | `nguoi.sex` | `category` | — | `M`, `F` hoặc `NA` | Giới tính sau khi đổi `X` thành `NA`. |
| 9 | `thanh_pho` | `nguoi.city` | `string` | — | Tên thành phố in hoa (81 biến thể → `CHICAGO`) hoặc `NA` | Thành phố cư trú đã chuẩn hóa. |
| 10 | `thoi_diem` | `va_cham.crash_date` | `datetime64[ns]` | — | Ngày giờ theo nguồn hoặc `NaT`; phạm vi nghiên cứu là năm `2024` | Thời điểm xảy ra vụ va chạm. |
| 11 | `gio` | `va_cham.crash_hour` | `Int8` | giờ | Số nguyên `0` – `23` hoặc `NA` | Giờ xảy ra vụ trong ngày (lấy từ `crash_hour`, không tính lại từ `thoi_diem`). |
| 12 | `anh_sang` | `va_cham.lighting_condition` | `category` | — | 5 nhãn ánh sáng (mục 4.3) hoặc `NA` | Điều kiện ánh sáng sau khi đổi nhãn báo thiếu thành `NA`. |
| 13 | `thoi_tiet` | `va_cham.weather_condition` | `category` | — | `CLEAR`, `RAIN`, `SNOW`, `OTHER`… hoặc `NA` | Điều kiện thời tiết sau khi đổi nhãn báo thiếu thành `NA`. |
| 14 | `loai_bao_cao` | `va_cham.report_type` | `category` | — | `ON SCENE`, `NOT ON SCENE (DESK REPORT)`… hoặc `NA` | Hình thức tiếp nhận báo cáo vụ va chạm. |
| 15 | `loai_don_vi` | `phuong_tien.unit_type` | `category` | — | `DRIVER`, `PARKED`, `PEDESTRIAN`, `BICYCLE`… hoặc `NA` | Loại đơn vị phương tiện khớp theo `ma_xe`. |
| 16 | `loai_xe` | `phuong_tien.vehicle_type` | `category` | — | `PASSENGER`, `SPORT UTILITY VEHICLE (SUV)`, `PICKUP`… hoặc `NA` | Loại phương tiện sau khi đổi nhãn báo thiếu thành `NA`. |
| 17 | `nam_xe` | `phuong_tien.vehicle_year` | `Int64` | năm | Số nguyên `1950` – `2025` hoặc `NA` | Năm đời xe đã làm sạch. |

Các nhãn vai trò, ánh sáng và giới tính nêu trong bảng là miền kỳ vọng/đã quan sát trên ảnh chụp khảo sát; mã hiện tại chưa chặn mọi nhãn ngoài các danh sách này. Riêng nhãn thương tật chưa được duyệt phát lỗi để đối chiếu.

### 3.2. Các cột phân nhóm và bảng tổng hợp KSI (`b1_*.csv`, `b2_*.csv`)

Đây là lược đồ phân tích dự kiến; mô-đun phân tích hiện còn khung. Kiểu dữ liệu dưới đây là đề xuất bàn giao, chưa phải dtype đã kiểm chứng trên đầu ra thực tế.

| Tên cột | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- |
| `nhom_nguoi` | Nhãn nhóm | — | `di_bo`, `xe_dap`, `tren_o_to`, `khac` | Nhóm người tham gia gom từ `loai_nguoi` (mục 4.2). |
| `nhom_anh_sang` | Nhãn nhóm | — | `ngay`, `dem`, `chang_vang`, `khong_ro` | Nhóm ánh sáng gom từ `anh_sang` (mục 4.3; thiếu ánh sáng → `khong_ro`). |
| `nhom_doi_xe` | Nhãn nhóm | — | `0-4`, `5-9`, `10-14`, `15+` hoặc thiếu | Nhãn nhóm tuổi xe (`2024 - nam_xe`, đơn vị năm tuổi xe) tính cho người trên 4 loại xe con (mục 4.4). |
| `so_nguoi` | Số nguyên | người | Số nguyên `≥ 0` | Số người có dữ liệu mức thương tật (`la_ksi` khác `NA`) trong nhóm — mẫu số tỷ lệ KSI. |
| `so_ksi` | Số nguyên | người | Số nguyên từ `0` đến `so_nguoi` | Số người tử vong hoặc thương nặng (`la_ksi = True`) trong nhóm — tử số tỷ lệ KSI. |
| `ty_le_ksi_pct` | Số thực hoặc thiếu | % | Số thực `0,0` – `100,0` khi mẫu số dương; mẫu số 0 không có tỷ lệ xác định | Phần trăm người bị thương nặng hoặc tử vong: `100 × so_ksi / so_nguoi`. |

*Ghi chú:* Các nhóm có `so_nguoi < 300` được đánh dấu cỡ mẫu nhỏ và không dùng cho kết luận chính. Trong tệp `ket_qua/tom_tat.json`, mức chênh lệch KSI đêm – ngày tính theo **điểm phần trăm**, còn tỷ số KSI giữa xe `15+` năm và xe `0-4` năm tính theo **lần**.

### 3.3. Hai bảng đối chiếu chất lượng dữ liệu (`b0_*.csv`)

- **`b0_xe_trung_khoa.csv`** ghi mọi dòng thuộc nhóm trùng khóa `(crash_record_id, unit_no)`. Tệp gồm 8 cột của bảng phương tiện sau khi chuẩn hóa danh mục, đổi nhãn báo thiếu sang `NA` và làm sạch năm xe, cùng hai cột `duoc_giu` và `ly_do_xu_ly`.
- **`b0_dong_khong_khop.csv`:** giữ 17 cột của `nguoi_ghep` và thêm cột `ly_do` (một người xuất hiện nhiều dòng nếu thuộc nhiều lý do).

| Tên cột thêm | Thuộc tệp | Kiểu dữ liệu | Đơn vị | Miền giá trị | Ý nghĩa |
| --- | --- | --- | --- | --- | --- |
| `duoc_giu` | `b0_xe_trung_khoa.csv` | `boolean` trong bộ nhớ | — | `True`, `False` | `True` cho dòng được giữ, `False` cho dòng bị loại. Mọi dòng trong nhóm cần đối chiếu đều có giá trị `True`. |
| `ly_do_xu_ly` | `b0_xe_trung_khoa.csv` | `string` trong bộ nhớ | — | `giu_dong_dai_dien`, `loai_dong_trung`, `giu_nhom_can_doi_chieu` | `giu_dong_dai_dien` đánh dấu dòng đại diện được giữ. `loai_dong_trung` đánh dấu dòng bị loại khi đã chọn được đại diện. `giu_nhom_can_doi_chieu` đánh dấu từng dòng được giữ trong nhóm chưa thể chọn đại diện an toàn. |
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
| Nhãn hợp lệ khác | `khac` | Các vai trò còn lại ngoài 4 nhãn đầu. |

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

Chỉ tính cho người đi trên 4 loại xe con: `PASSENGER` (xe con), `SPORT UTILITY VEHICLE (SUV)`, `VAN/MINI-VAN`, `PICKUP` (bán tải), với tuổi xe `tuoi_xe = 2024 - nam_xe`:

| Mã `nhom_doi_xe` | Khoảng `tuoi_xe` (năm) | Khoảng `nam_xe` tương ứng | Ý nghĩa |
| --- | --- | --- | --- |
| `0-4` | `0` – `4` | `2020` – `2024` | Xe dưới 5 năm tuổi *(nhóm xe đời mới)*. |
| `5-9` | `5` – `9` | `2015` – `2019` | Xe từ 5 đến 9 năm tuổi. |
| `10-14` | `10` – `14` | `2010` – `2014` | Xe từ 10 đến 14 năm tuổi. |
| `15+` | `≥ 15` | `1950` – `2009` | Xe từ 15 năm tuổi trở lên *(nhóm xe đời cũ)*. |

*(Xe có `nam_xe = 2025` là năm đời xe hợp lệ khi làm sạch nhưng cho `tuoi_xe = -1`, không thuộc các khoảng trên. Cách biểu diễn/báo cáo trường hợp này chưa được triển khai; không tự gán vào `0-4` hoặc khẳng định đã tạo `NA` ở đầu ra).*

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
- **Khóa nối người – phương tiện (`vehicle_id`):** metadata Chicago mô tả `People.vehicle_id` tương ứng `CRASH_UNIT_ID`, nhưng [notebook khảo sát ảnh chụp năm 2024](../notebooks/1.0-khao-sat-ban-dau.ipynb) ghi nhận 5.986/246.702 người thiếu mã xe và 0 mã có giá trị không tìm thấy trong `Vehicles.vehicle_id`: 240.716 người có mã đều khớp tập khóa raw. Đây là kiểm tra sự tồn tại khóa trước xử lý trùng, không phải xác nhận toàn pipeline đã ghép thành công; dự án hiện nối trực tiếp hai cột cùng tên `vehicle_id`.
