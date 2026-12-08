"""Lop va ham tong hop, tra loi cau hoi phan tich."""

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDoAn, ThieuCotError


class BoPhanNhom:
    """Sinh nhom_nguoi, nhom_anh_sang, nhom_doi_xe theo anh xa cau hinh."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Luu cau hinh chua cac bang anh xa va moc phan nhom.

        Tham so:
            cau_hinh: doi tuong CauHinh.
        """
        self.cau_hinh = cau_hinh

    def phan_nhom(self, df: pd.DataFrame) -> pd.DataFrame:
        """Gan them cac cot nhom_nguoi, nhom_anh_sang, nhom_doi_xe tren ban sao df.

        Tham so:
            df: bang nguoi_ghep theo luoc do sau lam sach va ghep.

        Tra ve:
            Ban sao DataFrame co them ba cot nhom_nguoi, nhom_anh_sang, nhom_doi_xe.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu cot dau vao can thiet de phan nhom.
        """
        # 1. Kiem tra dau vao.
        if len(df) == 0:
            raise BangRongError("Bang dau vao khong co dong nao.")

        quy_tac = self.cau_hinh["phan_tich"]
        cot_can = quy_tac["cot_bat_buoc_phan_nhom"]
        cot_thieu = [cot for cot in cot_can if cot not in df.columns]

        if cot_thieu:
            raise ThieuCotError(f"Thieu cot de phan nhom: {cot_thieu}")

        # 2. Lam tren ban sao.
        ket_qua = df.copy()

        # 3. Phan nhom nguoi.
        ket_qua["nhom_nguoi"] = (
            ket_qua["loai_nguoi"]
            .astype("string")
            .map(quy_tac["nhom_nguoi"])
            .astype("string")
            .fillna(quy_tac["nhom_nguoi_mac_dinh"])
        )

        # 4. Phan nhom anh sang.
        ket_qua["nhom_anh_sang"] = (
            ket_qua["anh_sang"]
            .astype("string")
            .map(quy_tac["nhom_anh_sang"])
            .astype("string")
            .fillna(quy_tac["nhom_anh_sang_mac_dinh"])
        )

        # 5. Tinh tuoi xe va pham vi ap dung.
        tuoi_xe = self.cau_hinh["nam"] - ket_qua["nam_xe"]

        thuoc_pham_vi = ket_qua["nhom_nguoi"].isin(
            quy_tac["nhom_nguoi_ap_dung_doi_xe"]
        ) & ket_qua["loai_xe"].isin(quy_tac["loai_xe_con"])

        ket_qua["nhom_doi_xe"] = pd.Series(pd.NA, index=ket_qua.index, dtype="string")

        # 6. Gan nhom theo cac khoang tuoi trong YAML.
        for moc in quy_tac["moc_doi_xe"]:
            trong_moc = tuoi_xe.ge(moc["tu"])

            if moc["den"] is not None:
                trong_moc = trong_moc & tuoi_xe.le(moc["den"])

            chon = (thuoc_pham_vi & trong_moc).fillna(False)
            ket_qua.loc[chon, "nhom_doi_xe"] = moc["ten"]

        return ket_qua


