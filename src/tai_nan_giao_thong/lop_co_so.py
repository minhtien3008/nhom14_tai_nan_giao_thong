"""Lop truu tuong va cac lop ngoai le dung chung."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class LoiDoAn(Exception):
    """Lop ngoai le goc cho moi loi chu dong cua chuong trinh."""


class ThieuCotError(LoiDoAn):
    """Thieu cot bat buoc hoac thieu cot khoa de nhan dien va ghep bang."""


class BangRongError(LoiDoAn):
    """Bang dau vao khong co dong nao."""


class CotToanGiaTriThieuError(LoiDoAn):
    """Mot cot bat buoc chua toan gia tri thieu."""


class KhoaTrungError(LoiDoAn):
    """Khoa chinh bi trung khi ghep cac bang."""


class LoiNguonDuLieu(LoiDoAn):
    """Thu muc du lieu khong ton tai, thieu trang CSV hoac loi mang khi tai API."""


class LoiCauHinh(LoiDoAn):
    """Tep cau_hinh.yaml khong doc duoc, thieu khoa hoac gia tri khong hop le."""


class NguonDuLieu(ABC):
    """Giao dien chung doc thu muc trang CSV cua mot bang thanh DataFrame."""

    ten_bang: str = ""
    cot_bat_buoc: tuple[str, ...] = ()
    cot_can_doc: tuple[str, ...] | None = None

    def __init__(self, thu_muc: str | Path, cau_hinh: "CauHinh | None" = None) -> None:
        """Luu duong dan thu muc, cau hinh va khoi tao so dong da doc.

        Tham so:
            thu_muc: duong dan thu muc chua cac trang CSV cua bang.
            cau_hinh: doi tuong CauHinh; neu None thi dung CauHinh.mac_dinh().
        """
        from .cau_hinh import CauHinh

        self.thu_muc = Path(thu_muc)
        self.cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        self._so_dong: int = 0

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc thu muc trang CSV cua bang va tra ve DataFrame.

        Tra ve:
            DataFrame tho chua cac cot can doc cua bang.

        Ngoai le:
            LoiNguonDuLieu: khi thu muc khong ton tai hoac thieu trang CSV.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        raise NotImplementedError

    def _doc_cac_trang_csv(self) -> pd.DataFrame:
        """Kiem tra thu muc, doc cac trang CSV dang chuoi va kiem tra cot bat buoc.

        Tra ve:
            DataFrame da noi doc tat ca trang CSV trong thu muc.

        Ngoai le:
            LoiNguonDuLieu: khi thu muc khong ton tai hoac khong co tep CSV.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        raise NotImplementedError

    def __len__(self) -> int:
        """Tra ve so dong cua bang sau khi doc."""
        raise NotImplementedError

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta nguon du lieu kem duong dan va so dong."""
        raise NotImplementedError
