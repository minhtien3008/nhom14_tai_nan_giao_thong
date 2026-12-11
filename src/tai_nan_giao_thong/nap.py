"""Lop va ham nap ba bang tai nan giao thong Chicago tu API Socrata co phan trang."""

import csv
import hashlib
import io
import json
import logging
from pathlib import Path

import pandas as pd
import requests

from .cau_hinh import BA_BANG, CauHinh
from .lop_co_so import LoiNguonDuLieu, NguonDuLieu, ThieuCotError

logger = logging.getLogger(__name__)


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
        """Kiem tra ca ba bang da tai du, dung cau hinh va khop ma bam SHA-256."""
        return all(self.kiem_tra_bo_dem(bang) is not None for bang in BA_BANG)

    def kiem_tra_bo_dem(
        self, ten_bang: str, nguon: str | None = None
    ) -> list[Path] | None:
        """Kiem tra bo dem cua mot bang va tra ve danh sach tep CSV neu con hop le.

        Day la cua vao chung cho da_co_du_lieu, tai_bang va chay.py, de moi noi
        deu dung cung mot quy tac. Khong goi mang, khong ghi, khong xoa tep.

        Tham so:
            ten_bang: ten bang ("va_cham", "phuong_tien", "nguoi").
            nguon: "drive" hoac "api" de ep dung nguon do; None de chap nhan
                nguon tu dong (bo dem API van hop le neu SHA-256 tung tep khop
                'drive.sha256' trong cau hinh).

        Tra ve:
            Danh sach duong dan tep CSV neu bo dem hop le, nguoc lai None.

        Ngoai le:
            LoiNguonDuLieu: khi ten bang hoac nguon khong hop le.
        """
        self._kiem_tra_ten_bang_va_nguon(ten_bang, nguon)
        return self._lay_bo_dem_hop_le(ten_bang, nguon=nguon)

    def _kiem_tra_ten_bang_va_nguon(self, ten_bang: str, nguon: str | None) -> None:
        """Bao LoiNguonDuLieu khi ten bang hoac nguon khong hop le."""
        if ten_bang not in self.ma_bang:
            raise LoiNguonDuLieu(
                f"Ten bang khong hop le: '{ten_bang}' (chi nhan {BA_BANG})."
            )
        if nguon is not None and nguon not in {"drive", "api"}:
            raise LoiNguonDuLieu(
                f"Nguon tai khong hop le: '{nguon}' (chi nhan 'drive' hoac 'api')."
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
                logger.warning(
                    "Lan %d/%d khong goi duoc %s: %s",
                    lan_thu + 1,
                    self.so_lan_thu_lai + 1,
                    url,
                    loi,
                )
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
                logger.warning(
                    "Lan %d/%d goi %s nhan %s",
                    lan_thu + 1,
                    self.so_lan_thu_lai + 1,
                    url,
                    loi_cuoi,
                )
            else:
                raise LoiNguonDuLieu(
                    f"Khong the lay du lieu tu '{url}', ma HTTP: {ma_trang_thai}"
                )
        raise LoiNguonDuLieu(
            f"Het so lan thu lai khi tai tu '{url}' (loi cuoi: {loi_cuoi})"
        )

    @staticmethod
    def _lay_tieu_de_csv(noi_dung: str) -> list[str]:
        """Trich dong tieu de dau tien cua chuoi CSV."""
        return [cot.strip() for cot in next(csv.reader(io.StringIO(noi_dung)), [])]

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
        """Ghi noi dung UTF-8 chuan hoa xuong dong LF ra tep tam roi doi ten."""
        tep_tam = tep_dich.with_name(f"{tep_dich.name}.part")
        try:
            with tep_tam.open("w", encoding="utf-8", newline="\n") as tep:
                tep.write(noi_dung.replace("\r\n", "\n"))
            tep_tam.replace(tep_dich)
        except OSError as loi:
            tep_tam.unlink(missing_ok=True)
            raise LoiNguonDuLieu(f"Khong ghi duoc tep '{tep_dich}': {loi}") from loi

    @staticmethod
    def _tinh_sha256_chuoi(noi_dung: str) -> str:
        """Tinh ma bam SHA-256 cua chuoi UTF-8 da chuan hoa xuong dong LF."""
        return hashlib.sha256(
            noi_dung.replace("\r\n", "\n").encode("utf-8")
        ).hexdigest()

    @staticmethod
    def _tinh_sha256_tep(duong_dan: Path) -> str:
        """Tinh ma bam SHA-256 theo tung khoi byte cua tep tren dia."""
        bo_bam = hashlib.sha256()
        with duong_dan.open("rb") as tep:
            while khoi := tep.read(1024 * 1024):
                bo_bam.update(khoi)
        return bo_bam.hexdigest()

    @classmethod
    def _thay_thu_muc_bang(
        cls, thu_muc_tam: Path, thu_muc_bang: Path, ds_tep_tam: list[Path]
    ) -> list[Path]:
        """Chuyen cac tep da tai du tu thu muc tam sang thu muc bang that."""
        ten_moi = {tep.name for tep in ds_tep_tam}
        try:
            thu_muc_bang.mkdir(parents=True, exist_ok=True)
            # Xoa danh muc cu truoc: neu dang chuyen ma loi thi bo dem bi coi la
            # chua hoan tat va lan sau se tai lai day du.
            (thu_muc_bang / cls.TEN_DANH_MUC).unlink(missing_ok=True)
            for tep in thu_muc_bang.iterdir():
                if tep.is_file() and tep.suffix in {".csv", ".part"}:
                    if tep.name not in ten_moi:
                        tep.unlink()
            for tep in ds_tep_tam:
                tep.replace(thu_muc_bang / tep.name)
            (thu_muc_tam / cls.TEN_DANH_MUC).replace(thu_muc_bang / cls.TEN_DANH_MUC)
            thu_muc_tam.rmdir()
        except OSError as loi:
            raise LoiNguonDuLieu(
                f"Khong chuyen duoc du lieu vao '{thu_muc_bang}': {loi}"
            ) from loi
        return [thu_muc_bang / ten for ten in sorted(ten_moi)]

    def _nguon_mac_dinh(self, ten_bang: str) -> str:
        """Xac dinh nguon tai mac dinh ('drive' neu co ma_tep, nguoc lai 'api')."""
        return "drive" if self._lay_ds_ma_drive(ten_bang) is not None else "api"

    def _lay_bo_dem_hop_le(
        self, ten_bang: str, nguon: str | None = None
    ) -> list[Path] | None:
        """Tra ve danh sach tep CSV neu danh muc hoan tat, dung cau hinh va SHA-256."""
        thu_muc_bang = self.thu_muc_tho / ten_bang
        tep_danh_muc = thu_muc_bang / self.TEN_DANH_MUC
        if not tep_danh_muc.is_file():
            return None
        try:
            du_lieu = json.loads(tep_danh_muc.read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as loi:
            logger.warning("Khong doc duoc danh muc bo dem %s: %s", tep_danh_muc, loi)
            return None
        if not isinstance(du_lieu, dict) or du_lieu.get("bang") != ten_bang:
            return None

        cac_tep = du_lieu.get("cac_tep")
        sha256_tep = du_lieu.get("sha256_tep")
        if (
            not isinstance(cac_tep, list)
            or not cac_tep
            or not all(isinstance(ten, str) and ten for ten in cac_tep)
            or not isinstance(sha256_tep, dict)
            or set(sha256_tep) != set(cac_tep)
        ):
            return None

        nguon_can = nguon if nguon is not None else self._nguon_mac_dinh(ten_bang)
        nguon_luu = du_lieu.get("nguon")
        if nguon_can == "drive":
            ds_sha256_mong_doi = self._lay_ds_sha256_drive(ten_bang)
            if nguon_luu == "drive":
                if du_lieu.get("ma_tep") != self._lay_ds_ma_drive(ten_bang):
                    return None
                if (
                    ds_sha256_mong_doi is not None
                    and du_lieu.get("sha256_drive") != ds_sha256_mong_doi
                ):
                    return None
            elif (
                nguon is None
                and nguon_luu == "api"
                and ds_sha256_mong_doi is not None
                and [str(sha256_tep.get(ten, "")).lower() for ten in cac_tep]
                == ds_sha256_mong_doi
            ):
                pass
            else:
                return None
        elif nguon_can == "api" and (
            nguon_luu != "api"
            or du_lieu.get("cot_tai") != list(self.cau_hinh["cot_tai"][ten_bang])
        ):
            return None

        ds_duong_dan = [thu_muc_bang / ten for ten in cac_tep]
        for duong_dan in ds_duong_dan:
            if not duong_dan.is_file():
                return None
            ma_bam_luu = sha256_tep.get(duong_dan.name)
            if not isinstance(ma_bam_luu, str):
                return None
            try:
                ma_bam_thuc = self._tinh_sha256_tep(duong_dan)
            except OSError as loi:
                logger.warning("Khong kiem tra duoc ma bam cua %s: %s", duong_dan, loi)
                return None
            if ma_bam_thuc != ma_bam_luu.lower():
                logger.warning("Ma bam cua tep bo dem %s khong khop", duong_dan)
                return None
        return ds_duong_dan

    @classmethod
    def _ghi_danh_muc(
        cls,
        thu_muc_bang: Path,
        ten_bang: str,
        nguon: str,
        danh_sach_tep: list[Path],
        *,
        ma_tep: list[str] | None = None,
        sha256_drive: list[str] | None = None,
        cot_tai: list[str] | None = None,
    ) -> None:
        """Ghi tep danh muc _hoan_tat.json kem ma bam SHA-256 cua tung tep."""
        du_lieu_danh_muc: dict[str, object] = {
            "bang": ten_bang,
            "nguon": nguon,
            "cac_tep": [p.name for p in danh_sach_tep],
            "sha256_tep": {p.name: cls._tinh_sha256_tep(p) for p in danh_sach_tep},
        }
        if ma_tep is not None:
            du_lieu_danh_muc["ma_tep"] = ma_tep
        if sha256_drive is not None:
            du_lieu_danh_muc["sha256_drive"] = sha256_drive
        if cot_tai is not None:
            du_lieu_danh_muc["cot_tai"] = cot_tai
        noi_dung = json.dumps(du_lieu_danh_muc, indent=2)
        cls._ghi_tep_an_toan(thu_muc_bang / cls.TEN_DANH_MUC, noi_dung)

    @staticmethod
    def _chuan_hoa_ds_chuoi_drive(
        gia_tri: object, *, chu_thuong: bool = False
    ) -> list[str] | None:
        """Chuan hoa gia tri ma_tep/sha256 (chuoi hoac danh sach) ve list[str]."""
        if isinstance(gia_tri, str):
            ds_tho = [gia_tri]
        elif isinstance(gia_tri, list) and gia_tri:
            if not all(isinstance(muc, str) for muc in gia_tri):
                return None
            ds_tho = gia_tri
        else:
            return None

        ket_qua: list[str] = []
        for muc in ds_tho:
            sach = muc.strip()
            if not sach or (sach.startswith("<") and sach.endswith(">")):
                return None
            ket_qua.append(sach.lower() if chu_thuong else sach)
        return ket_qua

    def _lay_ds_ma_drive(self, ten_bang: str) -> list[str] | None:
        """Lay danh sach ma tep Google Drive hop le cua mot bang."""
        khoi_drive = self.cau_hinh.lay("drive")
        ma_tep_dict = khoi_drive.get("ma_tep") if isinstance(khoi_drive, dict) else None
        gia_tri = ma_tep_dict.get(ten_bang) if isinstance(ma_tep_dict, dict) else None
        return self._chuan_hoa_ds_chuoi_drive(gia_tri)

    def _lay_ds_sha256_drive(self, ten_bang: str) -> list[str] | None:
        """Lay danh sach ma bam SHA-256 mong doi cua cac trang Google Drive."""
        khoi_drive = self.cau_hinh.lay("drive")
        bam_dict = khoi_drive.get("sha256") if isinstance(khoi_drive, dict) else None
        gia_tri = bam_dict.get(ten_bang) if isinstance(bam_dict, dict) else None
        return self._chuan_hoa_ds_chuoi_drive(gia_tri, chu_thuong=True)

    def _tai_tu_drive(self, ten_bang: str, thu_muc_bang: Path) -> list[Path]:
        """Tai danh sach trang CSV tu Google Drive, doi chieu SHA-256 tung trang."""
        ds_ma_tep = self._lay_ds_ma_drive(ten_bang)
        if ds_ma_tep is None:
            raise LoiNguonDuLieu(
                f"Chua cau hinh 'drive.ma_tep.{ten_bang}' hop le trong cau hinh."
            )
        ds_sha256_mong_doi = self._lay_ds_sha256_drive(ten_bang)
        if ds_sha256_mong_doi is not None and len(ds_sha256_mong_doi) != len(ds_ma_tep):
            raise LoiNguonDuLieu(
                f"So luong 'drive.ma_tep.{ten_bang}' va 'drive.sha256.{ten_bang}' "
                "khong khop."
            )

        ten_hop_le = {
            f"trang_{so_trang:03d}.csv" for so_trang in range(1, len(ds_ma_tep) + 1)
        }
        for tep in thu_muc_bang.iterdir():
            if tep.is_file() and (
                tep.suffix == ".part"
                or (tep.suffix == ".csv" and tep.name not in ten_hop_le)
            ):
                tep.unlink(missing_ok=True)

        url_drive = "https://drive.usercontent.google.com/download"
        tap_cot_tai = set(self.cau_hinh["cot_tai"][ten_bang])
        danh_sach_tep: list[Path] = []
        ds_sha256_thuc_te: list[str] = []

        for so_trang, ma_tep in enumerate(ds_ma_tep, start=1):
            tep_dich = thu_muc_bang / f"trang_{so_trang:03d}.csv"
            sha256_mong_doi = (
                ds_sha256_mong_doi[so_trang - 1]
                if ds_sha256_mong_doi is not None
                else None
            )
            if (
                tep_dich.is_file()
                and sha256_mong_doi is not None
                and self._tinh_sha256_tep(tep_dich) == sha256_mong_doi
            ):
                danh_sach_tep.append(tep_dich)
                ds_sha256_thuc_te.append(sha256_mong_doi)
                logger.info("Dung lai trang Drive da tai %s", tep_dich)
                continue

            params: dict[str, str | int] = {
                "id": ma_tep,
                "export": "download",
                "confirm": "t",
            }
            noi_dung = self._goi_api(url_drive, params)
            so_dong = self._dem_dong_du_lieu(noi_dung, url_drive)
            if so_dong == 0:
                raise LoiNguonDuLieu(
                    f"Tep Google Drive trang {so_trang} cua bang '{ten_bang}' "
                    "khong co dong du lieu nao."
                )

            sha256_thuc_te = self._tinh_sha256_chuoi(noi_dung)
            if sha256_mong_doi is not None and sha256_thuc_te != sha256_mong_doi:
                raise LoiNguonDuLieu(
                    f"Ma bam SHA-256 cua tep Google Drive bang '{ten_bang}' "
                    f"(trang {so_trang}) khong khop (mong doi {sha256_mong_doi}, "
                    f"nhan duoc {sha256_thuc_te})."
                )

            cot_thieu = tap_cot_tai - set(self._lay_tieu_de_csv(noi_dung))
            if cot_thieu:
                raise ThieuCotError(
                    f"Tep Google Drive bang '{ten_bang}' (trang {so_trang}) "
                    f"thieu cac cot: {sorted(cot_thieu)}"
                )

            self._ghi_tep_an_toan(tep_dich, noi_dung)
            danh_sach_tep.append(tep_dich)
            ds_sha256_thuc_te.append(sha256_thuc_te)
            logger.info("Da tai trang Drive %s: %d dong", tep_dich, so_dong)

        self._ghi_danh_muc(
            thu_muc_bang,
            ten_bang,
            "drive",
            danh_sach_tep,
            ma_tep=ds_ma_tep,
            sha256_drive=ds_sha256_thuc_te,
        )
        return danh_sach_tep

    def _tai_tu_api(self, ten_bang: str, thu_muc_bang: Path) -> list[Path]:
        """Tai cac cot trong cot_tai cua mot bang qua API Socrata ($select)."""
        url = f"{self.url_goc}/{self.ma_bang[ten_bang]}.csv"
        ds_cot_tai = list(self.cau_hinh["cot_tai"][ten_bang])
        chuoi_chon_cot = ",".join(ds_cot_tai)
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
                if self._lay_tieu_de_csv(noi_dung_cu) != ds_cot_tai:
                    raise LoiNguonDuLieu(
                        f"Tieu de cot cua tep bo dem '{tep_trang}' khong khop "
                        f"'cot_tai.{ten_bang}'. Hay xoa thu muc '{thu_muc_bang}' "
                        "roi chay lai."
                    )
                danh_sach_tep.append(tep_trang)
                logger.info("Dung lai trang API da tai %s: %d dong", tep_trang, so_dong)
                if so_dong < self.kich_thuoc_trang:
                    break
                so_trang += 1
                continue

            params: dict[str, str | int] = {
                "$select": chuoi_chon_cot,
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

            cot_thieu = set(ds_cot_tai) - set(self._lay_tieu_de_csv(noi_dung))
            if cot_thieu:
                raise ThieuCotError(
                    f"Du lieu API cua bang '{ten_bang}' thieu cac cot: "
                    f"{sorted(cot_thieu)}"
                )

            self._ghi_tep_an_toan(tep_trang, noi_dung)
            danh_sach_tep.append(tep_trang)

            if so_dong < self.kich_thuoc_trang:
                break
            so_trang += 1

        self._ghi_danh_muc(
            thu_muc_bang,
            ten_bang,
            "api",
            danh_sach_tep,
            cot_tai=ds_cot_tai,
        )
        return danh_sach_tep

    def tai_bang(self, ten_bang: str, nguon: str | None = None) -> list[Path]:
        """Tai du lieu CSV cua mot bang vao data/raw/ neu chua ton tai.

        Tham so:
            ten_bang: ten bang can tai ("va_cham", "phuong_tien", "nguoi").
            nguon: "drive" (tai thang tep CSV tu Google Drive), "api" (tai phan
                trang tu API Socrata voi $select theo cot_tai), hoac None (tu
                dong chon "drive" neu co cau hinh, nguoc lai "api").

        Tra ve:
            Danh sach duong dan cac tep trang CSV cua bang.

        Ngoai le:
            LoiNguonDuLieu: khi ten bang/nguon khong hop le hoac loi tai du lieu.
        """
        self._kiem_tra_ten_bang_va_nguon(ten_bang, nguon)

        # Truyen nguyen 'nguon' (co the None) de dung cung quy tac voi da_co_du_lieu.
        co_san = self.kiem_tra_bo_dem(ten_bang, nguon=nguon)
        if co_san is not None:
            logger.info("Dung bo dem da kiem tra cho %s: %d tep", ten_bang, len(co_san))
            return co_san

        nguon_tai = nguon if nguon is not None else self._nguon_mac_dinh(ten_bang)
        thu_muc_bang = self.thu_muc_tho / ten_bang
        logger.info("Khong co bo dem hop le cho %s; tai tu %s", ten_bang, nguon_tai)
        # Tai vao thu muc tam; chi khi tai du moi doi cho thu muc that, nen loi
        # mang giua chung khong xoa CSV dang co trong data/raw.
        thu_muc_tam = self.thu_muc_tho / f"{ten_bang}.dang_tai"
        try:
            thu_muc_tam.mkdir(parents=True, exist_ok=True)
        except OSError as loi:
            raise LoiNguonDuLieu(
                f"Khong tao duoc thu muc '{thu_muc_tam}': {loi}"
            ) from loi

        if nguon_tai == "drive":
            ds_tep_tam = self._tai_tu_drive(ten_bang, thu_muc_tam)
        else:
            ds_tep_tam = self._tai_tu_api(ten_bang, thu_muc_tam)
        cac_tep = self._thay_thu_muc_bang(thu_muc_tam, thu_muc_bang, ds_tep_tam)
        logger.info(
            "Da chuan bi %s tu %s: %d tep trong %s",
            ten_bang, nguon_tai, len(cac_tep), thu_muc_bang,
        )
        return cac_tep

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
