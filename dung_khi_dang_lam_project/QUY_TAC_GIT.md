# Quy tắc dùng Git của nhóm 14

Kho: `https://github.com/minhtien3008/nhom14_tai_nan_giao_thong` · Nhánh chính: `main`

Căn cứ: mục 5.8 của đề ("làm việc trên nhánh rồi gộp về nhánh chính"), tiêu chí 5 (lịch sử Git đều đặn giữa các thành viên) và mục 9 (phần mã đứng tên phải khớp lịch sử Git).

## 1. Cài đặt một lần

- Mỗi người đặt tên và email Git trùng với tài khoản GitHub của mình. Số commit trong `PHAN_CONG.md` được đếm theo tác giả.
  ```
  git config --global user.name  "Ho Ten"
  git config --global user.email "email@example.com"
  ```
- Lần đầu lấy kho: `git clone https://github.com/minhtien3008/nhom14_tai_nan_giao_thong.git`, sau đó tạo `.venv` và chạy `pip install -r requirements.txt`.

## 2. Nhánh

- Không ai commit thẳng lên `main`. Mọi thay đổi vào `main` đều đi qua pull request.
- Chia nhánh **theo việc**, có tên người ở đầu. Mỗi nhánh làm xong một việc thì gộp ngay, không để kéo dài nhiều tuần.

| Thành viên | Ví dụ tên nhánh |
|---|---|
| Huy | `huy/nguon-du-lieu`, `huy/tai-api-phan-trang` |
| Tiến | `tien/lam-sach-co-ban`, `tien/ghep-ba-bang` |
| Khiêm | `khiem/phan-nhom-anh-sang`, `khiem/tra-loi-cau-hoi` |
| Khang | `khang/bieu-do-ksi`, `khang/chay-tat-ca` |

- Luôn tạo nhánh mới từ `main` bản mới nhất:
  ```
  git switch main
  git pull
  git switch -c tien/lam-sach-co-ban
  git push -u origin tien/lam-sach-co-ban
  ```

## 3. Commit

- Mỗi người có **từ 10 commit trở lên**, rải đều trong 4 tuần. Nên commit nhỏ và thường xuyên, không dồn cả tuần vào một commit.
- Thông điệp commit viết không dấu và nói rõ việc đã làm, ví dụ `Them kiem tra cot bat buoc trong BoLamSach`. Các thông điệp như `update`, `fix`, `wip`, `commit lan 3` **không đạt**.
- Chỉ commit mã, tài liệu và dữ liệu mẫu nhỏ trong `tests/du_lieu_mau/`. Không commit `data/`, `ket_qua/`, `.venv/`, `__pycache__/`, vì `.gitignore` đã loại các thư mục này.
- Đã push rồi thì **không viết lại lịch sử**: không dùng `push --force`, `rebase` hay `commit --amend` trên commit đã đẩy lên.
- Commit có dấu thời gian sau hạn nộp không được tính. Không sửa ngày commit.

## 4. Cập nhật `main` vào nhánh đang làm

Khi có người vừa gộp vào `main`:

```
git add ...
git commit -m "..."        # hoặc: git stash
git fetch origin
git merge origin/main      # tương đương: git pull origin main
git push
```

- **Merge ngay** nếu bạn cần code của họ (ví dụ lớp ngoại lệ trong `lop_co_so.py`) hoặc họ đã sửa file dùng chung (mục 6).
- **Có thể để sau** nếu họ chỉ sửa file riêng của họ. Nhưng **bắt buộc merge một lần trước khi mở pull request**.
- Dùng `merge`, không dùng `rebase`, vì nhánh đã push thì rebase sẽ phải `push --force`.

## 5. Xử lý conflict

1. Git đánh dấu đoạn xung đột trong file bằng `<<<<<<<`, `=======`, `>>>>>>>`.
2. Sửa tay để giữ phần đúng, xoá các dấu đánh dấu.
3. Chạy `pytest -q` để chắc chắn mã vẫn chạy.
4. Chạy `git add <file>` rồi `git commit`.

Nếu không chắc nên giữ phần nào, hỏi người viết đoạn code bên kia trước khi sửa.

## 6. Tệp dùng chung

Các tệp dưới đây nhiều người cùng cần. Mỗi tệp có một người giữ; ai cần thêm hoặc sửa gì thì nhắn người giữ, không tự sửa trên nhánh của mình.

| Tệp | Người giữ |
|---|---|
| `src/tai_nan_giao_thong/lop_co_so.py` (lớp trừu tượng, lớp ngoại lệ) | Huy |
| `cau_hinh.yaml`, `requirements.txt` | Huy |
| `src/tai_nan_giao_thong/__init__.py`, `chay.py`, `.gitignore`, `README.md` | Khang |

`lop_co_so.py` cần được gộp vào `main` **trước tiên**, vì mọi mô-đun khác đều dùng.

## 7. Pull request và gộp vào `main`

1. Merge `origin/main` vào nhánh mình (mục 4) và giải quyết hết conflict.
2. `pytest -q` phải qua hết.
3. Mở pull request trên GitHub, nhờ người rà chéo đọc trước khi gộp:
   - Huy ↔ Tiến: phần nạp, làm sạch, khoá ghép.
   - Khiêm ↔ Khang: bảng số, biểu đồ, lệnh chạy.
4. Gộp bằng **"Create a merge commit"**. **Không chọn "Squash and merge"**, vì squash gộp nhiều commit thành một và làm mất số commit của từng người.
5. Gộp xong thì xoá nhánh đó trên GitHub, rồi tạo nhánh mới từ `main` cho việc tiếp theo.

## 8. Trước hạn nộp

- Kiểm tra `PHAN_CONG.md` khớp số commit thực tế: `git shortlog -sne main`.
- Xoá thư mục `dung_khi_dang_lam_project/` (chứa `PLAN.md`, `DANG_KY_DE_TAI.md`, `QUY_TAC_GIT.md`) và các tệp không thuộc cấu trúc mục 4 (`test.py`) bằng một commit riêng.
- Kho trên GitHub phải dưới 50 MB.
