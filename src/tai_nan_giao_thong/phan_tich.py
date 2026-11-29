"""Lop va ham tong hop, tra loi cau hoi phan tich."""

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import ThieuCotError


class BoPhanNhom:
    """Sinh nhom_nguoi, nhom_anh_sang, nhom_doi_xe theo anh xa cau hinh."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.cau_hinh = cau_hinh

    def phan_nhom(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tra ve ban sao df da gan them cac cot nhom_nguoi, nhom_anh_sang, nhom_doi_xe."""
        raise NotImplementedError


class BoPhanTich:
    """Tong hop theo cot chi dinh va tinh cac con so tra loi cau hoi."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        self.cau_hinh = cau_hinh
        self.bo_phan_nhom = BoPhanNhom(cau_hinh)

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so_nguoi, so_ksi, ty_le_ksi_pct theo danh sach cot `theo`."""
        raise NotImplementedError

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict:
        """Tinh cac chi so trong khoa `ket_qua` cua tom_tat.json."""
        raise NotImplementedError


def tong_hop(
    df: pd.DataFrame, theo: list[str], cau_hinh: CauHinh | None = None
) -> pd.DataFrame:
    """Ham cong khai tong hop bang nguoi_ghep theo cac cot chi dinh."""
    ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
    return BoPhanTich(ch).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame, cau_hinh: CauHinh | None = None) -> dict:
    """Ham cong khai tinh cac con so tra loi cau hoi phan tich."""
    ch = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
    return BoPhanTich(ch).tra_loi_cau_hoi(df)
