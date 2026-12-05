"""Khung lop lam sach, thong ke khuyet tat va ghep ba bang tai nan."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

import pandas as pd

from .lop_co_so import (
    BangRongError,
    CotToanGiaTriThieuError,
    KhoaTrungError,
    ThieuCotError,
)

if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class BoLamSach(ABC):
    """Khuon lam sach chung cho mot bang du lieu theo cau hinh."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh cot bat buoc, kieu du lieu va quy tac lam sach.

        Tham so:
            cau_hinh: cau hinh chung doc tu cau_hinh.yaml.
        """

        self.cau_hinh = cau_hinh
        self.cot_bat_buoc = cau_hinh["cot_bat_buoc"]

        quy_tac = cau_hinh["lam_sach"]
        self.gia_tri_gac = quy_tac["gia_tri_gac"]
        self.mien_hop_le = quy_tac["mien_hop_le"]

    @staticmethod
    def _chuan_hoa_chuoi(cot: pd.Series) -> pd.Series:
        """Bo khoang trang, viet hoa va doi chuoi rong thanh NA."""
        return cot.astype("string").str.strip().str.upper().replace("", pd.NA)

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
        if "person_id" in df:
            return "nguoi"
        elif "crash_unit_id" in df:
            return "phuong_tien"
        elif "crash_record_id" in df:
            return "va_cham"
        else:
            raise ThieuCotError("df khong co cot khoa nao trong ba cot tren")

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

        bang = cls.nhan_dien_bang(df)

        if bang == "nguoi":
            return BoLamSachNguoi(cau_hinh)
        elif bang == "phuong_tien":
            return BoLamSachPhuongTien(cau_hinh)
        elif bang == "va_cham":
            return BoLamSachVaCham(cau_hinh)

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

        df_copy = df.copy()

        self._kiem_tra_bang(df_copy)

        bang_da_chuan_hoa = self._chuan_hoa_chung(df_copy)

        self._kiem_tra_bang_toan_thieu(bang_da_chuan_hoa)

        bang_da_lam_sach_rieng = self._lam_sach_rieng(bang_da_chuan_hoa)

        self._kiem_tra_bang_toan_thieu(bang_da_lam_sach_rieng)

        return bang_da_lam_sach_rieng

    def _kiem_tra_bang(self, df: pd.DataFrame) -> None:
        """Bao loi khi bang rong, thieu cot bat buoc."""

        if df.empty:
            raise BangRongError("df khong co dong nao")

        ten_bang = self.nhan_dien_bang(df)
        ds_cot = self.cot_bat_buoc[ten_bang]
        cot_thieu = [cot for cot in ds_cot if cot not in df.columns]

        if cot_thieu:
            raise ThieuCotError(f"Bang {ten_bang} thieu cot bat buoc: {', '.join(cot_thieu)}")
        

    def _kiem_tra_bang_toan_thieu(self, df: pd.DataFrame) -> None:
        """Bao loi khi cot bat buoc toan NA."""

        ten_bang = self.nhan_dien_bang(df)
        ds_cot = self.cot_bat_buoc[ten_bang]

        for cot in ds_cot:
            if df[cot].isna().all():
                raise CotToanGiaTriThieuError(f"cot {cot} toan gia tri thieu")


    def _chuan_hoa_chung(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi gia tri gac thanh NA, bo khoang trang va viet hoa danh muc."""

        ten_bang = self.nhan_dien_bang(df)

        cac_cot = self.cau_hinh["lam_sach"]["cot_danh_muc"][ten_bang]

        for cot in cac_cot:
            if cot in df.columns:
                df[cot] = self._chuan_hoa_chuoi(df[cot])

        for cot, cac_gia_tri in self.gia_tri_gac[ten_bang].items():
            if cot in df.columns:
                gia_tri_chuan = self._chuan_hoa_chuoi(df[cot])
                la_gia_tri_gac = gia_tri_chuan.isin(cac_gia_tri)
                df.loc[la_gia_tri_gac, cot] = pd.NA

        return df

    @abstractmethod
    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ap dung quy tac rieng cua tung loai bang va tra ve bang sach."""
        ...


class BoLamSachVaCham(BoLamSach):
    """Lam sach ngay gio, toc do va toa do cua bang va cham."""

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Doi ngay gio, lay gio; dat toc do va toa do khong hop le thanh NA."""

        df["crash_date"] = pd.to_datetime(df["crash_date"], format="ISO8601", errors="coerce")

        df["crash_hour"] = df["crash_hour"].astype(int, errors="coerce")
        df["crash_hour"] = df.loc[df["crash_hour"].between(self.mien_hop_le["gio_min"], self.mien_hop_le["gio_max"]), "crash_hour"]

        df["post_speed_limit"] = df["post_speed_limit"].astype(int, errors="coerce")
        toc_do_hop_le = df["post_speed_limit"] % self.mien_hop_le["boi_so_toc_do"] == 0
        df["post_speed_limit"] = df.loc[toc_do_hop_le, "post_speed_limit"]

        df["latitude"] = df["latitude"].astype(float, errors="coerce")
        df["latitude"] = df.loc[df["latitude"].between(self.mien_hop_le["vi_do_min"], self.mien_hop_le["vi_do_max"]), "latitude"]

        df["longitude"] = df["longitude"].astype(float, errors="coerce")
        df["longitude"] = df.loc[df["longitude"].between(self.mien_hop_le["kinh_do_min"], self.mien_hop_le["kinh_do_max"]), "longitude"]

        return df

