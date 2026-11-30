"""Khung lop lam sach, thong ke khuyet tat va ghep ba bang tai nan."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class BoLamSach(ABC):
    """Khuon lam sach chung cho mot bang du lieu theo cau hinh."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh cot bat buoc, kieu du lieu va quy tac lam sach.

        Tham so:
            cau_hinh: cau hinh chung doc tu cau_hinh.yaml.
        """
        raise NotImplementedError

    @staticmethod
    def nhan_dien_bang(df: pd.DataFrame) -> str:
        """Nhan dien loai bang theo cot khoa.

        Tham so:
            df: bang tho sau khi nap.

        Tra ve:
            "nguoi" neu co `person_id`, "phuong_tien" neu co `crash_unit_id`,
            "va_cham" neu chi co `crash_record_id`.

        Ngoai le:
            ThieuCotError: khi df khong co cot khoa nao trong ba cot tren.
        """
        raise NotImplementedError

    @classmethod
    def cho_bang(cls, df: pd.DataFrame, cau_hinh: "CauHinh") -> "BoLamSach":
        """Tao bo lam sach phu hop voi loai bang.

        Tham so:
            df: bang tho can lam sach.
            cau_hinh: cau hinh chung.

        Tra ve:
            Doi tuong BoLamSachNguoi, BoLamSachPhuongTien hoac BoLamSachVaCham.
            Bo phuong tien tao o day khong biet xe nao co nguoi tham chieu.

        Ngoai le:
            ThieuCotError: khi df khong co cot khoa de nhan dien loai bang.
        """
        raise NotImplementedError

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach mot bang tren ban sao, khong sua bang dau vao.

        Tham so:
            df: bang tho theo luoc do sau nap.

        Tra ve:
            Bang moi da kiem tra, chuan hoa chung va ap dung quy tac rieng.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi thieu cot bat buoc.
            CotToanGiaTriThieuError: khi mot cot bat buoc toan gia tri thieu.
        """
        raise NotImplementedError

    def _kiem_tra_bang(self, df: pd.DataFrame) -> None:
        """Bao loi khi bang rong, thieu cot bat buoc hoac cot bat buoc toan NA."""
        raise NotImplementedError

    def _chuan_hoa_chung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi gia tri gac thanh NA, bo khoang trang va viet hoa danh muc."""
        raise NotImplementedError

    @abstractmethod
    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ap dung quy tac rieng cua tung loai bang va tra ve bang sach."""
        raise NotImplementedError


class BoLamSachVaCham(BoLamSach):
    """Lam sach ngay gio, toc do va toa do cua bang va cham."""

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi ngay gio, lay gio; dat toc do va toa do khong hop le thanh NA."""
        raise NotImplementedError


class BoLamSachPhuongTien(BoLamSach):
    """Lam sach nam xe va bo phuong tien trung khoa (crash_record_id, unit_no)."""

    def __init__(
        self, cau_hinh: "CauHinh", ma_xe_co_nguoi: set[str] | None = None
    ) -> None:
        """Luu cau hinh va tap ma xe dang co nguoi tham chieu.

        Tham so:
            cau_hinh: cau hinh chung.
            ma_xe_co_nguoi: cac `vehicle_id` xuat hien trong bang nguoi. None khi
                lam sach rieng bang xe; luc do chi bo dong rong va giu
                `crash_unit_id` lon nhat.
        """
        raise NotImplementedError

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dat nam xe ngoai mien thanh NA, bo xe trung khoa va luu cac nhom trung."""
        raise NotImplementedError

    @property
    def nhom_trung(self) -> pd.DataFrame:
        """Cac dong thuoc nhom xe trung khoa, kem cot cho biet dong nao duoc giu.

        Tra ve:
            Bang de chay.py ghi ra `b0_xe_trung_khoa.csv`; rong neu chua lam sach.
        """
        raise NotImplementedError

    @staticmethod
    def chon_dong_giu(nhom: pd.DataFrame, ma_xe_co_nguoi: set[str]) -> pd.Series:
        """Chon dong giu lai trong mot nhom xe trung khoa.

        Tham so:
            nhom: cac dong cung (crash_record_id, unit_no), co it nhat hai dong.
            ma_xe_co_nguoi: cac `vehicle_id` dang co nguoi tham chieu; tap rong
                neu khong biet.

        Tra ve:
            Dong duoc giu: bo dong rong, uu tien dong co nguoi tham chieu,
            con hoa thi lay `crash_unit_id` lon nhat.
        """
        raise NotImplementedError


