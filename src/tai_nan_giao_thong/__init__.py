"""Goi phan tich tai nan giao thong Chicago 2024 (vu va cham, phuong tien, nguoi)."""
"""Khung giao dien cong khai cua goi tai_nan_giao_thong ."""

from pathlib import Path

import pandas as pd

__all__ = [
    "nap_du_lieu",
    "lam_sach",
    "thong_ke_lam_sach",
    "tong_hop",
    "tra_loi_cau_hoi",
    "ve_bieu_do",
]


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap du lieu tho cua mot bang tu thu muc trang CSV, khong ghi tep."""
    raise NotImplementedError


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach mot bang tho tren ban sao, khong sua df va khong ghi tep."""
    raise NotImplementedError


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem bon loai khuyet tat da xu ly tu hai bang truoc va sau lam sach."""
    raise NotImplementedError


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so nguoi, so KSI va ty le KSI theo cac cot duoc chi dinh."""
    raise NotImplementedError


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac chi so tra loi cau hoi phan tich cho khoa ket_qua."""
    raise NotImplementedError


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do KSI mac dinh va luu tep PNG vao thu_muc_ra."""
    raise NotImplementedError
