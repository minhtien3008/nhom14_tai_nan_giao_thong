"""Doc cau_hinh.yaml va kiem tra gia tri cau hinh."""

from pathlib import Path
from typing import Any
from .lop_co_so import LoiCauHinh

DUONG_DAN_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"


class CauHinh:
    """Doc tep cau_hinh.yaml, kiem tra tinh hop le va cung cap tham so cau hinh."""

    def __init__(self, du_lieu: dict[str, Any], duong_dan: Path | None = None) -> None:
        """Luu tu dien cau hinh va kiem tra cac khoa bat buoc.

        Tham so:
            du_lieu: noi dung cau hinh da doc tu tep YAML.
            duong_dan: duong dan tep cau hinh nguon (neu co).

        Ngoai le:
            LoiCauHinh: khi du_lieu khong phai dict hoac thieu/sai gia tri cau hinh.
        """
        raise NotImplementedError

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Doc tep YAML tu duong dan cho truoc va khoi tao doi tuong CauHinh.

        Tham so:
            duong_dan: duong dan toi tep cau_hinh.yaml.

        Ngoai le:
            LoiCauHinh: khi tep khong ton tai, khong doc duoc hoac sai cu phap YAML.
        """
        raise NotImplementedError

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Doc tep cau_hinh.yaml mac dinh o thu muc goc cua du an."""
        raise NotImplementedError

    def _kiem_tra(self) -> None:
        """Kiem tra su ton tai va mien gia tri cua cac khoa bat buoc trong cau hinh.

        Ngoai le:
            LoiCauHinh: khi thieu khoa bat buoc hoac gia tri nam ngoai mien hop le.
        """
        raise NotImplementedError

    def __getitem__(self, khoa: str) -> Any:
        """Truy cap gia tri cau hinh theo cu phap cau_hinh[khoa].

        Ngoai le:
            LoiCauHinh: khi khoa khong ton tai trong cau hinh.
        """
        raise NotImplementedError

    def __contains__(self, khoa: object) -> bool:
        """Kiem tra mot khoa co ton tai trong cau hinh hay khong."""
        raise NotImplementedError

    def lay(self, khoa: str, mac_dinh: Any = None) -> Any:
        """Lay gia tri cua khoa neu co, nguoc lai tra ve gia tri mac dinh."""
        raise NotImplementedError
