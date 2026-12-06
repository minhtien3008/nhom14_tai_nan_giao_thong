"""Lop va ham nap ba bang tai nan giao thong Chicago tu API Socrata co phan trang."""

import csv
import io
import json
from pathlib import Path

import pandas as pd
import requests

from .cau_hinh import BA_BANG, CauHinh
from .lop_co_so import LoiNguonDuLieu, NguonDuLieu, ThieuCotError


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
        self.cot_can_doc = tuple(self.cau_hinh["cot_tai"][self.ten_bang])
        self.cot_bat_buoc = tuple(self.cau_hinh["cot_bat_buoc"][self.ten_bang])
        return self._doc_cac_trang_csv()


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
        self.cot_can_doc = tuple(self.cau_hinh["cot_tai"][self.ten_bang])
        self.cot_bat_buoc = tuple(self.cau_hinh["cot_bat_buoc"][self.ten_bang])
        return self._doc_cac_trang_csv()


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
        self.cot_can_doc = tuple(self.cau_hinh["cot_tai"][self.ten_bang])
        self.cot_bat_buoc = tuple(self.cau_hinh["cot_bat_buoc"][self.ten_bang])
        return self._doc_cac_trang_csv()


class BoTaiDuLieu:
    """Tai ba bang tai nan giao thong tu Google Drive hoac API Socrata co bo dem."""

    TEN_DANH_MUC = "_hoan_tat.json"

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Luu cau hinh URL, ma tap du lieu, tham so phan trang va thu muc luu.

        Tham so:
            cau_hinh: doi tuong CauHinh; neu None thi dung CauHinh.mac_dinh().
        """
        self.cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()
        khoi_api = self.cau_hinh["api"]
        self.url_goc: str = khoi_api["url_goc"].rstrip("/")
        self.kich_thuoc_trang: int = khoi_api["kich_thuoc_trang"]
        self.thoi_gian_cho: int = khoi_api["thoi_gian_cho"]
        self.so_lan_thu_lai: int = khoi_api["so_lan_thu_lai"]
        self.ma_bang: dict[str, str] = dict(khoi_api["ma_bang"])
        self.nam: int = self.cau_hinh["nam"]
        thu_muc = Path(self.cau_hinh["duong_dan"]["thu_muc_tho"])
        if not thu_muc.is_absolute() and self.cau_hinh.duong_dan is not None:
            thu_muc = self.cau_hinh.duong_dan.parent / thu_muc
        self.thu_muc_tho: Path = thu_muc

    @property
    def da_co_du_lieu(self) -> bool:
        """Kiem tra ca ba bang da tai du va co danh muc hoan tat hay chua."""
        return all(
            self._lay_bo_dem_hop_le(self.thu_muc_tho / bang) is not None
            for bang in BA_BANG
        )

    def _goi_api(self, url: str, params: dict[str, str | int]) -> str:
        """Goi GET co thu lai khi gap loi mang hoac loi tam thoi 429/5xx.

        Ngoai le:
            LoiNguonDuLieu: khi khong the ket noi hoac het so lan thu lai.
        """
        loi_cuoi: str = ""
        for lan_thu in range(self.so_lan_thu_lai + 1):
            try:
                phan_hoi = requests.get(url, params=params, timeout=self.thoi_gian_cho)
            except requests.RequestException as loi:
                if lan_thu == self.so_lan_thu_lai:
                    raise LoiNguonDuLieu(
                        f"Khong the ket noi toi '{url}': {loi}"
                    ) from loi
                loi_cuoi = str(loi)
                continue

            ma_trang_thai = phan_hoi.status_code
            if ma_trang_thai == 200:
                return phan_hoi.text
            if ma_trang_thai == 429 or 500 <= ma_trang_thai < 600:
                loi_cuoi = f"HTTP {ma_trang_thai}"
            else:
                raise LoiNguonDuLieu(
                    f"Khong the lay du lieu tu '{url}', ma HTTP: {ma_trang_thai}"
                )
        raise LoiNguonDuLieu(
            f"Het so lan thu lai khi tai tu '{url}' (loi cuoi: {loi_cuoi})"
        )

    @staticmethod
    def _dem_dong_du_lieu(noi_dung: str, ten_nguon: str) -> int:
        """Kiem tra noi dung CSV hop le va tra ve so dong du lieu (tru dong tieu de)."""
        mau_dau = noi_dung.lstrip()[:30].lower()
        if mau_dau.startswith(("<!doctype html", "<html")):
            raise LoiNguonDuLieu(
                f"Phan hoi tu '{ten_nguon}' la trang HTML thay vi CSV "
                "(kiem tra quyen chia se cong khai cua tep)."
            )
        try:
            bo_doc = csv.reader(io.StringIO(noi_dung))
            tieu_de = next(bo_doc, None)
            if tieu_de is None or not any(cot.strip() for cot in tieu_de):
                raise LoiNguonDuLieu(
                    f"Du lieu tu '{ten_nguon}' rong hoac thieu dong tieu de."
                )
            return sum(1 for dong in bo_doc if dong)
        except csv.Error as loi:
            raise LoiNguonDuLieu(
                f"Noi dung CSV khong hop le tu '{ten_nguon}': {loi}"
            ) from loi

    @staticmethod
    def _ghi_tep_an_toan(tep_dich: Path, noi_dung: str) -> None:
        """Ghi noi dung ra tep tam cung thu muc roi doi ten sang tep dich."""
        tep_tam = tep_dich.with_name(f"{tep_dich.name}.part")
        try:
            tep_tam.write_text(noi_dung, encoding="utf-8")
            tep_tam.replace(tep_dich)
        except OSError as loi:
            tep_tam.unlink(missing_ok=True)
            raise LoiNguonDuLieu(f"Khong ghi duoc tep '{tep_dich}': {loi}") from loi

    @classmethod
    def _lay_bo_dem_hop_le(cls, thu_muc_bang: Path) -> list[Path] | None:
        """Tra ve danh sach tep CSV neu co danh muc hoan tat va du moi tep."""
        tep_danh_muc = thu_muc_bang / cls.TEN_DANH_MUC
        if not tep_danh_muc.is_file():
            return None
        try:
            du_lieu = json.loads(tep_danh_muc.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None
        cac_tep = du_lieu.get("cac_tep") if isinstance(du_lieu, dict) else None
        if (
            not isinstance(cac_tep, list)
            or not cac_tep
            or not all(isinstance(ten, str) and ten for ten in cac_tep)
        ):
            return None
        ds_duong_dan = [thu_muc_bang / ten for ten in cac_tep]
        if not all(p.is_file() for p in ds_duong_dan):
            return None
        return ds_duong_dan

    @classmethod
    def _ghi_danh_muc(
        cls,
        thu_muc_bang: Path,
        ten_bang: str,
        nguon: str,
        danh_sach_tep: list[Path],
    ) -> None:
        """Ghi tep danh muc _hoan_tat.json sau khi tai xong toan bo bang."""
        noi_dung = json.dumps(
            {
                "bang": ten_bang,
                "nguon": nguon,
                "cac_tep": [p.name for p in danh_sach_tep],
            },
            indent=2,
        )
        cls._ghi_tep_an_toan(thu_muc_bang / cls.TEN_DANH_MUC, noi_dung)

    def _lay_ma_drive(self, ten_bang: str) -> str | None:
        """Lay ma tep Google Drive hop le cua bang (bo qua chuoi giu cho '<...>')."""
        khoi_drive = self.cau_hinh.lay("drive")
        ma_tep_dict = khoi_drive.get("ma_tep") if isinstance(khoi_drive, dict) else None
        ma_tep = ma_tep_dict.get(ten_bang) if isinstance(ma_tep_dict, dict) else None
        if not isinstance(ma_tep, str):
            return None
        ma_sach = ma_tep.strip()
        if not ma_sach or (ma_sach.startswith("<") and ma_sach.endswith(">")):
            return None
        return ma_sach

    def _tai_tu_drive(self, ten_bang: str, thu_muc_bang: Path) -> list[Path]:
        """Tai tep CSV da chon loc cot cua mot bang tu Google Drive."""
        ma_tep = self._lay_ma_drive(ten_bang)
        if ma_tep is None:
            raise LoiNguonDuLieu(
                f"Chua cau hinh 'drive.ma_tep.{ten_bang}' hop le trong cau hinh."
            )

        url_drive = "https://drive.usercontent.google.com/download"
        params: dict[str, str | int] = {
            "id": ma_tep,
            "export": "download",
            "confirm": "t",
        }
        noi_dung = self._goi_api(url_drive, params)
        so_dong = self._dem_dong_du_lieu(noi_dung, url_drive)
        if so_dong == 0:
            raise LoiNguonDuLieu(
                f"Tep Google Drive cua bang '{ten_bang}' khong co dong du lieu nao."
            )
        ds_cot_tai = list(self.cau_hinh["cot_tai"][ten_bang])
        tap_cot = set(ds_cot_tai)

        def kiem_tra_cot(ten_cot: str) -> bool:
            return ten_cot in tap_cot

        try:
            bang = pd.read_csv(
                io.StringIO(noi_dung),
                dtype=str,
                usecols=kiem_tra_cot,
                keep_default_na=False,
                na_values=[""],
            )
        except (pd.errors.EmptyDataError, pd.errors.ParserError) as loi:
            raise LoiNguonDuLieu(
                f"Khong doc duoc du lieu CSV tu Google Drive cho bang '{ten_bang}': {loi}"
            ) from loi

        cot_thieu = tap_cot - set(bang.columns)
        if cot_thieu:
            raise ThieuCotError(
                f"Tep Google Drive cua bang '{ten_bang}' thieu cac cot: "
                f"{sorted(cot_thieu)}"
            )

        noi_dung_da_loc = bang[ds_cot_tai].to_csv(index=False)
        tep_dich = thu_muc_bang / "trang_001.csv"
        self._ghi_tep_an_toan(tep_dich, noi_dung_da_loc)
        self._ghi_danh_muc(thu_muc_bang, ten_bang, "drive", [tep_dich])
        return [tep_dich]

    def _tai_tu_api(self, ten_bang: str, thu_muc_bang: Path) -> list[Path]:
        """Tai toan bo du lieu tho cua mot bang qua API Socrata, tai tiep trang thieu."""
        url = f"{self.url_goc}/{self.ma_bang[ten_bang]}.csv"
        dieu_kien_nam = (
            f"crash_date >= '{self.nam}-01-01T00:00:00' "
            f"AND crash_date < '{self.nam + 1}-01-01T00:00:00'"
        )
        danh_sach_tep: list[Path] = []
        so_trang = 1

        while True:
            tep_trang = thu_muc_bang / f"trang_{so_trang:03d}.csv"
            if tep_trang.is_file():
                try:
                    noi_dung_cu = tep_trang.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError) as loi:
                    raise LoiNguonDuLieu(
                        f"Khong doc duoc tep bo dem '{tep_trang}': {loi}"
                    ) from loi
                so_dong = self._dem_dong_du_lieu(noi_dung_cu, str(tep_trang))
                danh_sach_tep.append(tep_trang)
                if so_dong < self.kich_thuoc_trang:
                    break
                so_trang += 1
                continue

            params: dict[str, str | int] = {
                "$where": dieu_kien_nam,
                "$order": ":id",
                "$limit": self.kich_thuoc_trang,
                "$offset": (so_trang - 1) * self.kich_thuoc_trang,
            }
            noi_dung = self._goi_api(url, params)
            so_dong = self._dem_dong_du_lieu(noi_dung, url)
            if so_dong == 0:
                if so_trang == 1:
                    raise LoiNguonDuLieu(
                        f"API khong tra ve dong du lieu nao cho bang '{ten_bang}' "
                        f"tai '{url}'."
                    )
                break

            self._ghi_tep_an_toan(tep_trang, noi_dung)
            danh_sach_tep.append(tep_trang)

            if so_dong < self.kich_thuoc_trang:
                break
            so_trang += 1

        self._ghi_danh_muc(thu_muc_bang, ten_bang, "api", danh_sach_tep)
        return danh_sach_tep

    def tai_bang(self, ten_bang: str, nguon: str | None = None) -> list[Path]:
        """Tai du lieu CSV cua mot bang vao data/raw/ neu chua ton tai.

        Tham so:
            ten_bang: ten bang can tai ("va_cham", "phuong_tien", "nguoi").
            nguon: "drive" (du lieu da loc cot), "api" (toan bo du lieu tho),
                hoac None (tu dong chon "drive" neu co cau hinh, nguoc lai "api").

        Tra ve:
            Danh sach duong dan cac tep trang CSV cua bang.

        Ngoai le:
            LoiNguonDuLieu: khi ten bang/nguon khong hop le hoac loi tai du lieu.
        """
        if ten_bang not in self.ma_bang:
            raise LoiNguonDuLieu(
                f"Ten bang khong hop le: '{ten_bang}' (chi nhan {BA_BANG})."
            )

        thu_muc_bang = self.thu_muc_tho / ten_bang
        co_san = self._lay_bo_dem_hop_le(thu_muc_bang)
        if co_san is not None:
            return co_san

        try:
            thu_muc_bang.mkdir(parents=True, exist_ok=True)
        except OSError as loi:
            raise LoiNguonDuLieu(
                f"Khong tao duoc thu muc '{thu_muc_bang}': {loi}"
            ) from loi

        nguon_tai = (
            nguon
            if nguon is not None
            else ("drive" if self._lay_ma_drive(ten_bang) is not None else "api")
        )
        if nguon_tai == "drive":
            return self._tai_tu_drive(ten_bang, thu_muc_bang)
        if nguon_tai == "api":
            return self._tai_tu_api(ten_bang, thu_muc_bang)
        raise LoiNguonDuLieu(
            f"Nguon tai khong hop le: '{nguon_tai}' (chi nhan 'drive' hoac 'api')."
        )

    def tai_tat_ca(self, nguon: str | None = None) -> dict[str, list[Path]]:
        """Tai ca ba bang tai nan giao thong va tra ve duong dan theo ten bang."""
        return {bang: self.tai_bang(bang, nguon=nguon) for bang in BA_BANG}


def _chon_lop_nguon(thu_muc: Path) -> type[NguonDuLieu]:
    """Ham noi bo de phan loai bang dua tren ten tep hoac cot trong bang."""
    if not thu_muc.exists() or not thu_muc.is_dir():
        raise LoiNguonDuLieu(
            f"Loi thu muc khong ton tai hoac sai kieu du lieu: {thu_muc}"
        )
    danh_sach_tep = sorted(p for p in thu_muc.glob("*.csv") if p.is_file())
    if not danh_sach_tep:
        raise LoiNguonDuLieu(f"Loi thu muc khong the kiem tra: {thu_muc}")
    tu_dien_bang = {
        "va_cham": NguonVaCham,
        "phuong_tien": NguonPhuongTien,
        "nguoi": NguonNguoi,
    }
    if thu_muc.name in tu_dien_bang:
        return tu_dien_bang[thu_muc.name]
    else:
        try:
            bang = pd.read_csv(danh_sach_tep[0], nrows=0, encoding="utf-8")
            tap_cot = set(bang.columns)
            if "person_id" in tap_cot:
                return NguonNguoi
            elif "crash_unit_id" in tap_cot:
                return NguonPhuongTien
            elif "crash_record_id" in tap_cot:
                return NguonVaCham
            else:
                raise ThieuCotError(
                    f"Khong du cot can thiet de phan loai bang trong tep '{danh_sach_tep[0]}'"
                )
        except (
            OSError,
            UnicodeDecodeError,
            pd.errors.EmptyDataError,
            pd.errors.ParserError,
        ) as loi:
            raise LoiNguonDuLieu(
                f"Khong doc duoc tep '{danh_sach_tep[0]}': {loi}"
            ) from loi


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
    thu_muc = Path(duong_dan)
    lop_nguon = _chon_lop_nguon(thu_muc)
    if cau_hinh is None:
        cau_hinh = CauHinh.mac_dinh()
    return lop_nguon(thu_muc, cau_hinh=cau_hinh).doc()
