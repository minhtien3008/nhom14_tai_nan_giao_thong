# Kế hoạch dự kiến — Hướng 3.10: Tai nạn giao thông Chicago 2024

## 1. Câu hỏi phân tích

> Năm 2024 ở Chicago, tỷ lệ người bị thương nặng hoặc tử vong (KSI) chênh bao nhiêu điểm phần trăm giữa ban đêm và ban ngày đối với người đi bộ, người đi xe đạp và người trên ô tô? Riêng người trên xe con, xe từ 15 năm tuổi trở lên có tỷ lệ KSI gấp bao nhiêu lần xe dưới 5 năm tuổi?

- Câu trả lời là **một bảng so sánh** theo nhóm người × điều kiện ánh sáng, cộng hai con số: chênh lệch điểm phần trăm ngày–đêm của người đi bộ và tỷ số KSI giữa xe đời cũ và xe đời mới.
- **KSI** (killed or seriously injured) = `injury_classification ∈ {FATAL, INCAPACITATING INJURY}`. Mẫu số là số người có trong bảng người (không phải số vụ), trừ 39 người thiếu `injury_classification`; số người bị loại này được báo cáo.
- Đây là phân tích **mô tả**, không kết luận nhân quả. Xe đời cũ có thể đi cùng tài xế trẻ, loại đường hoặc tốc độ khác; báo cáo phải nói rõ điều này.
- Phép thử câu 3 của phụ lục: bỏ bảng vụ thì không biết ánh sáng; bỏ bảng phương tiện thì không biết đời xe; bỏ bảng người thì không có mức thương tật theo từng người. Cả ba bảng đều cần.

**Kết quả thử trên dữ liệu khảo sát** (chỉ để đối soát, số nộp phải sinh từ pipeline):

| Nhóm | KSI ban ngày | KSI ban đêm |
|---|---:|---:|
| Đi bộ | 13,56% (277/2.043) | 16,94% (167/986) |
| Xe đạp | 6,76% (112/1.657) | 10,62% (51/480) |
| Trên ô tô | 0,45% (700/155.705) | 0,98% (609/62.214) |

Người trên xe con: đời xe 0–4 năm 0,560% (261/46.581), 15 năm trở lên 0,812% (319/39.274), tỷ số khoảng 1,45 lần.

## 2. Dữ liệu và bằng chứng đạt mục 3.11

Cả ba bảng thuộc cổng dữ liệu mở của thành phố Chicago, lấy qua REST API Socrata (SODA), lọc `crash_date` trong năm 2024.

