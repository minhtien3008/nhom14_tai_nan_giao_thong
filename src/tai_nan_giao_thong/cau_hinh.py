"""Doc cau_hinh.yaml va kiem tra gia tri cau hinh."""

from pathlib import Path
from typing import Any

from .lop_co_so import LoiCauHinh

DUONG_DAN_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


class CauHinh:
    """Đọc tệp cau_hinh.yaml, kiểm tra tính hợp lệ và cung cấp tham số cho cấu hình."""

    def __init__(
        self, du_lieu: dict[str, Any], duong_dan: Path | None = None
    ) -> None:
        """Lưu từ điển cấu hình và kiểm tra các khóa bắt buộc.
        Ngoại lệ:
            LoiCauHinh: khi du_lieu không phải dict hoặc thiếu/sai giá trị cấu hình.
        """
        raise NotImplementedError

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Đọc tệp YAML từ đường dẫn cho trước và khởi tạo đối tượng CauHinh.
        Ngoại lệ:
            LoiCauHinh: khi tệp không tồn tại, không đọc được hoặc sai cú pháp YAML.
        """
        raise NotImplementedError

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Đọc tệp cau_hinh.yaml mặc định ở thư mục gốc của dự án."""
        raise NotImplementedError

    def _kiem_tra(self) -> None:
        """Kiểm tra sự tồn tại và miền giá trị của các khóa bắt buộc trong cấu hình.
        Ngoại lệ:
            LoiCauHinh: khi thiếu khóa bắt buộc hoặc giá trị nằm ngoài miền hợp lệ.
        """
        raise NotImplementedError

    def __getitem__(self, khoa: str) -> Any:
        """Truy cập giá trị cấu hình theo cú pháp cau_hinh[khoa].
        Ngoại lệ:
            LoiCauHinh: khi khóa không tồn tại trong cấu hình.
        """
        raise NotImplementedError

    def __contains__(self, khoa: object) -> bool:
        """Kiểm tra một khóa có tồn tại trong cấu hình hay không."""
        raise NotImplementedError

    def lay(self, khoa: str, mac_dinh: Any = None) -> Any:
        """Lấy giá trị của khóa nếu có, ngược lại trả về giá trị mặc định."""
        raise NotImplementedError