class BoPhanTich:
    """Tong hop theo cot chi dinh va tinh cac con so tra loi cau hoi."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Luu cau hinh va tao bo phan nhom dung chung cau hinh do.

        Tham so:
            cau_hinh: doi tuong CauHinh.
        """
        self.cau_hinh = cau_hinh
        self.bo_phan_nhom = BoPhanNhom(cau_hinh)

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so_nguoi, so_ksi, ty_le_ksi_pct theo danh sach cot chi dinh.

        Tham so:
            df: bang nguoi_ghep da lam sach va ghep.
            theo: danh sach ten cot dung de gom nhom.

        Tra ve:
            Bang gom cac cot nhom, so_nguoi, so_ksi, ty_le_ksi_pct
            va du_nguong (True neu so_nguoi >= so_nguoi_toi_thieu).
            so_nguoi chi dem nguoi co la_ksi khac NA.
            Nhom co mau so bang 0 nhan ty le NA.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi thieu cot dau vao hoac cot gom nhom.
            LoiDoAn: khi theo rong hoac chua ten cot trung lap.
        """
        # 1. Kiem tra dau vao.
        if len(df) == 0:
            raise BangRongError("Bang dau vao khong co dong nao.")

        if not theo or len(set(theo)) != len(theo):
            raise LoiDoAn("Danh sach theo phai khong rong va khong trung cot.")

        if "la_ksi" not in df.columns:
            raise ThieuCotError("Thieu cot la_ksi de tong hop.")

        # 2. Tao cac cot nhom tren ban sao.
        bang = self.bo_phan_nhom.phan_nhom(df).reset_index(drop=True)

        cot_thieu = [cot for cot in theo if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(f"Thieu cot gom nhom: {cot_thieu}")

        # 3. Dem nguoi biet muc thuong va so ca KSI.
        ket_qua = (
            bang.groupby(theo, observed=True, dropna=False, sort=True)["la_ksi"]
            .agg(so_nguoi="count", so_ksi="sum")
            .reset_index()
        )

        ket_qua = ket_qua.astype(
            {
                "so_nguoi": "int64",
                "so_ksi": "int64",
            }
        )

        # 4. Tinh ty le, de NA neu mau so bang 0.
        mau_so = ket_qua["so_nguoi"].where(ket_qua["so_nguoi"] > 0)
        ket_qua["ty_le_ksi_pct"] = ket_qua["so_ksi"].div(mau_so).mul(100)

        # 5. Danh dau nguong, giu lai tat ca cac nhom.
        nguong = self.cau_hinh["phan_tich"]["so_nguoi_toi_thieu"]
        ket_qua["du_nguong"] = ket_qua["so_nguoi"].ge(nguong)

        return ket_qua

    @staticmethod
    def _lay_ty_le_du_nguong(
        bang: pd.DataFrame, khoa: str | tuple[str, str]
    ) -> float | None:
        """Tra ty le cua nhom du nguong, hoac None neu khong tinh duoc."""
        if khoa not in bang.index:
            return None

        dong = bang.loc[khoa]
        if not bool(dong["du_nguong"]) or pd.isna(dong["ty_le_ksi_pct"]):
            return None

        return float(dong["ty_le_ksi_pct"])

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh ty le KSI, chenh lech ngay-dem va ty so theo doi xe.

        Tham so:
            df: bang nguoi_ghep da lam sach, la_ksi co kieu boolean.

        Tra ve:
            Tu dien chua cac ty le KSI, chenh lech dem-ngay,
            ty so xe cu/xe moi va so nguoi thieu du lieu.
            Chi so thieu hoac duoi nguong nhan chuoi khong_du_du_lieu.
            Ty so co ty le xe moi bang 0 nhan chuoi khong_xac_dinh.

        Ngoai le:
            BangRongError: khi df khong co dong.
            ThieuCotError: khi df thieu cot dau vao bat buoc.
        """
        quy_tac = self.cau_hinh["phan_tich"]
        bang = self.bo_phan_nhom.phan_nhom(df)

        if "la_ksi" not in bang.columns:
            raise ThieuCotError("Thieu cot la_ksi de tra loi cau hoi.")

        # Tong hop theo nhom nguoi, anh sang va doi xe.
        theo_anh_sang = self.tong_hop(
            bang, ["nhom_nguoi", "nhom_anh_sang"]
        ).set_index(["nhom_nguoi", "nhom_anh_sang"])

        theo_doi_xe = self.tong_hop(
            bang, ["nhom_doi_xe"]
        ).set_index("nhom_doi_xe")

        # Lay ty le KSI cua ba nhom nguoi vao ngay va dem.
        ket_qua: dict[str, object] = {}
        for vai_tro, nhom in quy_tac["nhom_so_sanh"].items():
            for thoi_diem, anh_sang in quy_tac["anh_sang_so_sanh"].items():
                ket_qua[f"ty_le_ksi_{vai_tro}_{thoi_diem}_pct"] = (
                    self._lay_ty_le_du_nguong(theo_anh_sang, (nhom, anh_sang))
                )

        # Chenh lech dem tru ngay, don vi diem phan tram.
        ngay = ket_qua["ty_le_ksi_di_bo_ngay_pct"]
        dem = ket_qua["ty_le_ksi_di_bo_dem_pct"]
        ket_qua["chenh_lech_di_bo_dem_ngay_diem_pct"] = (
            dem - ngay if dem is not None and ngay is not None else None
        )

        moi = self._lay_ty_le_du_nguong(
            theo_doi_xe, quy_tac["doi_xe_so_sanh"]["moi"]
        )
        cu = self._lay_ty_le_du_nguong(
            theo_doi_xe, quy_tac["doi_xe_so_sanh"]["cu"]
        )
        ket_qua["ty_le_ksi_xe_duoi_5_nam_pct"] = moi
        ket_qua["ty_le_ksi_xe_15_nam_tro_len_pct"] = cu

        # Chi tinh ty so khi hai nhom deu co ty le hop le.
        if moi is None or cu is None:
            ty_so = None
        else:
            ty_so = cu / moi if moi > 0 else "khong_xac_dinh"

        ket_qua["ty_so_xe_cu_so_voi_xe_moi"] = ty_so

        # Dem thieu nam xe trong pham vi nguoi tren xe con.
        la_nguoi_tren_xe_con = (
            bang["nhom_nguoi"].isin(quy_tac["nhom_nguoi_ap_dung_doi_xe"])
            & bang["loai_xe"].isin(quy_tac["loai_xe_con"])
        )
        ket_qua["so_nguoi_loai_vi_anh_sang_khong_ro"] = int(
            bang["nhom_anh_sang"].eq(
                quy_tac["nhom_anh_sang_mac_dinh"]
            ).sum()
        )
        ket_qua["so_nguoi_thieu_nam_xe"] = int(
            (la_nguoi_tren_xe_con & bang["nam_xe"].isna()).sum()
        )
        ket_qua["so_nguoi_thieu_muc_thuong"] = int(
            bang["la_ksi"].isna().sum()
        )

        # Chuyen ket qua khong tinh duoc thanh chuoi thong bao.
        return {
            khoa: "khong_du_du_lieu" if gia_tri is None else gia_tri
            for khoa, gia_tri in ket_qua.items()
        }


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so_nguoi, so_ksi, ty_le_ksi_pct theo danh sach cot chi dinh.

    Tham so:
        df: bang nguoi_ghep da lam sach va ghep.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang gom cac cot nhom, so_nguoi, so_ksi, ty_le_ksi_pct
        va du_nguong (True neu so_nguoi >= so_nguoi_toi_thieu).
        so_nguoi chi dem nguoi co la_ksi khac NA.
        Nhom co mau so bang 0 nhan ty le NA.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi thieu cot dau vao hoac cot gom nhom.
        LoiDoAn: khi theo rong hoac chua ten cot trung lap.
    """
    return BoPhanTich(CauHinh.mac_dinh()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh ty le KSI, chenh lech ngay-dem va ty so theo doi xe.

    Tham so:
        df: bang nguoi_ghep da lam sach, la_ksi co kieu boolean.

    Tra ve:
        Tu dien chua cac ty le KSI, chenh lech dem-ngay,
        ty so xe cu/xe moi va so nguoi thieu du lieu.
        Chi so thieu hoac duoi nguong nhan chuoi khong_du_du_lieu.
        Ty so co ty le xe moi bang 0 nhan chuoi khong_xac_dinh.

    Ngoai le:
        BangRongError: khi df khong co dong.
        ThieuCotError: khi df thieu cot dau vao bat buoc.
    """
    return BoPhanTich(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)
