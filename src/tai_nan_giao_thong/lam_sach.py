"""Khung lop lam sach, thong ke khuyet tat va ghep ba bang tai nan."""

from abc import ABC, abstractmethod

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    CotToanGiaTriThieuError,
    KhoaTrungError,
    LoiDoAn,
    ThieuCotError,
)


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
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df khong co cot khoa de nhan dien loai bang.
        """

        if len(df) == 0:
            raise BangRongError("df khong co dong nao")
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
            LoiDoAn: khi co nhan muc thuong chua duoc duyet trong cau hinh.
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
        ds_cot = self.cau_hinh["cot_tai"][ten_bang]
        cot_thieu = [cot for cot in ds_cot if cot not in df.columns]

        if cot_thieu:
            raise ThieuCotError(
                f"Bang {ten_bang} thieu cot dau vao: {', '.join(cot_thieu)}"
            )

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

        df["crash_date"] = pd.to_datetime(
            df["crash_date"], format="ISO8601", errors="coerce"
        )

        df["crash_hour"] = pd.to_numeric(df["crash_hour"], errors="coerce")
        gio_hop_le = df["crash_hour"].between(
            self.mien_hop_le["gio_min"], self.mien_hop_le["gio_max"]
        ) & (df["crash_hour"] % 1 == 0)
        df["crash_hour"] = df["crash_hour"].where(gio_hop_le).astype("Int8")

        df["posted_speed_limit"] = pd.to_numeric(
            df["posted_speed_limit"], errors="coerce"
        )
        toc_do_hop_le = (df["posted_speed_limit"] >= 0) & (
            df["posted_speed_limit"] % self.mien_hop_le["boi_so_toc_do"] == 0
        )

        df["posted_speed_limit"] = df["posted_speed_limit"].where(toc_do_hop_le)

        df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
        df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

        vi_do_sai = df["latitude"].notna() & ~df["latitude"].between(
            self.mien_hop_le["vi_do_min"],
            self.mien_hop_le["vi_do_max"],
        )
        kinh_do_sai = df["longitude"].notna() & ~df["longitude"].between(
            self.mien_hop_le["kinh_do_min"],
            self.mien_hop_le["kinh_do_max"],
        )

        df.loc[
            vi_do_sai | kinh_do_sai,
            ["latitude", "longitude"],
        ] = pd.NA

        return df


class BoLamSachPhuongTien(BoLamSach):
    """Lam sach nam xe va xu ly nhom trung khoa (crash_record_id, unit_no)."""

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
        self.ma_xe_co_nguoi = (
            set(ma_xe_co_nguoi) if ma_xe_co_nguoi is not None else set()
        )
        self._nhom_trung = pd.DataFrame(columns=cau_hinh["cot_tai"]["phuong_tien"])
        self._nhom_trung["duoc_giu"] = pd.Series(dtype="boolean")
        self._nhom_trung["ly_do_xu_ly"] = pd.Series(dtype="string")

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang xe va cap nhat bang doi chieu cho lan goi hien tai.

        Tham so:
            df: bang phuong tien tho theo luoc do sau nap.

        Tra ve:
            Bang moi da lam sach va bo cac dong trung da chon duoc dai dien;
            nhom chua chon duoc dai dien thi giu nguyen cac dong.

        Ngoai le:
            KhoaTrungError: khi khoa nhom trung khong hop le hoac bang sach
                con trung vehicle_id. Bang doi chieu rong neu lam sach that bai.
        """

        bang_sach = None
        try:
            bang_sach = super().lam_sach(df)
            return bang_sach
        finally:
            if bang_sach is None:
                self._nhom_trung = self._nhom_trung.iloc[:0].copy()

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dat nam xe ngoai mien thanh NA va luu quyet dinh xu ly nhom trung."""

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
        cot_nguon = self.cau_hinh["cot_tai"]["phuong_tien"]
        nhom_trung = df.loc[la_trung, cot_nguon].copy()
        ly_do_xu_ly = pd.Series(
            "giu_nhom_can_doi_chieu", index=nhom_trung.index, dtype="string"
        )

        dong_giu = pd.Series(True, index=df.index)
        for _, nhom in df.loc[la_trung].groupby(khoa, sort=False, dropna=False):
            dong_duoc_giu = self.chon_dong_giu(nhom, self.ma_xe_co_nguoi)
            if dong_duoc_giu is None:
                continue

            dong_giu.loc[nhom.index] = False
            dong_giu.loc[dong_duoc_giu.name] = True
            ly_do_xu_ly.loc[nhom.index] = "loai_dong_trung"
            ly_do_xu_ly.loc[dong_duoc_giu.name] = "giu_dong_dai_dien"

        nhom_trung["duoc_giu"] = dong_giu.loc[la_trung].astype("boolean")
        nhom_trung["ly_do_xu_ly"] = ly_do_xu_ly
        nhom_trung.index = chi_so_goc[la_trung.to_numpy()]

        df.index = chi_so_goc
        bang_sach = df.iloc[dong_giu.to_numpy()]
        if bang_sach["vehicle_id"].dropna().duplicated().any():
            raise KhoaTrungError("Bang phuong tien sau lam sach bi trung vehicle_id")

        self._nhom_trung = nhom_trung
        return bang_sach

    @property
    def nhom_trung(self) -> pd.DataFrame:
        """Cac dong thuoc nhom xe trung khoa, kem duoc_giu va ly_do_xu_ly.

        Tra ve:
            Bang de chay.py ghi ra `b0_xe_trung_khoa.csv`.
        """

        return self._nhom_trung.copy()

    @staticmethod
    def chon_dong_giu(
        nhom: pd.DataFrame, ma_xe_co_nguoi: set[str]
    ) -> pd.Series | None:
        """Chon dong giu lai trong mot nhom xe trung khoa.

        Tham so:
            nhom: cac dong cung (crash_record_id, unit_no), co it nhat hai dong.
            ma_xe_co_nguoi: cac `vehicle_id` dang co nguoi tham chieu; tap rong
                neu khong biet.

        Tra ve:
            Uu tien dong co nguoi tham chieu, sau do bo dong rong neu con
            dong co thong tin. Neu cac ung vien chi khac crash_unit_id thi
            giu dong dau. Neu cac ung vien khac ma xe hoac thong tin thi
            tra ve None de giu ca nhom doi chieu.

        Ngoai le:
            BangRongError: khi nhom khong co dong nao.
            KhoaTrungError: khi thieu khoa hoac cac dong khong cung khoa nhom.
        """
        if nhom.empty:
            raise BangRongError("Nhom xe trung khong co dong nao")

        khoa = ["crash_record_id", "unit_no"]
        if not set(khoa).issubset(nhom.columns):
            raise KhoaTrungError(
                "Nhom xe trung thieu cot khoa crash_record_id, unit_no"
            )

        khoa_nhom = nhom[khoa]
        if khoa_nhom.isna().any().any():
            raise KhoaTrungError("Nhom xe trung co khoa thieu, can duyet truoc khi gop")
        if len(khoa_nhom.drop_duplicates()) != 1:
            raise KhoaTrungError(
                "Cac dong xe trung khong cung khoa crash_record_id, unit_no"
            )

        ung_vien = nhom
        if "vehicle_id" in nhom.columns:
            co_nguoi = nhom["vehicle_id"].isin(ma_xe_co_nguoi)
            if co_nguoi.any():
                ung_vien = nhom.loc[co_nguoi]

        cot_thong_tin = [
            cot
            for cot in ung_vien.columns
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

        return None


class BoLamSachNguoi(BoLamSach):
    """Lam sach tuoi, thanh pho va muc thuong tich; giu nguyen so nguoi."""

    def _lam_sach_rieng(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly tuoi sai, chuan hoa thanh pho va gan la_ksi; khong loai nguoi."""

        # Xu ly tuoi
        df["age"] = pd.to_numeric(df["age"], errors="coerce")
        tuoi_trong_mien_hop_le = df["age"].between(
            self.mien_hop_le["tuoi_min"], self.mien_hop_le["tuoi_max"]
        ) & (df["age"] % 1 == 0)
        quy_tac = self.cau_hinh["lam_sach"]
        tuoi_0_khong_hop_le = (df["age"] == 0) & df["person_type"].isin(
            quy_tac["tuoi_0_khong_hop_le_voi"]
        )
        tuoi_hop_le = tuoi_trong_mien_hop_le & ~tuoi_0_khong_hop_le
        df["age"] = df["age"].where(tuoi_hop_le).astype("Int64")

        # Xu ly thanh pho
        df["city"] = df["city"].replace(quy_tac["bien_the_thanh_pho"])

        # Muc thuong hop le
        muc_thuong = df["injury_classification"]
        nhan_chua_duyet = muc_thuong.notna() & ~muc_thuong.isin(
            quy_tac["muc_thuong_hop_le"]
        )
        if nhan_chua_duyet.any():
            cac_nhan = sorted(muc_thuong.loc[nhan_chua_duyet].unique())
            raise LoiDoAn(f"Muc thuong chua duoc duyet trong cau hinh: {cac_nhan}")

        df["la_ksi"] = (
            df["injury_classification"]
            .isin(self.cau_hinh["phan_tich"]["muc_thuong_ksi"])
            .astype("boolean")
        )
        df.loc[df["injury_classification"].isna(), "la_ksi"] = pd.NA

        return df


