"""Khung lop ve bieu do theo muc 6 va 8 cua PLAN.md."""

from abc import ABC, abstractmethod
from pathlib import Path


class BieuDo(ABC):
    """Giao dien chung cho cac bieu do ve len truc co san."""

    ten_tep: str

    @abstractmethod
    def ve(self, truc, bang_tong_hop) -> None:
        """Ve so lieu tong hop len truc duoc truyen vao."""
        raise NotImplementedError


class BieuDoKsiTheoAnhSang(BieuDo):
    """Bieu do cot so sanh ty le KSI ngay va dem theo nhom nguoi."""

    ten_tep = "h1_ksi_theo_nhom_anh_sang.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Ve cot ngay va dem theo nhom nguoi, ghi so KSI/tong so nguoi."""
        raise NotImplementedError


class BieuDoKsiTheoDoiXe(BieuDo):
    """Bieu do cot ty le KSI theo nhom tuoi xe voi muc tham chieu chung."""

    ten_tep = "h2_ksi_theo_doi_xe.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Ve cot theo nhom tuoi xe va duong tham chieu ty le KSI chung."""
        raise NotImplementedError


class BieuDoKsiTheoGio(BieuDo):
    """Bieu do duong ty le KSI theo gio, kem so nguoi tren truc phu."""

    ten_tep = "h3_ksi_theo_gio.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Ve ty le KSI theo gio va so nguoi tren truc phu."""
        raise NotImplementedError


class BoVeBieuDo:
    """Dieu phoi bo phan tich va danh sach bieu do."""

    def __init__(
        self,
        bo_phan_tich,
        danh_sach_bieu_do: list[BieuDo],
        *,
        dpi: int = 150,
    ) -> None:
        self.bo_phan_tich = bo_phan_tich
        self.danh_sach_bieu_do = list(danh_sach_bieu_do)
        self.dpi = dpi

    def ve(self, nguoi_ghep, thu_muc_ra: str | Path) -> list[Path]:
        """Goi lan luot cac bieu do va luu PNG vao thu muc dau ra."""
        raise NotImplementedError

    
def ve_bieu_do(df, thu_muc_ra: str | Path) -> list[Path]:
    """Nhan DataFrame da ghep va ve ba bieu do mac dinh bang BoVeBieuDo."""
    raise NotImplementedError
