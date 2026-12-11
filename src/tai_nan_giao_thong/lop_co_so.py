"""Lop truu tuong va cac lop ngoai le dung chung."""

import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh

logger = logging.getLogger(__name__)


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
        # 1. Kiem tra thu muc va gom danh sach tep.
        if not self.thu_muc.exists() or not self.thu_muc.is_dir():
            raise LoiNguonDuLieu(
                f"Loi thu muc khong ton tai hoac sai kieu du lieu: {self.thu_muc}"
            )
        danh_sach = sorted(p for p in self.thu_muc.glob("*.csv") if p.is_file())
        if not danh_sach:
            raise LoiNguonDuLieu(f"Loi thu muc khong the kiem tra: {self.thu_muc}")

        # 2. Xac dinh danh sach cot can doc va cot bat buoc tu lop hoac cau hinh.
        if self.cot_can_doc is not None:
            ds_cot_can_doc: tuple[str, ...] | None = tuple(self.cot_can_doc)
        elif "cot_tai" in self.cau_hinh and self.ten_bang in self.cau_hinh["cot_tai"]:
            ds_cot_can_doc = tuple(self.cau_hinh["cot_tai"][self.ten_bang])
        else:
            ds_cot_can_doc = None

        if self.cot_bat_buoc:
            ds_cot_bat_buoc: tuple[str, ...] = tuple(self.cot_bat_buoc)
        elif (
            "cot_bat_buoc" in self.cau_hinh
            and self.ten_bang in self.cau_hinh["cot_bat_buoc"]
        ):
            ds_cot_bat_buoc = tuple(self.cau_hinh["cot_bat_buoc"][self.ten_bang])
        else:
            ds_cot_bat_buoc = ()

        if ds_cot_can_doc is None:
            bo_loc_cot = None
        else:
            tap_cot_can_doc = set(ds_cot_can_doc)

            def kiem_tra_cot(ten_cot: str) -> bool:
                return ten_cot in tap_cot_can_doc

            bo_loc_cot = kiem_tra_cot

        tap_cot_yeu_cau = set(ds_cot_bat_buoc) | (
            set(ds_cot_can_doc) if ds_cot_can_doc is not None else set()
        )

        # 3. Doc tung trang CSV dang chuoi (giu nhan goc "NA"/"N/A") va kiem tra du cot.
        cac_trang: list[pd.DataFrame] = []
        cot_trang_dau: tuple[str, ...] | None = None
        for tep in danh_sach:
            try:
                bang = pd.read_csv(
                    tep,
                    dtype=str,
                    usecols=bo_loc_cot,
                    encoding="utf-8",
                    keep_default_na=False,
                    na_values=[""],
                )
            except (
                OSError,
                UnicodeDecodeError,
                pd.errors.EmptyDataError,
                pd.errors.ParserError,
            ) as loi:
                raise LoiNguonDuLieu(f"Khong doc duoc tep '{tep}': {loi}") from loi

            cot_thieu = tap_cot_yeu_cau - set(bang.columns)
            if cot_thieu:
                raise ThieuCotError(
                    f"Bang '{self.ten_bang}' thieu cac cot {sorted(cot_thieu)} "
                    f"trong tep '{tep}'."
                )

            if ds_cot_can_doc is None:
                if cot_trang_dau is None:
                    cot_trang_dau = tuple(bang.columns)
                elif set(bang.columns) != set(cot_trang_dau):
                    lech = sorted(set(cot_trang_dau) ^ set(bang.columns))
                    raise ThieuCotError(
                        f"Tep '{tep}' lech cau truc cot {lech} so voi trang dau."
                    )

            cac_trang.append(bang)
            logger.info("Da doc %s: %d dong", tep, len(bang))

        bang_tong = pd.concat(cac_trang, ignore_index=True)

        # 4. Xep thu tu cot theo ds_cot_can_doc va cap nhat so dong.
        if ds_cot_can_doc is not None:
            bang_tong = bang_tong[list(ds_cot_can_doc)]
        self._so_dong = len(bang_tong)

        return bang_tong

    def __len__(self) -> int:
        """Tra ve so dong cua bang sau khi doc."""
        return self._so_dong

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta nguon du lieu kem duong dan va so dong."""
        chuoi = (
            f"{type(self).__name__}('{self.thu_muc.as_posix()}', {self._so_dong} dong)"
        )
        return chuoi
