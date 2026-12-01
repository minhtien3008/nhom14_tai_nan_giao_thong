"""Lop va ham tong hop, tra loi cau hoi phan tich."""

import pandas as pd

from .cau_hinh import CauHinh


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
        raise NotImplementedError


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
            Bang moi, moi dong la mot nhom kem so_nguoi, so_ksi, ty_le_ksi_pct
            va co danh dau nhom duoi nguong so_nguoi_toi_thieu.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi mot ten cot trong `theo` hoac cot bat buoc
                khong co trong df.
        """
        raise NotImplementedError

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac chi so tra loi cau hoi cho khoa `ket_qua` cua tom_tat.json.

        Tham so:
            df: bang nguoi_ghep da lam sach va ghep.

        Tra ve:
            Tu dien chua ty le KSI theo nhom nguoi va anh sang, chenh lech diem
            phan tram ngay-dem cua nguoi di bo, ty so KSI giua xe doi cu va xe
            doi moi, cung so nguoi bi loai vi anh sang khong ro hoac thieu nam xe.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu cot bat buoc de tinh chi so.
        """
        raise NotImplementedError


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so_nguoi, so_ksi, ty_le_ksi_pct theo danh sach cot chi dinh.

    Tham so:
        df: bang nguoi_ghep da lam sach va ghep.
        theo: danh sach ten cot dung de gom nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom kem so_nguoi, so_ksi, ty_le_ksi_pct
        va co danh dau nhom duoi nguong so_nguoi_toi_thieu.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi mot ten cot trong `theo` hoac cot bat buoc
            khong co trong df.
    """
    return BoPhanTich(CauHinh.mac_dinh()).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tinh cac chi so tra loi cau hoi cho khoa `ket_qua` cua tom_tat.json.

    Tham so:
        df: bang nguoi_ghep da lam sach va ghep.

    Tra ve:
        Tu dien chua ty le KSI theo nhom nguoi va anh sang, chenh lech diem
        phan tram ngay-dem cua nguoi di bo, ty so KSI giua xe doi cu va xe
        doi moi, cung so nguoi bi loai vi anh sang khong ro hoac thieu nam xe.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc de tinh chi so.
    """
    return BoPhanTich(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)