class BoLamSachNguoi(BoLamSach):
    """Lam sach tuoi, thanh pho va muc thuong tich; giu nguyen so nguoi."""

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly tuoi sai, chuan hoa thanh pho va gan la_ksi; khong loai nguoi."""
        raise NotImplementedError


class BoThongKeLamSach:
    """Thong ke bon loai khuyet tat tu bang truoc va sau lam sach."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh cot xu ly, gia tri gac va mien gia tri hop le.

        Tham so:
            cau_hinh: cau hinh chung.
        """
        raise NotImplementedError

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Dem khuyet tat da xu ly, chon cot theo BoLamSach.nhan_dien_bang(truoc).

        Tham so:
            truoc: bang tho truoc khi lam sach.
            sau: bang sau khi lam sach.

        Tra ve:
            Dict co dung bon khoa: `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`,
            `danh_muc_chuan_hoa`.

        Ngoai le:
            ThieuCotError: khi truoc thieu cot khoa de nhan dien bang.
        """
        raise NotImplementedError


class BoGhepNguon:
    """Ghep nguoi voi va cham va phuong tien, bao dam khong nhan dong."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh khoa ghep va bang doi ten cot dau ra.

        Tham so:
            cau_hinh: cau hinh chung.
        """
        raise NotImplementedError

    def _kiem_tra_khoa(self, df: pd.DataFrame, cot_khoa: str) -> None:
        """Kiem tra cot khoa ton tai va bao KhoaTrungError neu khoa bi trung."""
        raise NotImplementedError

    def ghep(
        self, va_cham: pd.DataFrame, phuong_tien: pd.DataFrame, nguoi: pd.DataFrame
    ) -> pd.DataFrame:
        """Ghep nguoi voi vu va xe thanh bang muc nguoi.

        Tham so:
            va_cham: bang vu da lam sach.
            phuong_tien: bang xe da lam sach va bo trung khoa.
            nguoi: bang nguoi da lam sach.

        Tra ve:
            Bang `nguoi_ghep` theo luoc do 2, so dong bang so dong cua `nguoi`.

        Ngoai le:
            ThieuCotError: khi thieu cot khoa ghep.
            KhoaTrungError: khi `crash_record_id` cua vu hoac `vehicle_id` cua xe
                bi trung.
        """
        raise NotImplementedError

    @property
    def bang_khong_khop(self) -> pd.DataFrame:
        """Cac nguoi khong khop vu hoac xe, kem cot `ly_do`.

        Tra ve:
            Bang de chay.py ghi ra `b0_dong_khong_khop.csv`; rong neu chua ghep.
        """
        raise NotImplementedError

    @property
    def so_dong_khong_khop(self) -> dict[str, int]:
        """So nguoi khong khop theo ly do.

        Tra ve:
            Dict tu `ly_do` sang so nguoi, tach rieng nguoi khong co `vehicle_id`
            (di bo, xe dap: hop le) voi nguoi co ma xe nhung khong tim thay xe.
        """
        raise NotImplementedError


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach mot bang tai nan, tu nhan dien loai bang theo cot khoa.

    Tham so:
        df: mot trong ba bang tho sau khi nap.

    Tra ve:
        Bang moi da lam sach; df dau vao khong bi sua.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi thieu cot bat buoc.
        CotToanGiaTriThieuError: khi mot cot bat buoc toan gia tri thieu.
    """
    raise NotImplementedError


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem cac khuyet tat da xu ly giua bang truoc va sau lam sach.

    Tham so:
        truoc: bang tho truoc khi lam sach.
        sau: bang ket qua cua lam_sach(truoc).

    Tra ve:
        Dict co bon khoa `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`,
        `danh_muc_chuan_hoa`.

    Ngoai le:
        ThieuCotError: khi truoc thieu cot khoa de nhan dien bang.
    """
    raise NotImplementedError