| Bảng | Mã tập dữ liệu | Số dòng 2024 | Khoá | Trường dùng |
|---|---|---:|---|---|
| Traffic Crashes – Crashes | [`85ca-t3if`](https://data.cityofchicago.org/d/85ca-t3if) | 112.056 | `crash_record_id` | `crash_date`, `lighting_condition`, `weather_condition`, `crash_hour`, `posted_speed_limit`, `latitude`, `longitude`, `report_type` |
| Traffic Crashes – Vehicles | [`68nd-jvt3`](https://data.cityofchicago.org/d/68nd-jvt3) | 228.316 | `crash_unit_id`; `vehicle_id`; (`crash_record_id`, `unit_no`) | `unit_type`, `vehicle_type`, `make`, `vehicle_year` |
| Traffic Crashes – People | [`u6pd-qa9d`](https://data.cityofchicago.org/d/u6pd-qa9d) | 246.702 | `person_id`; khoá ngoài `crash_record_id`, `vehicle_id` | `person_type`, `injury_classification`, `age`, `sex`, `city`, `zipcode` |

**Giấy phép.** [Data Terms of Use của City of Chicago](https://www.chicago.gov/city/en/narr/foia/data_disclaimer.html): dữ liệu được cung cấp công khai, "as is". Ứng dụng hoặc sản phẩm dẫn xuất phải kèm đoạn miễn trừ *"This site provides applications using data that has been modified for use from its original source, www.cityofchicago.org…"*. Ghi đoạn này vào README và báo cáo. Mô tả tập dữ liệu ghi rõ đã loại *"any personally identifiable information"*.

| Điều kiện 3.11 | Bằng chứng |
|---|---|
| 1. Hai nguồn ghép bằng khoá | Ba bảng khác lược đồ, cùng trang công bố, đúng câu "hai tệp tải về từ cùng một trang nhưng có cấu trúc khác nhau và phải ghép theo khoá". Người → vụ theo `crash_record_id` (khớp 100%), người → xe theo `vehicle_id` (khớp 100% trên người có `vehicle_id`). Cả hai phép ghép `validate="many_to_one"`, giữ nguyên 246.702 dòng |
| 2. Tệp ≥ 5 MB hoặc API phân trang | Có cả hai: API phân trang bằng `$limit`/`$offset` (đã thử trang 50.000 dòng, mã 200, 56 giây), và mỗi bảng 70–85 MB khi lưu CSV |
| 3. ≥ 20.000 dòng sau ghép | 246.702 dòng mức người |
| 4. ≥ 3/4 khuyết tật | Đủ **4/4**, chi tiết ở bảng dưới |
| 5. Ngày giờ, giấy phép, không định danh | Có `crash_date` (ngày giờ), Terms of Use cho phép dùng công khai, dữ liệu đã loại thông tin định danh. Các cột tuổi, giới tính, thành phố, mã bưu chính chỉ dùng ở mức tổng hợp; không dùng `ems_run_no`, `hospital`, `bac_result_value` |

**Khuyết tật đã đo bằng pandas trên ảnh chụp 2024:**

| Loại | Số liệu và ví dụ |
|---|---|
| Thiếu | `age` thiếu 70.305/246.702 người (28,5%). `vehicle_year` thiếu 37.715 xe (16,5%). `report_type` thiếu 5.072 vụ, toạ độ thiếu 1.189 vụ, `lane_cnt` trống 112.039/112.056. Giá trị gác mang nghĩa thiếu: `lighting_condition = UNKNOWN` 7.093 vụ, `weather_condition = UNKNOWN` 8.826, `make = UNKNOWN` 21.032 xe, `vehicle_type = UNKNOWN/NA` 17.186 xe |
| Trùng | 236 dòng xe dư theo khoá (`crash_record_id`, `unit_no`), thuộc 233 nhóm: 139 nhóm là **một dòng rỗng** (không có `unit_type`, hãng, năm) kèm một dòng đầy đủ; 2 nhóm giống hệt trừ mã; 92 nhóm khác nội dung (ví dụ cùng xe Mercury 2004 ghi hai lần với vùng va chạm khác nhau) |
| Kiểu sai | Đọc mặc định, pandas biến `vehicle_id`, `age`, `seat_no`, `vehicle_year` thành `float64` (`1856774.0`) và cảnh báo *mixed types* ở 10 cột. `vehicle_year` có 136 giá trị vượt 2025 (`9999` ×39, `2914`, `2209`). `zipcode` có 321 giá trị không phải 5 chữ số (`UNKNOWN`, `UNK`, `606041`). `posted_speed_limit` có 68 giá trị không chia hết cho 5 (`2`, `3`, `7`, `33`…); 194 vụ có tốc độ biển báo bằng 0 (nơi không có biển, chủ yếu bãi đỗ xe). 7 vụ có toạ độ bằng 0. `sex = X` ở 22.762 người (21.313 là người lái) |
| Danh mục | `city` có 4.017 giá trị phân biệt. Ứng viên biến thể của CHICAGO tìm theo mã bưu chính `606xx`: 145 tên trên 2.275 người, lớn nhất `CHGO` 1.039 người, rồi `CHCIAGO` 267, `CHIAGO` 127 (số cuối lấy từ bảng ánh xạ đã duyệt). `lighting_condition` tách `DARKNESS` và `DARKNESS, LIGHTED ROAD`, `injury_classification` có `REPORTED, NOT EVIDENT` cần quy ước nhóm |

**Không coi là trùng:** 409 người giống nhau ở mọi cột trừ `person_id` (thường là nhiều hành khách cùng ghế loại 7, cùng không bị thương). Đây là người khác nhau trên cùng một xe, giống trường hợp nhiều dòng hàng trong một hóa đơn. Bảng phương tiện cũng chứa đơn vị không phải xe (`PEDESTRIAN` 3.345, `BICYCLE` 2.349…), không có `vehicle_id`, là dòng hợp lệ.

**Việc cần kiểm tra trong notebook (tuần 12):**

- 92 nhóm xe trùng khoá khác nội dung: đâu là bản sửa sau (so `crash_unit_id`), người trỏ tới bản nào (91 người đang trỏ tới dòng có `crash_unit_id` nhỏ hơn). Huy làm.
- Bảng ánh xạ biến thể CHICAGO (quy trình ở mục 4). Tiến lập, Huy duyệt chéo.
- Phân bố KSI theo tháng và theo giờ để thấy kết quả có ổn định không.
- Tỷ lệ báo cáo tại bàn (`NOT ON SCENE (DESK REPORT)`, 57.047 vụ) theo nhóm người, vì loại báo cáo ảnh hưởng mức độ ghi nhận thương tật.
- Đối chiếu số dòng tải qua API với số đếm `count(*)` của từng bảng.

## 3. Luồng xử lý và lược đồ bàn giao

```
            ┌─ BoTaiDuLieu (chỉ tải khi chưa có trong data/raw/, phân trang $limit/$offset) ─┐
nap        : nap_du_lieu(thu_muc_bang) ──► va_cham_tho, phuong_tien_tho, nguoi_tho
lam-sach   : lam_sach(moi bang) ──► 3 bảng sạch ──► BoGhepNguon(...).ghep() ──► nguoi_ghep
phan-tich  : tong_hop(nguoi_ghep, theo=[...]) ; tra_loi_cau_hoi(nguoi_ghep) ──► ket_qua/bang/*.csv, tom_tat.json
bieu-do    : ve_bieu_do(nguoi_ghep, "ket_qua/hinh") ──► ket_qua/hinh/*.png, cập nhật tom_tat.json
```

| Giai đoạn | Đọc | Ghi (chỉ do `chay.py` ghi, trừ hình) |
|---|---|---|
| `nap` | `data/raw/chicago/<bang>/trang_<n>.csv` (tải về trước nếu thiếu) | `data/interim/{va_cham,phuong_tien,nguoi}_tho.pkl` |
| `lam-sach` | `data/interim/` | `data/processed/nguoi_ghep.pkl`, `ket_qua/bang/b0_xe_trung_khoa.csv`, `b0_dong_khong_khop.csv` |
| `phan-tich` | `data/processed/` | `ket_qua/bang/b1_ksi_theo_nhom_anh_sang.csv`, `b2_ksi_theo_doi_xe.csv`, `ket_qua/tom_tat.json` |
| `bieu-do` | `data/processed/` | `ket_qua/hinh/h*.png`, thêm khoá `hinh` vào `tom_tat.json` |

- Mỗi giai đoạn chạy riêng được. Thiếu đầu vào thì báo "chạy `--giai-doan <trước>` trước" kèm tên tệp còn thiếu, thoát mã 1.
- `nap_du_lieu(duong_dan)` nhận **thư mục của một bảng**, đọc mọi trang CSV và nối dọc. Nối dọc các trang chỉ là một nguồn; phép ghép thật ở `BoGhepNguon`.
- `lam_sach(df)` nhận **một bảng**, nhận diện loại bảng theo cột khoá (`person_id` → người, `crash_unit_id` → phương tiện, còn lại → vụ) rồi gọi lớp làm sạch tương ứng. Nhờ vậy giữ đúng chữ ký ở mục 5.2.
- **Chọn cột ngay lúc tải**: danh sách `cot_tai` của từng bảng trong cấu hình được gửi qua `$select`, nên `data/raw/` chỉ chứa các cột cần dùng. Đọc lại dưới dạng chuỗi với `dtype` khai báo. Khảo sát đọc đủ cột mất 9 giây, đỉnh 1,2 GB RAM; chỉ tải cột cần dùng thì nhẹ hơn.
- Đổi `cot_tai` thì phải xoá `data/raw/chicago/<bang>/` và tải lại. `BoTaiDuLieu` so tiêu đề cột của trang đã có với `cot_tai`; lệch thì phát `LoiNguonDuLieu`, không dùng bộ đệm cũ.

**Lược đồ tại ba điểm bàn giao.** Tên cột chốt trong `cau_hinh.yaml` và mô tả đủ trong `tai_lieu/tu_dien_du_lieu.md`.

| Điểm bàn giao | Bảng | Cột |
|---|---|---|
| ① Sau nạp | `va_cham_tho`, `phuong_tien_tho`, `nguoi_tho` | Cột gốc của Socrata trong danh sách `cot_tai`, giữ nguyên tên, đọc tất cả dưới dạng chuỗi |
| ② Sau làm sạch và ghép | `nguoi_ghep` (một dòng một người) | 17 cột, chi tiết ở bảng dưới |
| ③ Tổng hợp | `bang_ksi` | `nhom_nguoi`, `nhom_anh_sang`, `nhom_doi_xe`, `so_nguoi`, `so_ksi`, `ty_le_ksi_pct` |

**Lược đồ ② `nguoi_ghep`** (chốt ở buổi họp 01/12). Kiểu `string`, `category`, `Int64`, `boolean` của pandas giữ được NA mà không biến số nguyên thành số thực.

| Cột | Lấy từ | Kiểu pandas | Ghi chú |
|---|---|---|---|
| `ma_nguoi` | người.`person_id` | `string` | khoá chính, duy nhất |
| `ma_vu` | người.`crash_record_id` | `string` | khoá ghép với vụ |
| `ma_xe` | người.`vehicle_id` | `string` | NA với 5.986 người (đi bộ, xe đạp…), hợp lệ |
| `loai_nguoi` | người.`person_type` | `category` | |
| `muc_thuong` | người.`injury_classification` | `category` | 39 NA |
| `la_ksi` | suy ra từ `muc_thuong` | `boolean` | `FATAL`, `INCAPACITATING INJURY` → True; `muc_thuong` NA → NA |
| `tuoi` | người.`age` | `Int64` | NA nếu ngoài miền (mục 4) |
| `gioi_tinh` | người.`sex` | `category` | `M`, `F`; `X` → NA |
| `thanh_pho` | người.`city` | `string` | đã chuẩn hoá biến thể CHICAGO (mục 4) |
| `thoi_diem` | vụ.`crash_date` | `datetime64[ns]` | |
| `gio` | vụ.`crash_hour` | `Int8` | 0–23 |
| `anh_sang` | vụ.`lighting_condition` | `category` | |
| `thoi_tiet` | vụ.`weather_condition` | `category` | |
| `loai_bao_cao` | vụ.`report_type` | `category` | |
| `loai_don_vi` | xe.`unit_type` | `category` | |
| `loai_xe` | xe.`vehicle_type` | `category` | |
| `nam_xe` | xe.`vehicle_year` | `Int64` | NA nếu ngoài miền (mục 4) |

Không đưa vào ②: `crash_unit_id`, `unit_no` (chỉ dùng để bỏ xe trùng), `make`, `zipcode`, `posted_speed_limit`, toạ độ. Các cột này vẫn được làm sạch ở bảng của mình để đếm khuyết tật.

**Danh sách `cot_tai` (26 cột: vụ 9, xe 8, người 9).** Khảo sát trên ảnh chụp 2024 trong `data/khao_sat_mth10605/tai_nan/chicago/` (vụ 49 cột, xe 71, người 29). Chỉ lấy cột mà lược đồ ②, phép ghép, quy tắc làm sạch mục 4 hoặc notebook khảo sát cần. Tỷ lệ có giá trị đo trên ảnh chụp đó.

| Bảng | Cột | Dùng cho | Có giá trị |
|---|---|---|---:|
| vụ | `crash_record_id` | khoá vụ, ghép với người | 100% |
| vụ | `crash_date` | `thoi_diem`, kiểm tra năm, biểu đồ theo tháng | 100% |
| vụ | `crash_hour` | `gio` | 100% |
| vụ | `lighting_condition` | `anh_sang` → `nhom_anh_sang` | 100% |
| vụ | `weather_condition` | `thoi_tiet` | 100% |
| vụ | `report_type` | `loai_bao_cao` (giới hạn: báo cáo tại bàn) | 95,5% |
| vụ | `posted_speed_limit` | chỉ làm sạch, đếm `kieu_sai`/`gia_tri_thieu` | 100% |
| vụ | `latitude`, `longitude` | chỉ làm sạch, đếm toạ độ ngoài khung Chicago | 98,9% |
| xe | `crash_unit_id` | chọn bản cập nhật sau trong nhóm xe trùng khoá | 100% |
| xe | `crash_record_id`, `unit_no` | khoá nhóm xe trùng | 100% |
| xe | `vehicle_id` | khoá xe, ghép với người | 97,3% |
| xe | `unit_type` | `loai_don_vi` | 99,9% |
| xe | `vehicle_type` | `loai_xe`, lọc xe con cho `nhom_doi_xe` | 97,3% |
| xe | `vehicle_year` | `nam_xe` → `nhom_doi_xe` | 83,5% |
| xe | `make` | chỉ làm sạch, đếm giá trị gác `UNKNOWN`; notebook so nhóm xe trùng | 97,3% |
| người | `person_id` | `ma_nguoi`, khoá chính | 100% |
| người | `crash_record_id`, `vehicle_id` | khoá ghép với vụ và xe | 100%, 97,6% |
| người | `person_type` | `loai_nguoi` → `nhom_nguoi` | 100% |
| người | `injury_classification` | `muc_thuong` → `la_ksi` | 100% |
| người | `age`, `sex` | `tuoi`, `gioi_tinh` | 71,5%, 98% |
| người | `city` | `thanh_pho`, chuẩn hoá tên thành phố | 72,4% |
| người | `zipcode` | notebook lập bảng ánh xạ biến thể CHICAGO (lăng kính mã bưu chính) | 68,4% |

- Ba bảng chỉ giữ 26 cột này thì còn khoảng **117 MB** CSV, so với khoảng 228 MB nếu tải đủ cột. Tải ít cột hơn, nhưng số dòng không đổi.
- **Không tải**: `lane_cnt` (0% có giá trị), `location` (trùng `latitude`/`longitude`), `crash_date` ở bảng xe và người (đã có ở bảng vụ; `$where` lọc năm vẫn dùng được cột này mà không cần `$select`), `seat_no`, các cột định danh hoặc nhạy cảm (`ems_run_no`, `hospital`, `bac_result_value`), các cột khác không phục vụ câu hỏi.
- `first_crash_type`, `trafficway_type` chỉ dùng để giải thích 194 vụ có tốc độ biển báo bằng 0 trong lúc khảo sát, nên không tải. Thêm cột vào `cot_tai` thì phải tải lại bảng đó (mục 3).

`tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do` cùng nhận bảng theo lược đồ ②. Các nhóm `nhom_nguoi`, `nhom_anh_sang`, `nhom_doi_xe` do phần phân tích sinh ra từ ② theo ánh xạ trong cấu hình.

## 4. Quy tắc làm sạch

Tất cả quy tắc và danh sách đặt trong `cau_hinh.yaml` (chốt ở buổi họp 01/12). `lam_sach` luôn làm trên bản sao. **Không loại người** ở bước này; chỉ chuẩn hoá và gắn nhãn, để phần phân tích quyết định mẫu số và đếm được số bị loại.

| Khuyết tật hoặc tình huống | Bảng | Cách xử lý | Lý do và hệ quả nếu làm cách khác | Khoá thống kê |
|---|---|---|---|---|
| Mã định danh bị đọc thành số thực (`1856774.0`) | xe, người | Đọc mọi cột dưới dạng chuỗi; mã giữ nguyên chuỗi | Mã ở dạng số thực sẽ ghép trượt với bảng bên kia và mất số 0 đầu | `kieu_sai` |
| Ngày giờ dạng chuỗi ISO (`2024-01-01T00:00:00.000`) | vụ | Đổi sang `datetime`; giá trị không đọc được thì đếm và ghi nhật ký | Cần kiểu đúng để lọc năm, lấy giờ | `kieu_sai` |
| `vehicle_year` ngoài miền 1950–2025 (ví dụ `1900`, `9999`, `2914`), 204 ô | xe | Đặt NA, đếm | Giữ lại thì `9999` thành xe "−7975 năm tuổi". Cận trên ghi cứng **năm dữ liệu + 1 = 2025** trong cấu hình, không dùng năm hiện tại, để chạy lại năm sau vẫn ra cùng kết quả | `kieu_sai` |
| `age` ngoài miền 0–110; `age = 0` với `DRIVER` (888 người) | người | Đặt NA, đếm. **Giữ** tuổi 0 của hành khách và người đi bộ | Tuổi 0 của người lái là giá trị điền mặc định; hành khách, người đi bộ tuổi 0 có thể là trẻ sơ sinh | `kieu_sai` |
| `posted_speed_limit` khác 0 nhưng không chia hết cho 5 (68 vụ) | vụ | Đặt NA, đếm | Biển tốc độ ở Chicago là bội của 5; `2`, `3`, `33` là nhập sai | `kieu_sai` |
| Toạ độ ngoài khung Chicago (vĩ độ 41,6–42,1; kinh độ −88,0 – −87,5), hiện là 7 vụ (0, 0) | vụ | Đặt NA cả hai toạ độ, đếm | Dùng khung bao thay cho "bằng 0" để bắt cả lỗi khác | `kieu_sai` |
| Giá trị gác, khai báo **theo từng cột** (bảng dưới) | cả ba | Đổi thành NA | Để `UNKNOWN` thành một loại riêng sẽ đưa nó vào mẫu số như một điều kiện ánh sáng có thật. Không dùng một danh sách chung cho mọi cột, vì `OTHER` ở `vehicle_type` và `weather_condition` là loại có thật | `gia_tri_thieu` (đếm ô thiếu ở bảng `truoc`, kể cả giá trị gác) |
| Cột trống gần hết (`lane_cnt`) | vụ | Không đưa vào `cot_tai`, nên không tải về | Không dùng cho câu hỏi | — |
| Xe trùng khoá (`crash_record_id`, `unit_no`) | xe | Trong mỗi nhóm: bỏ dòng rỗng; giữ dòng có người tham chiếu; nếu vẫn còn nhiều dòng thì giữ `crash_unit_id` lớn nhất (bản cập nhật sau). Mọi nhóm ghi ra `b0_xe_trung_khoa.csv` | Không bỏ thì một xe được đếm hai lần, phép ghép người → xe vẫn đúng nhưng thống kê theo xe sai. Không giữ dòng có người tham chiếu thì người mất đời xe | `ban_ghi_trung` |
| Người giống nhau trừ `person_id` | người | **Giữ** | Là nhiều hành khách khác nhau; loại đi sẽ làm giảm mẫu số | — |
| `city` viết sai (`CHGO`, `CHCIAGO`, `CHICAG`…) hoặc ghi tên khu phố của Chicago (`NORWOOD PARK`…) | người | Viết hoa, bỏ khoảng trắng và ký tự rác cuối chuỗi, tra bảng ánh xạ tường minh trong cấu hình về `CHICAGO`; tên không có trong bảng giữ nguyên | Phục vụ cột `thanh_pho` và tỷ lệ người ngoài Chicago ở phần giới hạn; không dùng cho câu hỏi chính. Không dùng so khớp mờ vì ngưỡng độ giống không tách được `CHGO` với `EAST CHICAGO`, `CHICAGO RIDGE` | `danh_muc_chuan_hoa` |
| Nhãn danh mục viết hoa/khoảng trắng không đều | cả ba | `strip()`, viết hoa | Tránh tách một loại thành hai | `danh_muc_chuan_hoa` |

**Giá trị gác theo từng cột** (số ô đo trên ảnh chụp khảo sát):

| Bảng.cột | Giá trị gác | Số ô |
|---|---|---:|
| vụ.`lighting_condition` | `UNKNOWN` | 7.093 |
| vụ.`weather_condition` | `UNKNOWN` | 8.826 |
| vụ.`posted_speed_limit` | `0` (nơi không có biển) | 194 |
| xe.`vehicle_type` | `UNKNOWN/NA` | 17.186 |
| xe.`make` | `UNKNOWN` | 21.032 |
| người.`city` | `UNKNOWN`, `UNK` | 1.206 |
| người.`sex` | `X` | 22.762 |

- `injury_classification` không có giá trị gác; `REPORTED, NOT EVIDENT` là một mức thương tật, tính vào "không KSI".
- `OTHER (EXPLAIN IN NARRATIVE)` không xuất hiện ở các cột đang dùng của dữ liệu 2024, nhưng vẫn khai báo trong cấu hình phòng khi tải lại có giá trị này.

**Lập bảng ánh xạ biến thể CHICAGO** (một lần, trong notebook, trên dữ liệu có `zipcode`). Bốn cách làm lộ ứng viên: người có zip `606xx` nhưng ghi tên khác; tên có cùng bộ chữ cái với CHICAGO (lỗi đảo phím); các tên đứng quanh `CHICAGO` theo thứ tự chữ cái (thiếu, thừa chữ cuối); tên chứa `CAG`, `ICA`, `HIC` (để lật ra thành phố cần loại). Quy tắc duyệt: nhận nếu ≥ 90% người mang tên đó có zip `606xx` và tên là viết tắt, gõ sai, gõ lặp của CHICAGO hoặc tên khu phố của Chicago; loại nếu zip ngoài `606xx` hoặc tên có `EAST`, `WEST`, `NORTH`, `HEIGHTS`, `HTS`, `RIDGE`, và loại các làng giáp ranh dùng chung zip (`BURNHAM`, `STICKNEY TOWNSHIP`); không có zip mà mơ hồ thì giữ nguyên. Ô ghi zip thay cho tên (`60637`) giữ nguyên. Tiến lập, Huy duyệt chéo; bảng duyệt giữ trong notebook làm bằng chứng.

**Định nghĩa bốn khoá của `thong_ke_lam_sach(truoc, sau)`**, tính được chỉ từ hai bảng để kiểm thử bất biến bằng số đếm tay:

- `gia_tri_thieu`: số ô thiếu hoặc mang giá trị gác ở `truoc`, trong các cột được xử lý.
- `ban_ghi_trung`: `len(truoc) - len(sau)`, vì chỉ bước bỏ xe trùng khoá làm giảm số dòng.
- `kieu_sai`: số ô ở `truoc` không chuyển được sang kiểu khai báo hoặc nằm ngoài miền khai báo.
- `danh_muc_chuan_hoa`: số ô có giá trị bị đổi sau khi chuẩn hoá danh mục.

`chay.py` cộng bốn khoá của ba bảng để ghi vào `tom_tat.json`, đồng thời ghi riêng từng bảng vào nhật ký.

**Ghép (`BoGhepNguon`).**

- Kiểm tra `crash_record_id` duy nhất trong bảng vụ và `vehicle_id` duy nhất trong bảng xe sau khi bỏ trùng. Trùng thì phát `KhoaTrungError`.
- Người ← vụ theo `crash_record_id`, người ← xe theo `vehicle_id`, cả hai `how="left"`, `validate="many_to_one"`; kiểm tra số dòng trước và sau bằng nhau.
- Người không khớp vụ hoặc xe (người đi bộ, xe đạp không có `vehicle_id` là hợp lệ) được đếm theo lý do và ghi ra `b0_dong_khong_khop.csv`, không bỏ im lặng.

## 5. Quy tắc tính chỉ số

Mọi ngưỡng và ánh xạ đặt trong cấu hình, chốt ở tuần 12 trước khi phân tích.

- **`nhom_nguoi`**: `PEDESTRIAN` → `di_bo`; `BICYCLE` → `xe_dap`; `DRIVER`, `PASSENGER` → `tren_o_to`; còn lại → `khac` (vẫn có trong bảng, không đưa vào so sánh chính).
- **`nhom_anh_sang`**: `DAYLIGHT` → `ngay`; `DARKNESS`, `DARKNESS, LIGHTED ROAD` → `dem`; `DAWN`, `DUSK` → `chang_vang`; NA → `khong_ro`. So sánh chính chỉ dùng `ngay` và `dem`; số người bị loại vì `khong_ro` được báo cáo.
- **`nhom_doi_xe`**: tuổi xe = 2024 − `nam_xe`, chia `0–4`, `5–9`, `10–14`, `15+`. Chỉ tính cho người trên xe có `loai_xe ∈ {PASSENGER, SPORT UTILITY VEHICLE (SUV), VAN/MINI-VAN, PICKUP}`. Người thiếu năm xe (khoảng 32.700) được đếm và báo cáo.
- **Tỷ lệ KSI** của một nhóm = số người `la_ksi` ÷ số người trong nhóm có `la_ksi` khác NA. Người có `la_ksi` NA (39 người thiếu mức thương tật) bị loại khỏi mẫu số và được báo cáo. Báo cáo kèm tử số và mẫu số, vì số ca KSI chỉ vài trăm.
- **Nhóm ít dữ liệu**: chỉ đưa vào so sánh những ô có ít nhất `so_nguoi_toi_thieu` người (mặc định 300); ô nhỏ hơn vẫn có trong bảng, có cờ.

## 6. Thiết kế lớp (25%)

Gói mã: `src/tai_nan_giao_thong/`.

| Lớp | Tệp | Trách nhiệm trong một câu | Người phụ trách |
|---|---|---|---|
| `LoiDoAn(Exception)` và các lớp con `ThieuCotError`, `BangRongError`, `CotToanGiaTriThieuError`, `KhoaTrungError`, `LoiNguonDuLieu`, `LoiCauHinh` | `lop_co_so.py` | Phân loại mọi lỗi do chương trình chủ động phát ra | Huy |
| `NguonDuLieu(ABC)` | `lop_co_so.py` | Giao diện chung: đọc một bảng thành DataFrame, khai báo `cot_bat_buoc` và kiểu cột | Huy |
| `NguonVaCham`, `NguonPhuongTien`, `NguonNguoi` (con của `NguonDuLieu`) | `nap.py` | Mỗi lớp đọc thư mục trang CSV của một bảng với `dtype` và cột bắt buộc riêng; danh sách cột lấy từ `cot_tai` của `CauHinh`, không ghi cứng trong lớp | Huy |
| `BoTaiDuLieu` | `nap.py` | Tải các cột trong `cot_tai` của từng bảng qua API Socrata theo trang `$limit`/`$offset` vào `data/raw/` khi chưa có, không ghi đè | Huy |
| `CauHinh` | `cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra giá trị và cung cấp tham số | Huy |
| `BoLamSach(ABC)` | `lam_sach.py` | Khuôn làm sạch chung (bản sao, kiểm tra cột, đổi giá trị gác, chuẩn hoá danh mục) và bước riêng trừu tượng | Tiến |
| `BoLamSachVaCham`, `BoLamSachPhuongTien`, `BoLamSachNguoi` | `lam_sach.py` | Cài đè bước riêng: ngày giờ và tốc độ; bỏ xe trùng khoá và năm xe; tuổi và thành phố | Tiến |
| `BoThongKeLamSach` | `lam_sach.py` | Đếm bốn loại khuyết tật từ hai bảng trước và sau | Tiến |
| `BoGhepNguon` | `lam_sach.py` | Ghép người với vụ và xe, bảo đảm không nhân dòng và ghi lại dòng không khớp | Tiến |
| `BoPhanNhom` | `phan_tich.py` | Sinh `nhom_nguoi`, `nhom_anh_sang`, `nhom_doi_xe` theo ánh xạ cấu hình | Khiêm |
| `BoPhanTich` | `phan_tich.py` | Tổng hợp theo cột chỉ định và tính các con số trả lời câu hỏi | Khiêm |
| `BieuDo(ABC)` với `BieuDoKsiTheoAnhSang`, `BieuDoKsiTheoDoiXe`, `BieuDoKsiTheoGio` | `bieu_do.py` | Mỗi lớp con vẽ một loại biểu đồ lên trục cho trước | Khang |
| `BoVeBieuDo` | `bieu_do.py` | Gọi lần lượt các biểu đồ và lưu PNG từ 150 dpi vào thư mục ra | Khang |

**Đối chiếu yêu cầu mục 5.1:**

- **Từ 4 lớp trở lên**: 17 lớp và một nhóm lớp ngoại lệ.
- **Lớp trừu tượng có từ 2 lớp con**: ba nhóm — `NguonDuLieu.doc()` (3 lớp con), `BoLamSach._lam_sach_rieng()` (3 lớp con), `BieuDo.ve()` (3 lớp con).
- **Phương thức đặc biệt**: `NguonDuLieu.__repr__` (ghi nhật ký, ví dụ `NguonNguoi('data/raw/chicago/nguoi', 246702 dong)`), `NguonDuLieu.__len__`, `CauHinh.__getitem__`.
- **Quan hệ chứa**: các bộ làm sạch, `BoGhepNguon`, `BoPhanTich` nhận `CauHinh` qua `__init__`; `BoPhanTich` chứa `BoPhanNhom`; `BoVeBieuDo` chứa danh sách `BieuDo` và một `BoPhanTich`.
- **`@classmethod`, `@staticmethod`, `@property`**: `BoLamSach.cho_bang(df, cau_hinh)` (classmethod, chọn lớp con theo cột khoá — `lam_sach` dùng); `CauHinh.tu_tep()`; `BoLamSachPhuongTien.chon_dong_giu(nhom)` (staticmethod, quy tắc chọn dòng trong nhóm trùng); `BoTaiDuLieu.da_co_du_lieu`, `BoGhepNguon.so_dong_khong_khop` (property).
- **Ngoại lệ riêng**: mọi lỗi chủ động đều kế thừa `LoiDoAn`. `chay.py` bắt `LoiDoAn`, in thông báo kèm tên tệp hoặc cột, thoát mã 1, không in truy vết.
- **Dòng cho mục 3.12 / bản đăng ký**: việc chọn dòng giữ trong nhóm xe trùng khoá, ba bảng cùng khuôn làm sạch nhưng khác quy tắc riêng, và tải phân trang có bộ đệm là những chỗ cần thiết kế lớp chứ không chỉ gọi hàm pandas.

**Sáu hàm công khai là lớp vỏ mỏng**, ví dụ `lam_sach(df)` chỉ làm `BoLamSach.cho_bang(df, CauHinh.mac_dinh()).lam_sach(df)`.

## 7. Cấu hình, tải dữ liệu và tái lập (10%)

- **Tải lần đầu, các lần sau dùng bộ đệm.**
  - `BoTaiDuLieu` gọi `https://data.cityofchicago.org/resource/<ma>.csv` với `$select` là danh sách `cot_tai`, `$where` lọc năm, `$order=:id`, `$limit=50000`, `$offset` tăng dần cho tới khi trang trả về ít hơn `$limit` dòng. Đối chiếu tổng số dòng với `$select=count(*)`.
  - Mỗi trang ghi ra tên tạm, tải xong mới đổi tên. Bị ngắt thì không để lại tệp hỏng. Có thử lại khi máy chủ trả lỗi 5xx (đã gặp `internal-error` khi đếm bảng vụ) và thời gian chờ đủ dài (một trang khoảng 1 phút).
  - Chưa có dữ liệu mà không có mạng thì phát `LoiNguonDuLieu`, báo bảng thiếu và URL, thoát mã 1.
  - `BoTaiDuLieu` là lớp duy nhất ghi vào `data/raw/`, chỉ ghi tệp chưa tồn tại.
- **Ảnh chụp dữ liệu**: cổng dữ liệu được sửa liên tục (báo cáo được bổ sung sau). Lần tải đầu của nhóm là ảnh chụp chính thức; `data/raw/CACH_LAY_DU_LIEU.md` ghi URL, ngày tải, số dòng, kích thước và SHA-256 từng trang. Bản nộp không kèm dữ liệu tải về theo hướng dẫn của giảng viên; tải đủ cột thì dữ liệu thô khoảng 240 MB, vượt ngưỡng 200 MB của đề; chỉ tải `cot_tai` thì khoảng 117 MB (đo trên ảnh chụp khảo sát), ghi số thực tế vào `CACH_LAY_DU_LIEU.md`.
- **`cau_hinh.yaml`** chứa: thông tin nhóm, `seed`; đường dẫn tương đối, URL, mã tập dữ liệu, năm lọc, `kich_thuoc_trang`, thời gian chờ, số lần thử lại; `cot_tai` (danh sách cột tải về của từng bảng), kiểu khai báo, cột bắt buộc, bảng đổi tên cột; giá trị gác theo từng cột, miền hợp lệ (năm xe 1950–2025, tuổi 0–110, tốc độ, khung toạ độ Chicago), bảng biến thể tên thành phố; ánh xạ `nhom_nguoi`, `nhom_anh_sang`, mốc `nhom_doi_xe`, loại xe con, `so_nguoi_toi_thieu`; `dpi`, danh sách biểu đồ. Huy giữ tệp này; nội dung phần làm sạch (giá trị gác, miền hợp lệ, bảng biến thể thành phố) do Tiến cung cấp và duyệt trong PR của Huy.
- **`requirements.txt`** giữ như đã chốt (Python 3.14, sinh bằng `pip freeze`). Không cần thêm thư viện: `requests` cho API, `pandas` đọc CSV.
- **Nhật ký** `ket_qua/nhat_ky.log`: mỗi giai đoạn ghi thời điểm bắt đầu, số dòng vào/ra của từng bảng, số dòng bị loại theo lý do, số dòng không khớp khi ghép. Màn hình chỉ in `[xong] <giai đoạn>`.
- **Thời gian**: đọc và làm sạch đủ ba bảng khảo sát mất khoảng 9 giây, nên chạy toàn bộ từ dữ liệu đã có còn dư nhiều so với 5 phút. Lần tải đầu qua API khoảng 10 phút.

## 8. Đầu ra (15%)

Biểu đồ: 3–4 hình, PNG từ 150 dpi, có nhãn trục, đơn vị, chú giải; trục số bắt đầu từ 0, không dùng biểu đồ tròn.

| Hình | Loại | Trả lời phần nào |
|---|---|---|
| `h1_ksi_theo_nhom_anh_sang.png` | Cột nhóm: mỗi nhóm người hai cột ngày/đêm, ghi `so_ksi/so_nguoi` trên cột | Phần 1: chênh lệch ngày–đêm |
| `h2_ksi_theo_doi_xe.png` | Cột theo nhóm đời xe, có đường nét đứt mức chung của người trên xe con | Phần 2: xe đời cũ so với đời mới |
| `h3_ksi_theo_gio.png` | Đường theo giờ trong ngày, một đường cho mỗi nhóm người, trục phụ là số người | Dùng cột ngày giờ, cho thấy "đêm" tập trung ở khung giờ nào |
| `h4_ksi_theo_thang.png` (tuỳ chọn) | Đường theo tháng | Kết quả có ổn định qua năm không |

**`ket_qua/tom_tat.json`** có đúng các khoá ở mục 5.4. Khoá `ket_qua` dự kiến:

- `ty_le_ksi_di_bo_ngay_pct`, `ty_le_ksi_di_bo_dem_pct`, `chenh_lech_di_bo_dem_ngay_diem_pct`
- `ty_le_ksi_xe_dap_ngay_pct`, `ty_le_ksi_xe_dap_dem_pct`, `ty_le_ksi_tren_o_to_ngay_pct`, `ty_le_ksi_tren_o_to_dem_pct`
- `ty_le_ksi_xe_duoi_5_nam_pct`, `ty_le_ksi_xe_15_nam_tro_len_pct`, `ty_so_xe_cu_so_voi_xe_moi`
- `so_nguoi_loai_vi_anh_sang_khong_ro`, `so_nguoi_thieu_nam_xe`, `so_nguoi_thieu_muc_thuong`

## 9. Kiểm thử (20%)

`pytest -q` chạy từ thư mục gốc, không cần mạng và không cần `data/`. Dữ liệu mẫu trong `tests/du_lieu_mau/`, mỗi tệp dưới 100 KB: ba thư mục `va_cham/`, `phuong_tien/`, `nguoi/` mỗi thư mục 2 trang CSV nhỏ (khoảng 20 vụ, 40 xe, 50 người) chứa đủ bốn loại khuyết tật, và `dap_so_tinh_tay.json`. Tên hàm kiểm thử theo khuôn `test_<tên hàm>_<tình huống>`.

| Tệp | Hàm kiểm thử | Người viết |
|---|---|---|
| `test_nap.py` | `test_nap_du_lieu_noi_du_trang`, `test_nap_du_lieu_doc_ma_dang_chuoi`, `test_nap_du_lieu_thu_muc_khong_ton_tai` (`LoiNguonDuLieu`), `test_tai_du_lieu_dung_khi_trang_cuoi_thieu` (monkeypatch `requests`) | Huy |
| `test_lam_sach.py` | `test_lam_sach_bang_rong` (`BangRongError`), `test_lam_sach_thieu_cot_bat_buoc` (`ThieuCotError`), `test_lam_sach_cot_toan_gia_tri_thieu` (`CotToanGiaTriThieuError`, cho cột bắt buộc như `crash_date`, không cho `age`), `test_lam_sach_khong_sua_dau_vao`, `test_lam_sach_goi_hai_lan_bang_nhau`, `test_lam_sach_xe_trung_khoa_giu_dong_co_nguoi`, `test_lam_sach_giu_hanh_khach_giong_nhau`, `test_thong_ke_lam_sach_khop_so_tinh_tay` (**bất biến**), `test_ghep_khong_nhan_dong`, `test_ghep_khoa_trung` (`KhoaTrungError`) | Tiến |
| `test_phan_tich.py` | `test_tong_hop_theo_nhom_va_anh_sang`, `test_tong_hop_cot_khong_ton_tai` (`ThieuCotError`), `test_tra_loi_cau_hoi_khop_so_tinh_tay`, `test_tra_loi_cau_hoi_loai_anh_sang_khong_ro`, `test_tra_loi_cau_hoi_o_duoi_nguong` | Khiêm |
| `test_bieu_do.py` | `test_ve_bieu_do_tao_du_tep_png`, `test_ve_bieu_do_bang_rong` (`BangRongError`), `test_ve_bieu_do_chi_ghi_vao_thu_muc_ra` (`tmp_path`, backend `Agg`) | Khang |

Tổng cộng 22 hàm, mỗi hàm công khai có ít nhất 2 ca, đủ 3 ca biên bắt buộc và 1 kiểm thử bất biến.

**Phần dùng chung của kiểm thử:**

| Việc | Nội dung | Người làm | Hạn |
|---|---|---|---|
| `tests/conftest.py` | Hook `pytest_configure` thêm `src/` vào `sys.path` (đường dẫn tính bằng `pathlib`); các fixture dùng chung như `cau_hinh_mau`, `thu_muc_mau` | Tiến | Đầu tuần 12, trước khi ai viết kiểm thử |
| CSV mẫu `tests/du_lieu_mau/{va_cham,phuong_tien,nguoi}/` | Trích từ dữ liệu thật, mỗi bảng 2 trang, khoảng 20 vụ, 40 xe, 50 người, khớp khoá với nhau. Cố ý chứa đủ bốn loại khuyết tật: tuổi thiếu, `UNKNOWN`, xe trùng khoá (có dòng rỗng và dòng có người tham chiếu), `vehicle_year = 9999`, `posted_speed_limit = 0`, toạ độ (0, 0), `age = 0` của người lái, `sex = X`, `CHGO`, hai hành khách giống nhau trừ `person_id` | Huy (Tiến và Khiêm duyệt danh sách ca cần có) | Tuần 12 |
| `tests/du_lieu_mau/dap_so_tinh_tay.json` | Số đếm tay trên bộ mẫu: bốn khoá thống kê làm sạch của từng bảng, số dòng sau ghép, số dòng không khớp, `so_nguoi`/`so_ksi` từng ô của `bang_ksi` và các số trong khoá `ket_qua` | Khiêm (Tiến đếm phần làm sạch và ghép) | Tuần 12, trước khi viết `test_thong_ke_lam_sach_khop_so_tinh_tay` |

## 10. Phân công nhóm 4 người

| Thành viên | Mã và lớp phụ trách | Tài liệu và đầu ra cần bàn giao | Chuẩn bị vấn đáp |
|---|---|---|---|
| **Huy** | `nap.py`, `lop_co_so.py`, `cau_hinh.py`, `cau_hinh.yaml`, `requirements.txt`. Các lớp `NguonDuLieu` và ba lớp con, `BoTaiDuLieu`, `CauHinh`, nhóm ngoại lệ | Lược đồ ①, CSV mẫu trong `tests/du_lieu_mau/`, `CACH_LAY_DU_LIEU.md`, notebook khảo sát, `test_nap.py`, phần dữ liệu và nguồn trong báo cáo, **bản đăng ký đề tài mới** | Phân trang `$limit`/`$offset` và cách biết trang cuối, bộ đệm, vì sao đọc mọi cột dạng chuỗi, vì sao ba bảng cùng trang vẫn là "hai nguồn" |
| **Tiến** | `lam_sach.py`. Các lớp `BoLamSach` và ba lớp con, `BoThongKeLamSach`, `BoGhepNguon`; hàm `lam_sach`, `thong_ke_lam_sach` | Lược đồ ②, bảng quy tắc mục 4, `tu_dien_du_lieu.md`, `test_lam_sach.py`, `tests/conftest.py`, phần làm sạch trong báo cáo, sơ đồ lớp tổng hợp | Vì sao phép ghép không nhân dòng, quy tắc chọn dòng trong nhóm xe trùng khoá, vì sao hành khách giống nhau không phải bản trùng, vì sao `UNKNOWN` là thiếu |
| **Khiêm** | `phan_tich.py`. Các lớp `BoPhanNhom`, `BoPhanTich`; hàm `tong_hop`, `tra_loi_cau_hoi` | Lược đồ ③, bảng `ket_qua/bang/`, khoá `ket_qua`, `test_phan_tich.py`, `dap_so_tinh_tay.json`, phần kết quả và giới hạn, đối chiếu số liệu JSON–báo cáo–slide | Định nghĩa KSI và mẫu số, vì sao loại ánh sáng không rõ, vì sao không kết luận nhân quả về đời xe, ngưỡng ô tối thiểu |
| **Khang** | `bieu_do.py`, `chay.py`, `__init__.py`, `.gitignore`. Các lớp `BieuDo` và ba lớp con, `BoVeBieuDo`; hàm `ve_bieu_do` | Các hình mục 8, `test_bieu_do.py`, `README.md` đủ 8 mục (kèm đoạn miễn trừ của Chicago), `SLIDE.pdf`, kiểm tra 5 chế độ chạy và gói nộp, chạy demo | Lý do chọn loại biểu đồ, cách `chay.py` bắt lỗi và trả mã thoát, cách tái tạo kết quả từ thư mục trống |

Phối hợp và Git giữ như `QUY_TAC_GIT.md`. Ví dụ tên nhánh mới: `huy/tai-api-phan-trang`, `tien/lam-sach-phuong-tien`, `khiem/phan-nhom-anh-sang`, `khang/chay-tat-ca`.

## 11. Mốc bàn giao

Hạn chi tiết từng người ở `TIMELINE.md`. Mục tiêu hoàn thành toàn bộ trước CN 13/12, dư một tuần trước hạn nộp dự kiến 20/12.

| Mốc | Việc cần hoàn thành |
|---|---|
| **Tuần 11** (đến 29/11) | Chốt câu hỏi, ba bảng, bảng bằng chứng 3.11, danh sách lớp và phân công. Nộp `DANG_KY_DE_TAI.md` một trang để giảng viên duyệt. Tạo kho Git. |
| **Tuần 12** (30/11–06/12) | Khung lớp của cả nhóm, `conftest.py`. Họp 01/12 chốt lược đồ ②, giá trị gác, miền hợp lệ. Huy: `cau_hinh.yaml`, `BoTaiDuLieu` tải đủ ba bảng, `nap_du_lieu` đọc được, notebook xe trùng khoá, CSV mẫu. Tiến: bảng ánh xạ CHICAGO, thân `lam_sach.py`. Khiêm: `dap_so_tinh_tay.json`. Khang: khung `chay.py`, `README.md`. |
| **Tuần 13** (07–13/12) | Tiến: `chon_dong_giu`, `test_lam_sach.py`, từ điển dữ liệu. Khiêm: `phan_tich.py`. Khang: `bieu_do.py`, `chay.py` đủ 5 giai đoạn. Kiểm tra: (1) chạy từ thư mục chưa có dữ liệu, có mạng; (2) tắt mạng chạy lại, dưới 5 phút; (3) xoá `interim/`, `processed/`, `ket_qua/` rồi chạy lại; (4) chạy hai lần, kết quả trùng từng số; (5) `data/raw/` không đổi theo SHA-256. Ghép báo cáo, slide; đối chiếu số liệu báo cáo–slide–JSON; đóng gói. |
| **Tuần 14** (14–20/12) | Dự phòng, tập thuyết trình, nộp trước hạn. |
| **Tuần 15** | Thuyết trình 10 phút: Huy trang 1–3 (câu hỏi, dữ liệu); Tiến trang 4–6 (khuyết tật, sơ đồ lớp, kế thừa); Khang trang 7–9 (biểu đồ); Khiêm trang 10–11 (trả lời, giới hạn). Khang chạy demo. |

## 12. Giới hạn dự kiến (đưa vào báo cáo mục 7 và slide 11)

- Chỉ gồm vụ do Cảnh sát Chicago tiếp nhận trong địa giới thành phố; vụ trên cao tốc liên bang không có. Gần một nửa vụ là báo cáo tại bàn do người dân tự khai, thường là vụ nhẹ.
- Mức thương tật do cảnh sát ghi tại thời điểm báo cáo, không phải chẩn đoán y tế.
- Số ca KSI ở mỗi ô chỉ vài chục đến vài trăm, nên chênh lệch nhỏ có thể do ngẫu nhiên; báo cáo luôn kèm tử số và mẫu số.
- Đời xe đi cùng nhiều yếu tố khác (tuổi tài xế, loại xe, khu vực), nên tỷ số xe cũ/xe mới chỉ là liên hệ mô tả.
- Khoảng 28% người thiếu tuổi và 14% người trên xe thiếu năm xe (32.738/240.735); người thiếu được báo cáo, không điền giá trị.
- Dữ liệu trên cổng được sửa sau; kết quả gắn với ảnh chụp ngày tải ghi trong `CACH_LAY_DU_LIEU.md`.

## 13. Đóng gói

- Khang kiểm tra đủ danh mục Phụ lục A của đề.
- `BAO_CAO.pdf` 8–12 trang nội dung, `SLIDE.pdf` 10–12 trang kể cả bìa. Bìa có họ tên, MSSV và phần trình bày của từng người.
- Bản nộp có `ket_qua/` của lần chạy cuối và `DUONG_DAN_KHO.txt`; dữ liệu tải về được thay bằng `CACH_LAY_DU_LIEU.md`.
- Không nộp `.venv/`, `__pycache__/`, tệp tạm.

Tham chiếu: [Đề bài cuối kỳ](DoAn_CuoiKy.pdf), mục 1.2, 3.10, 3.11, 4–9 và Phụ lục A · [Phụ lục Hai nguồn dữ liệu](PhuLuc_Hai_Nguon_Du_Lieu.docx).