class BoThongKeLamSach:
    """Thong ke bon loai khuyet tat tu bang truoc va sau lam sach."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh cot xu ly, gia tri gac va mien gia tri hop le.

        Tham so:
            cau_hinh: cau hinh chung.
        """

        self.cau_hinh = cau_hinh
        self.cot_xu_li = cau_hinh["cot_tai"]
        self.gia_tri_gac = cau_hinh["lam_sach"]["gia_tri_gac"]
        self.mien_hop_le = cau_hinh["lam_sach"]["mien_hop_le"]
        self.cot_danh_muc = cau_hinh["lam_sach"]["cot_danh_muc"]

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Dem khuyet tat da xu ly, chon cot theo BoLamSach.nhan_dien_bang(truoc).

        Tham so:
            truoc: bang tho truoc khi lam sach.
            sau: bang sau khi lam sach.

        Tra ve:
            Dict co dung bon khoa: `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`,
            `danh_muc_chuan_hoa`.

            Dem o thieu, o sai va thay doi danh muc tren bang truoc, ke ca
            dong xe sau do bi bo trung. So ban ghi trung la so dong da bo.

        Ngoai le:
            ThieuCotError: khi truoc thieu cot khoa hoac cot can thong ke.
        """

        ten_bang = BoLamSach.nhan_dien_bang(truoc)
        cac_cot = self.cot_xu_li[ten_bang]

        cot_thieu = [cot for cot in cac_cot if cot not in truoc.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang {ten_bang} thieu cot can thong ke: {', '.join(cot_thieu)}"
            )

        if ten_bang == "phuong_tien":
            kieu_sai = self._dem_kieu_sai_phuong_tien(truoc)
        elif ten_bang == "nguoi":
            kieu_sai = self._dem_kieu_sai_nguoi(truoc)
        else:
            kieu_sai = self._dem_kieu_sai_va_cham(truoc)

        return {
            "gia_tri_thieu": self._dem_gia_tri_thieu(truoc, ten_bang),
            "ban_ghi_trung": len(truoc) - len(sau),
            "kieu_sai": kieu_sai,
            "danh_muc_chuan_hoa": self._dem_danh_muc_chuan_hoa(truoc, ten_bang),
        }

    def _la_thieu(self, df: pd.DataFrame, ten_bang: str, cot: str) -> pd.Series:
        """Tra mask o thieu hoac mang gia tri gac cua mot cot."""
        cot_chuan = BoLamSach._chuan_hoa_chuoi(df[cot])
        cac_gia_tri_gac = self.gia_tri_gac[ten_bang].get(cot, [])
        return cot_chuan.isna() | cot_chuan.isin(cac_gia_tri_gac)

    def _dem_gia_tri_thieu(self, df: pd.DataFrame, ten_bang: str) -> int:
        """Dem o thieu va gia tri gac trong cac cot duoc xu ly."""
        so_o_thieu = 0
        for cot in self.cot_xu_li[ten_bang]:
            la_thieu = self._la_thieu(df, ten_bang, cot)
            so_o_thieu += int(la_thieu.sum())
        return so_o_thieu

    def _dem_kieu_sai_phuong_tien(self, df: pd.DataFrame) -> int:
        """Dem nam xe khong chuyen duoc, khong nguyen hoac ngoai mien."""
        nam_xe = pd.to_numeric(df["vehicle_year"], errors="coerce")
        trong_mien = nam_xe.between(
            self.mien_hop_le["nam_xe_min"], self.mien_hop_le["nam_xe_max"]
        )
        la_so_nguyen = nam_xe % 1 == 0
        hop_le = trong_mien & la_so_nguyen

        la_thieu = self._la_thieu(df, "phuong_tien", "vehicle_year")
        la_sai = ~la_thieu & ~hop_le.fillna(False)
        return int(la_sai.sum())

    def _dem_kieu_sai_nguoi(self, df: pd.DataFrame) -> int:
        """Dem tuoi sai, gom tuoi 0 theo loai nguoi trong cau hinh."""
        tuoi = pd.to_numeric(df["age"], errors="coerce")
        trong_mien = tuoi.between(
            self.mien_hop_le["tuoi_min"], self.mien_hop_le["tuoi_max"]
        )
        la_so_nguyen = tuoi % 1 == 0
        hop_le = trong_mien & la_so_nguyen

        loai_nguoi = BoLamSach._chuan_hoa_chuoi(df["person_type"])
        loai_khong_nhan_tuoi_0 = self.cau_hinh["lam_sach"]["tuoi_0_khong_hop_le_voi"]
        tuoi_0_sai = (tuoi == 0) & loai_nguoi.isin(loai_khong_nhan_tuoi_0)
        hop_le = hop_le & ~tuoi_0_sai.fillna(False)

        la_thieu = self._la_thieu(df, "nguoi", "age")
        la_sai = ~la_thieu & ~hop_le.fillna(False)
        return int(la_sai.sum())

    def _dem_kieu_sai_va_cham(self, df: pd.DataFrame) -> int:
        """Dem o ngay gio, toc do va toa do sai; khong dem lai o thieu."""
        so_o_sai = 0

        ngay = pd.to_datetime(df["crash_date"], format="ISO8601", errors="coerce")
        la_thieu = self._la_thieu(df, "va_cham", "crash_date")
        ngay_sai = ~la_thieu & ngay.isna()
        so_o_sai += int(ngay_sai.sum())

        gio = pd.to_numeric(df["crash_hour"], errors="coerce")
        gio_hop_le = gio.between(
            self.mien_hop_le["gio_min"], self.mien_hop_le["gio_max"]
        ) & (gio % 1 == 0)
        la_thieu = self._la_thieu(df, "va_cham", "crash_hour")
        gio_sai = ~la_thieu & ~gio_hop_le.fillna(False)
        so_o_sai += int(gio_sai.sum())

        toc_do = pd.to_numeric(df["posted_speed_limit"], errors="coerce")
        toc_do_hop_le = (toc_do >= 0) & (
            toc_do % self.mien_hop_le["boi_so_toc_do"] == 0
        )
        la_thieu = self._la_thieu(df, "va_cham", "posted_speed_limit")
        toc_do_sai = ~la_thieu & ~toc_do_hop_le.fillna(False)
        so_o_sai += int(toc_do_sai.sum())

        for cot in ["latitude", "longitude"]:
            toa_do = pd.to_numeric(df[cot], errors="coerce")
            if cot == "latitude":
                hop_le = toa_do.between(
                    self.mien_hop_le["vi_do_min"], self.mien_hop_le["vi_do_max"]
                )
            else:
                hop_le = toa_do.between(
                    self.mien_hop_le["kinh_do_min"], self.mien_hop_le["kinh_do_max"]
                )

            la_thieu = self._la_thieu(df, "va_cham", cot)
            toa_do_sai = ~la_thieu & ~hop_le.fillna(False)
            so_o_sai += int(toa_do_sai.sum())

        return so_o_sai

    def _dem_danh_muc_chuan_hoa(self, df: pd.DataFrame, ten_bang: str) -> int:
        """Dem o doi sau chuan hoa nhan va anh xa thanh pho tren bang truoc."""
        so_o_doi = 0
        for cot in self.cot_danh_muc[ten_bang]:
            chuoi_goc = df[cot].astype("string")
            chuoi_chuan = BoLamSach._chuan_hoa_chuoi(chuoi_goc)

            if ten_bang == "nguoi" and cot == "city":
                chuoi_chuan = chuoi_chuan.replace(
                    self.cau_hinh["lam_sach"]["bien_the_thanh_pho"]
                )

            la_thieu = self._la_thieu(df, ten_bang, cot)
            da_doi = chuoi_goc != chuoi_chuan
            can_dem = ~la_thieu & chuoi_chuan.notna()
            so_o_doi += int((da_doi & can_dem).fillna(False).sum())

        return so_o_doi


class BoGhepNguon:
    """Ghep nguoi voi va cham va phuong tien, bao dam khong nhan dong."""

    def __init__(self, cau_hinh: "CauHinh") -> None:
        """Luu cau hinh khoa ghep va bang doi ten cot dau ra.

        Tham so:
            cau_hinh: cau hinh chung.
        """

        self.cau_hinh = cau_hinh
        self.doi_ten_cot = cau_hinh["lam_sach"]["doi_ten_cot"]
        self._bang_khong_khop = pd.DataFrame(columns=["ly_do"])

    def _kiem_tra_khoa(self, df: pd.DataFrame, cot_khoa: str) -> None:
        """Kiem tra cot khoa ton tai va bao KhoaTrungError neu khoa bi trung."""

        if cot_khoa not in df.columns:
            raise ThieuCotError(f"Bang thieu cot khoa ghep {cot_khoa}")

        if df[cot_khoa].dropna().duplicated().any():
            raise KhoaTrungError(f"Bang bi trung khoa ghep {cot_khoa}")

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
            KhoaTrungError: khi khoa vu, khoa xe hoac person_id bi trung,
                hoac phep ghep lam thay doi so dong nguoi.
        """

        self._bang_khong_khop = pd.DataFrame(columns=["ly_do"])

        nguoi_chuan = self._chuan_bi_bang(nguoi, "nguoi", "person_id")
        vu_chuan = self._chuan_bi_bang(va_cham, "va_cham", "crash_record_id")
        xe_chuan = self._chuan_bi_bang(phuong_tien, "phuong_tien", "vehicle_id")

        nguoi_ghep = nguoi_chuan.merge(
            vu_chuan,
            how="left",
            on="crash_record_id",
            validate="many_to_one",
            indicator="_khop_vu",
            sort=False,
        )
        nguoi_ghep = nguoi_ghep.merge(
            xe_chuan,
            how="left",
            on="vehicle_id",
            validate="many_to_one",
            indicator="_khop_xe",
            sort=False,
        )
        if len(nguoi_ghep) != len(nguoi):
            raise KhoaTrungError("Ghep bang lam thay doi so dong nguoi")

        ket_qua = self._chuan_hoa_dau_ra(nguoi_ghep)
        self._luu_dong_khong_khop(nguoi_ghep, ket_qua)
        return ket_qua

    def _chuan_bi_bang(
        self, df: pd.DataFrame, ten_bang: str, cot_khoa: str
    ) -> pd.DataFrame:
        """Kiem tra cot, khoa va chon cac cot can ghep."""
        cot_can = self.cau_hinh["lam_sach"]["cot_ghep"][ten_bang]
        cot_thieu = [cot for cot in cot_can if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang {ten_bang} thieu cot can ghep: {', '.join(cot_thieu)}"
            )

        self._kiem_tra_khoa(df, cot_khoa)
        if ten_bang != "nguoi":
            # Khong cho khoa NA ben phai khop voi khoa NA ben nguoi.
            df = df.loc[df[cot_khoa].notna()]
        return df[cot_can]

    def _chuan_hoa_dau_ra(self, nguoi_ghep: pd.DataFrame) -> pd.DataFrame:
        """Chon 17 cot, ep kieu va doi ten theo cau hinh."""
        kieu_cot = self.cau_hinh["lam_sach"]["kieu_cot_dau_ra"]
        ket_qua = nguoi_ghep[list(kieu_cot)].astype(kieu_cot)
        return ket_qua.rename(columns=self.doi_ten_cot)

    def _luu_dong_khong_khop(
        self, nguoi_ghep: pd.DataFrame, ket_qua: pd.DataFrame
    ) -> None:
        """Luu moi nguoi khong khop thanh mot dong cho tung ly do."""
        cac_ly_do = {
            "khong_khop_va_cham": nguoi_ghep["_khop_vu"] == "left_only",
            "khong_co_ma_xe": nguoi_ghep["vehicle_id"].isna(),
            "khong_tim_thay_xe": (
                nguoi_ghep["vehicle_id"].notna()
                & (nguoi_ghep["_khop_xe"] == "left_only")
            ),
        }
        cac_bang_khong_khop = []
        for ly_do, la_khong_khop in cac_ly_do.items():
            bang_loi = ket_qua.loc[la_khong_khop].copy()
            bang_loi["ly_do"] = ly_do
            cac_bang_khong_khop.append(bang_loi)
        self._bang_khong_khop = pd.concat(cac_bang_khong_khop, ignore_index=True)

    @property
    def bang_khong_khop(self) -> pd.DataFrame:
        """Cac nguoi khong khop vu hoac xe, kem cot `ly_do`.

        Tra ve:
            Bang de chay.py ghi ra `b0_dong_khong_khop.csv`; rong neu chua ghep.
            Moi ly do la mot dong; mot nguoi co the xuat hien voi nhieu ly do.
        """
        return self._bang_khong_khop.copy()

    @property
    def so_dong_khong_khop(self) -> dict[str, int]:
        """So nguoi khong khop theo ly do.

        Tra ve:
            Dict tu `ly_do` sang so nguoi, tach rieng nguoi khong co `vehicle_id`
            (di bo, xe dap: hop le) voi nguoi co ma xe nhung khong tim thay xe.
        """
        return self._bang_khong_khop["ly_do"].value_counts().to_dict()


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
        LoiCauHinh: khi khong doc duoc cau hinh mac dinh.
    """
    return BoLamSach.cho_bang(df, CauHinh.mac_dinh()).lam_sach(df)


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
        LoiCauHinh: khi khong doc duoc cau hinh mac dinh.
    """
    return BoThongKeLamSach(CauHinh.mac_dinh()).thong_ke(truoc, sau)