class BoLamSachPhuongTien(BoLamSach):
    """Lam sach nam xe va bo phuong tien trung khoa (crash_record_id, unit_no)."""

    def __init__(
        self, cau_hinh: "CauHinh", ma_xe_co_nguoi: set[str] | None = None
    ) -> None:
        """Luu cau hinh va tap ma xe dang co nguoi tham chieu.

        Tham so:
            cau_hinh: cau hinh chung.
            ma_xe_co_nguoi: cac `vehicle_id` xuat hien trong bang nguoi.
                None khi chua co thong tin nguoi tham chieu.
        """
        super().__init__(cau_hinh)
        self.ma_xe_co_nguoi = set(ma_xe_co_nguoi) if ma_xe_co_nguoi is not None else set()
        self._nhom_trung = pd.DataFrame()


    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dat nam xe ngoai mien thanh NA, bo xe trung khoa va luu cac nhom trung."""

        df["vehicle_year"] = pd.to_numeric(df["vehicle_year"], errors="coerce")
        nam_xe_hop_le = df["vehicle_year"].between(
            self.mien_hop_le["nam_xe_min"], self.mien_hop_le["nam_xe_max"]
        ) & (df["vehicle_year"] % 1 == 0)
        df.loc[~nam_xe_hop_le.fillna(False), "vehicle_year"] = pd.NA
        df["vehicle_year"] = df["vehicle_year"].astype("Int64")

        # Dung vi tri de chon dung dong ke ca khi chi so dau vao bi trung.
        chi_so_goc = df.index
        df = df.reset_index(drop=True)
        khoa = ["crash_record_id", "unit_no"]
        la_trung = df.duplicated(subset=khoa, keep=False)
        self._nhom_trung = df.loc[la_trung].copy()
        self._nhom_trung["duoc_giu"] = pd.Series(
            pd.NA, index=self._nhom_trung.index, dtype="boolean"
        )

        dong_giu = pd.Series(True, index=df.index)
        for _, nhom in df.loc[la_trung].groupby(khoa, sort=False, dropna=False):
            dong_duoc_giu = self.chon_dong_giu(nhom, self.ma_xe_co_nguoi)
            dong_giu.loc[nhom.index] = False
            dong_giu.loc[dong_duoc_giu.name] = True
            self._nhom_trung.loc[nhom.index, "duoc_giu"] = False
            self._nhom_trung.loc[dong_duoc_giu.name, "duoc_giu"] = True

        df.index = chi_so_goc
        self._nhom_trung.index = chi_so_goc[la_trung.to_numpy()]
        return df.iloc[dong_giu.to_numpy()]

    @property
    def nhom_trung(self) -> pd.DataFrame:
        """Cac dong thuoc nhom xe trung khoa, kem cot cho biet dong nao duoc giu.

        Tra ve:
            Bang de chay.py ghi ra `b0_xe_trung_khoa.csv`; rong neu chua lam sach.
        """

        return self._nhom_trung.copy()

    @staticmethod
    def chon_dong_giu(nhom: pd.DataFrame, ma_xe_co_nguoi: set[str]) -> pd.Series:
        """Chon dong giu lai trong mot nhom xe trung khoa.

        Tham so:
            nhom: cac dong cung (crash_record_id, unit_no), co it nhat hai dong.
            ma_xe_co_nguoi: cac `vehicle_id` dang co nguoi tham chieu; tap rong
                neu khong biet.

        Tra ve:
            Uu tien dong co nguoi tham chieu, sau do bo dong rong neu con
            dong co thong tin. Neu cac ung vien chi khac crash_unit_id thi
            giu dong dau; khong suy ra ma lon hon la ban cap nhat moi hon.

        Ngoai le:
            BangRongError: khi nhom khong co dong nao.
            KhoaTrungError: khi khoa nhom bi thieu, khong the chon mot dong
                ma khong mat ma xe co nguoi tham chieu, hoac cac ung vien
                con mau thuan.
        """
        if nhom.empty:
            raise BangRongError("Nhom xe trung khong co dong nao")

        if nhom[["crash_record_id", "unit_no"]].isna().any().any():
            raise KhoaTrungError("Nhom xe trung co khoa thieu, can duyet truoc khi gop")

        ung_vien = nhom
        if "vehicle_id" in nhom.columns:
            co_nguoi = nhom["vehicle_id"].isin(ma_xe_co_nguoi)
            if co_nguoi.any():
                ung_vien = nhom.loc[co_nguoi]

        cot_thong_tin = [
            cot for cot in ung_vien.columns
            if cot not in ["crash_unit_id", "crash_record_id", "unit_no"]
        ]
        co_thong_tin = ung_vien[cot_thong_tin].notna().any(axis=1)
        if co_thong_tin.any():
            ung_vien = ung_vien.loc[co_thong_tin]

        if len(ung_vien) == 1:
            return ung_vien.iloc[0]

        cot_so_sanh = [cot for cot in ung_vien.columns if cot != "crash_unit_id"]
        if len(ung_vien.drop_duplicates(subset=cot_so_sanh)) == 1:
            return ung_vien.iloc[0]

        ma_vu = nhom.iloc[0]["crash_record_id"]
        so_don_vi = nhom.iloc[0]["unit_no"]
        raise KhoaTrungError(
            f"Nhom xe trung ({ma_vu}, {so_don_vi}) chua chon duoc dong giu; "
            "can duyet thong tin va cac ma xe co nguoi tham chieu"
        )


class BoLamSachNguoi(BoLamSach):
    """Lam sach tuoi, thanh pho va muc thuong tich; giu nguyen so nguoi."""

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly tuoi sai, chuan hoa thanh pho va gan la_ksi; khong loai nguoi."""

        # Xu ly tuoi 
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        df["age"] = df["age"].astype("Int64")

        tuoi_trong_mien_hop_le = df["age"].between(self.mien_hop_le["tuoi_min"], self.mien_hop_le["tuoi_max"])
        tuoi_0_khong_la_driver = df["age"] != 0

        df["age"] = df.loc[tuoi_trong_mien_hop_le & tuoi_0_khong_la_driver, "age"]

        # Xu ly thanh pho
        df["city"] = df["city"].replace(self.cau_hinh["bien_the_thanh_pho"])

        # Muc thuong hop le
        df["la_ksi"] = df["injury_classification"].isin(self.cau_hinh["phan_tich"]["muc_thuong_ksi"]).astype("boolean")
        df.loc[df["injury_classification"].isna(), "la_ksi"] = pd.NA

        return df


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
