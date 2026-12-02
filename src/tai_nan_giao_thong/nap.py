"""Lop va ham nap ba bang tai nan giao thong Chicago tu API Socrata co phan trang."""

from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

from .lop_co_so import NguonDuLieu

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class NguonVaCham(NguonDuLieu):
    """Nguon du lieu bang vu va cham (Crashes)."""

    ten_bang = "va_cham"
    cot_bat_buoc = ("crash_record_id", "crash_date", "lighting_condition")

    def doc(self) -> pd.DataFrame:
        """Doc tat ca trang CSV cua bang vu va cham thanh DataFrame dang chuoi.

        Tra ve:
            DataFrame tho chua cac cot can doc cua bang va cham.

        Ngoai le:
            LoiNguonDuLieu: khi thu muc khong ton tai hoac thieu trang CSV.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        raise NotImplementedError


class NguonPhuongTien(NguonDuLieu):
    """Doc thu muc trang CSV cua bang phuong tien (Vehicles)."""

    ten_bang = "phuong_tien"
    cot_bat_buoc = ("crash_unit_id", "crash_record_id", "unit_no")

    def doc(self) -> pd.DataFrame:
        """Doc tat ca trang CSV cua bang phuong tien thanh DataFrame.

        Tra ve:
            DataFrame tho chua cac cot can doc cua bang phuong tien.

        Ngoai le:
            LoiNguonDuLieu: khi thu muc khong ton tai hoac thieu trang CSV.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        raise NotImplementedError


class NguonNguoi(NguonDuLieu):
    """Doc thu muc trang CSV cua bang nguoi lien quan (People)."""

    ten_bang = "nguoi"
    cot_bat_buoc = (
        "person_id",
        "crash_record_id",
        "person_type",
        "injury_classification",
    )

    def doc(self) -> pd.DataFrame:
        """Doc tat ca trang CSV cua bang nguoi thanh DataFrame dang chuoi.

        Tra ve:
            DataFrame tho chua cac cot can doc cua bang nguoi.

        Ngoai le:
            LoiNguonDuLieu: khi thu muc khong ton tai hoac thieu trang CSV.
            ThieuCotError: khi bang thieu cot bat buoc.
        """
        raise NotImplementedError


class BoTaiDuLieu:
    """Tai tung bang qua API Socrata theo trang $limit/$offset co bo dem."""

    def __init__(self, cau_hinh: "CauHinh | None" = None) -> None:
        """Luu cau hinh URL, ma tap du lieu, tham so phan trang va thu muc luu.

        Tham so:
            cau_hinh: doi tuong CauHinh; neu None thi dung CauHinh.mac_dinh().
        """
        raise NotImplementedError

    @property
    def da_co_du_lieu(self) -> bool:
        """Kiem tra ca ba bang da co san cac trang CSV trong bo dem hay chua."""
        raise NotImplementedError

    def _goi_api(self, url: str, params: dict[str, str | int]) -> str:
        """Goi GET toi API Socrata co thu lai khi gap loi mang hoac loi 5xx.

        Ngoai le:
            LoiNguonDuLieu: khi khong the ket noi hoac het so lan thu lai.
        """
        raise NotImplementedError

    def tai_bang(self, ten_bang: str) -> list[Path]:
        """Tai du moi trang CSV cua mot bang vao data/raw/ neu chua ton tai.

        Tham so:
            ten_bang: ten bang can tai ("va_cham", "phuong_tien", "nguoi").

        Tra ve:
            Danh sach duong dan cac tep trang CSV cua bang.

        Ngoai le:
            LoiNguonDuLieu: khi ten bang khong hop le hoac loi tai du lieu.
        """
        raise NotImplementedError

    def tai_tat_ca(self) -> dict[str, list[Path]]:
        """Tai ca ba bang tai nan giao thong va tra ve duong dan theo ten bang."""
        raise NotImplementedError


def nap_du_lieu(
    duong_dan: str | Path, cau_hinh: "CauHinh | None" = None
) -> pd.DataFrame:
    """Nhan thu muc cua mot bang, chon lop nguon phu hop va doc moi trang CSV.

    Tham so:
        duong_dan: duong dan thu muc chua cac trang CSV cua mot bang.
        cau_hinh: doi tuong CauHinh; neu None thi dung CauHinh.mac_dinh().

    Tra ve:
        DataFrame tho da noi doc tat ca trang CSV, moi cot o dang chuoi.

    Ngoai le:
        LoiNguonDuLieu: khi thu muc khong ton tai hoac khong co tep CSV.
        ThieuCotError: khi khong nhan dien duoc bang hoac thieu cot bat buoc.
    """
    raise NotImplementedError
