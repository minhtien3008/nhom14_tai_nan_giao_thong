"""Doc cau_hinh.yaml va kiem tra gia tri cau hinh."""

import math
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml

from .lop_co_so import LoiCauHinh

DUONG_DAN_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"

KHOA_BAT_BUOC = (
    "nhom",
    "thanh_vien",
    "seed",
    "nam",
    "cau_hoi",
    "duong_dan",
    "api",
    "cot_tai",
    "cot_bat_buoc",
    "lam_sach",
    "phan_tich",
    "bieu_do",
)
BA_BANG = ("va_cham", "phuong_tien", "nguoi")
KHOA_DUONG_DAN = (
    "thu_muc_tho",
    "thu_muc_tam",
    "thu_muc_sach",
    "thu_muc_bang",
    "thu_muc_hinh",
    "tep_tom_tat",
    "tep_nhat_ky",
)
COT_DINH_DANH = frozenset(
    {"person_id", "crash_record_id", "crash_unit_id", "vehicle_id"}
)
KHOA_GHEP_BAT_BUOC: dict[str, tuple[str, ...]] = {
    "nguoi": ("person_id", "crash_record_id", "vehicle_id"),
    "va_cham": ("crash_record_id",),
    "phuong_tien": ("vehicle_id",),
}
COT_SINH_THEM: dict[str, frozenset[str]] = {
    "nguoi": frozenset({"la_ksi"}),
    "va_cham": frozenset(),
    "phuong_tien": frozenset(),
}
KIEU_DAU_RA_HOP_LE = frozenset(
    {"string", "category", "boolean", "Int64", "Int8", "datetime64[ns]"}
)
COT_PHAN_NHOM_BAT_BUOC = frozenset({"loai_nguoi", "anh_sang", "loai_xe", "nam_xe"})
KY_TU_HEX = frozenset("0123456789abcdefABCDEF")


class CauHinh:
    """Doc tep cau_hinh.yaml, kiem tra tinh hop le va cung cap tham so cau hinh."""

    def __init__(self, du_lieu: dict[str, Any], duong_dan: Path | None = None) -> None:
        """Luu tu dien cau hinh va kiem tra cac khoa bat buoc.

        Tham so:
            du_lieu: noi dung cau hinh da doc tu tep YAML.
            duong_dan: duong dan tep cau hinh nguon (neu co).

        Ngoai le:
            LoiCauHinh: khi du_lieu khong phai dict hoac thieu/sai gia tri cau hinh.
        """
        if not isinstance(du_lieu, dict):
            raise LoiCauHinh("Noi dung cau hinh phai la mot tu dien (dict).")

        self._du_lieu = dict(du_lieu)
        self.duong_dan = Path(duong_dan) if duong_dan is not None else None
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> "CauHinh":
        """Doc tep YAML tu duong dan cho truoc va khoi tao doi tuong CauHinh.

        Tham so:
            duong_dan: duong dan toi tep cau_hinh.yaml.

        Ngoai le:
            LoiCauHinh: khi tep khong ton tai, khong doc duoc hoac sai cu phap YAML.
        """
        tep = Path(duong_dan)
        if not tep.exists() or not tep.is_file():
            raise LoiCauHinh(f"Khong tim thay tep cau hinh: {tep}")

        try:
            with tep.open("r", encoding="utf-8") as f:
                du_lieu = yaml.safe_load(f)
        except UnicodeDecodeError as loi:
            raise LoiCauHinh(
                f"Tep cau hinh {tep} chua byte khong hop le UTF-8; hay luu tep bang UTF-8."
            ) from loi
        except (yaml.YAMLError, ValueError) as loi:
            raise LoiCauHinh(
                f"Noi dung YAML khong hop le trong tep {tep}: {loi}"
            ) from loi
        except OSError as loi:
            raise LoiCauHinh(f"Khong doc duoc tep cau hinh {tep}: {loi}") from loi

        return cls(du_lieu, duong_dan=tep)

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Doc tep cau_hinh.yaml mac dinh o thu muc goc cua du an."""
        return cls.tu_tep(DUONG_DAN_MAC_DINH)

    @staticmethod
    def _la_so_nguyen(gia_tri: Any) -> bool:
        """Kiem tra gia tri la int that su (loai tru kieu bool)."""
        return isinstance(gia_tri, int) and not isinstance(gia_tri, bool)

    @staticmethod
    def _la_so_thuc(gia_tri: Any) -> bool:
        """Kiem tra gia tri la so thuc hoac nguyen huu han (loai tru bool, NaN, inf)."""
        return (
            isinstance(gia_tri, (int, float))
            and not isinstance(gia_tri, bool)
            and math.isfinite(gia_tri)
        )

    @staticmethod
    def _la_chuoi_khong_rong(gia_tri: Any) -> bool:
        """Kiem tra gia tri la chuoi va con ky tu sau khi cat khoang trang."""
        return isinstance(gia_tri, str) and bool(gia_tri.strip())

    @classmethod
    def _lay_chuoi(
        cls, tu_dien_cha: dict[str, Any], ten_khoa: str, duong_dan_khoa: str
    ) -> str:
        """Lay va kiem tra mot khoa con co gia tri la chuoi khong rong."""
        if ten_khoa not in tu_dien_cha:
            raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
        gia_tri = tu_dien_cha[ten_khoa]
        if not cls._la_chuoi_khong_rong(gia_tri):
            raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' phai la chuoi khong rong.")
        return gia_tri

    @staticmethod
    def _lay_dict(
        tu_dien_cha: dict[str, Any],
        ten_khoa: str,
        duong_dan_khoa: str,
        *,
        cho_phep_rong: bool = False,
    ) -> dict[str, Any]:
        """Lay va kiem tra mot khoa con co gia tri la tu dien."""
        if ten_khoa not in tu_dien_cha:
            raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
        gia_tri = tu_dien_cha[ten_khoa]
        if not isinstance(gia_tri, dict):
            raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' phai la tu dien (dict).")
        if not cho_phep_rong and not gia_tri:
            raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' khong duoc la tu dien rong.")
        return gia_tri

    @classmethod
    def _lay_ds_chuoi(
        cls, tu_dien_cha: dict[str, Any], ten_khoa: str, duong_dan_khoa: str
    ) -> list[str]:
        """Lay va kiem tra mot khoa con la danh sach khong rong chua toan chuoi."""
        if ten_khoa not in tu_dien_cha:
            raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
        danh_sach = tu_dien_cha[ten_khoa]
        if not isinstance(danh_sach, list) or not danh_sach:
            raise LoiCauHinh(
                f"Khoa '{duong_dan_khoa}' phai la danh sach (list) khong rong."
            )
        for vi_tri, phan_tu in enumerate(danh_sach):
            if not cls._la_chuoi_khong_rong(phan_tu):
                raise LoiCauHinh(
                    f"Phan tu tai '{duong_dan_khoa}[{vi_tri}]' phai la chuoi khong rong."
                )
        return danh_sach

    @classmethod
    def _kiem_tra_anh_xa_chuoi(
        cls, tu_dien: dict[str, Any], duong_dan_khoa: str
    ) -> None:
        """Kiem tra moi khoa va gia tri trong tu dien deu la chuoi khong rong."""
        for khoa, gia_tri in tu_dien.items():
            if not cls._la_chuoi_khong_rong(khoa):
                raise LoiCauHinh(
                    f"Khoa con trong '{duong_dan_khoa}' phai la chuoi khong rong."
                )
            if not cls._la_chuoi_khong_rong(gia_tri):
                raise LoiCauHinh(
                    f"Gia tri cua '{duong_dan_khoa}.{khoa}' phai la chuoi khong rong."
                )

    def _kiem_tra(self) -> None:
        """Kiem tra su ton tai va mien gia tri cua cac khoa bat buoc trong cau hinh.

        Ngoai le:
            LoiCauHinh: khi thieu khoa bat buoc hoac gia tri nam ngoai mien hop le.
        """
        thieu = [khoa for khoa in KHOA_BAT_BUOC if khoa not in self._du_lieu]
        if thieu:
            raise LoiCauHinh(f"Thieu khoa bat buoc trong cau hinh: {', '.join(thieu)}")

        self._lay_chuoi(self._du_lieu, "nhom", "nhom")
        self._lay_ds_chuoi(self._du_lieu, "thanh_vien", "thanh_vien")

        if not self._la_so_nguyen(self._du_lieu["seed"]):
            raise LoiCauHinh("Khoa 'seed' phai la so nguyen.")
        nam = self._du_lieu["nam"]
        if not self._la_so_nguyen(nam) or not (1900 <= nam <= 2100):
            raise LoiCauHinh(f"Khoa 'nam' phai nam trong [1900, 2100]: {nam}")
        self._lay_chuoi(self._du_lieu, "cau_hoi", "cau_hoi")

        duong_dan = self._lay_dict(self._du_lieu, "duong_dan", "duong_dan")
        for khoa_dd in KHOA_DUONG_DAN:
            self._lay_chuoi(duong_dan, khoa_dd, f"duong_dan.{khoa_dd}")

        self._kiem_tra_api()
        self._kiem_tra_cot()
        self._kiem_tra_lam_sach()
        self._kiem_tra_phan_tich()
        self._kiem_tra_bieu_do()
        self._kiem_tra_drive()

    def _kiem_tra_api(self) -> None:
        """Kiem tra URL goc, tham so phan trang va ma ba bang trong khoi api."""
        api = self._lay_dict(self._du_lieu, "api", "api")
        url_goc = self._lay_chuoi(api, "url_goc", "api.url_goc")
        try:
            url = urlsplit(url_goc)
            hop_le = url.scheme in {"http", "https"} and bool(url.hostname)
        except ValueError:
            hop_le = False
        if not hop_le:
            raise LoiCauHinh("Khoa 'api.url_goc' phai la URL HTTP(S) co hostname.")

        for khoa_duong in ("kich_thuoc_trang", "thoi_gian_cho"):
            duong_dan_khoa = f"api.{khoa_duong}"
            if khoa_duong not in api:
                raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
            gia_tri = api[khoa_duong]
            if not self._la_so_nguyen(gia_tri) or gia_tri <= 0:
                raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' phai la so nguyen duong.")

        if "so_lan_thu_lai" not in api:
            raise LoiCauHinh("Thieu khoa bat buoc 'api.so_lan_thu_lai'.")
        thu_lai = api["so_lan_thu_lai"]
        if not self._la_so_nguyen(thu_lai) or thu_lai < 0:
            raise LoiCauHinh("Khoa 'api.so_lan_thu_lai' phai la so nguyen >= 0.")

        ma_bang = self._lay_dict(api, "ma_bang", "api.ma_bang")
        for bang in BA_BANG:
            self._lay_chuoi(ma_bang, bang, f"api.ma_bang.{bang}")

    def _kiem_tra_cot(self) -> None:
        """Kiem tra danh sach cot_tai va cot_bat_buoc cua ca ba bang."""
        cot_tai = self._lay_dict(self._du_lieu, "cot_tai", "cot_tai")
        cot_bat_buoc = self._lay_dict(self._du_lieu, "cot_bat_buoc", "cot_bat_buoc")

        for bang in BA_BANG:
            ds_tai = self._lay_ds_chuoi(cot_tai, bang, f"cot_tai.{bang}")
            ds_bat_buoc = self._lay_ds_chuoi(cot_bat_buoc, bang, f"cot_bat_buoc.{bang}")
            cot_thieu = set(ds_bat_buoc) - set(ds_tai)
            if cot_thieu:
                raise LoiCauHinh(
                    f"Bang '{bang}' co cot_bat_buoc khong nam trong cot_tai: "
                    f"{sorted(cot_thieu)}"
                )

    def _kiem_tra_lam_sach(self) -> None:
        """Kiem tra gia_tri_gac, mien_hop_le, bien_the_thanh_pho va doi_ten_cot."""
        lam_sach = self._lay_dict(self._du_lieu, "lam_sach", "lam_sach")

        gia_tri_gac = self._lay_dict(lam_sach, "gia_tri_gac", "lam_sach.gia_tri_gac")
        for bang in BA_BANG:
            gac_bang = self._lay_dict(
                gia_tri_gac,
                bang,
                f"lam_sach.gia_tri_gac.{bang}",
                cho_phep_rong=True,
            )
            for ten_cot in gac_bang:
                if not self._la_chuoi_khong_rong(ten_cot):
                    raise LoiCauHinh(
                        f"Ten cot trong 'lam_sach.gia_tri_gac.{bang}' phai la chuoi khong rong."
                    )
                self._lay_ds_chuoi(
                    gac_bang, ten_cot, f"lam_sach.gia_tri_gac.{bang}.{ten_cot}"
                )

        mien = self._lay_dict(lam_sach, "mien_hop_le", "lam_sach.mien_hop_le")
        for khoa_nguyen in (
            "nam_xe_min",
            "nam_xe_max",
            "tuoi_min",
            "tuoi_max",
            "gio_min",
            "gio_max",
            "boi_so_toc_do",
        ):
            duong_dan_khoa = f"lam_sach.mien_hop_le.{khoa_nguyen}"
            if khoa_nguyen not in mien:
                raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
            if not self._la_so_nguyen(mien[khoa_nguyen]):
                raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' phai la so nguyen.")

        nam_min, nam_max = mien["nam_xe_min"], mien["nam_xe_max"]
        if nam_min < 1885 or nam_max > 2100 or nam_min > nam_max:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.nam_xe_min/nam_xe_max' khong hop le "
                f"(can 1885 <= min <= max <= 2100): {nam_min}..{nam_max}"
            )

        tuoi_min, tuoi_max = mien["tuoi_min"], mien["tuoi_max"]
        if tuoi_min < 0 or tuoi_max > 150 or tuoi_min > tuoi_max:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.tuoi_min/tuoi_max' khong hop le "
                f"(can 0 <= min <= max <= 150): {tuoi_min}..{tuoi_max}"
            )

        gio_min, gio_max = mien["gio_min"], mien["gio_max"]
        if gio_min < 0 or gio_max > 23 or gio_min > gio_max:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.gio_min/gio_max' khong hop le "
                f"(can 0 <= min <= max <= 23): {gio_min}..{gio_max}"
            )

        if mien["boi_so_toc_do"] <= 0:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.boi_so_toc_do' phai la so nguyen duong."
            )

        for khoa_thuc in ("vi_do_min", "vi_do_max", "kinh_do_min", "kinh_do_max"):
            duong_dan_khoa = f"lam_sach.mien_hop_le.{khoa_thuc}"
            if khoa_thuc not in mien:
                raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_khoa}'.")
            if not self._la_so_thuc(mien[khoa_thuc]):
                raise LoiCauHinh(f"Khoa '{duong_dan_khoa}' phai la so thuc huu han.")

        vi_min, vi_max = mien["vi_do_min"], mien["vi_do_max"]
        if vi_min < -90 or vi_max > 90 or vi_min > vi_max:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.vi_do_min/vi_do_max' khong hop le "
                f"(can -90 <= min <= max <= 90): {vi_min}..{vi_max}"
            )

        kinh_min, kinh_max = mien["kinh_do_min"], mien["kinh_do_max"]
        if kinh_min < -180 or kinh_max > 180 or kinh_min > kinh_max:
            raise LoiCauHinh(
                "Khoa 'lam_sach.mien_hop_le.kinh_do_min/kinh_do_max' khong hop le "
                f"(can -180 <= min <= max <= 180): {kinh_min}..{kinh_max}"
            )

        bien_the = self._lay_dict(
            lam_sach,
            "bien_the_thanh_pho",
            "lam_sach.bien_the_thanh_pho",
            cho_phep_rong=True,
        )
        self._kiem_tra_anh_xa_chuoi(bien_the, "lam_sach.bien_the_thanh_pho")

        if "doi_ten_cot" in lam_sach:
            doi_ten = self._lay_dict(lam_sach, "doi_ten_cot", "lam_sach.doi_ten_cot")
            self._kiem_tra_anh_xa_chuoi(doi_ten, "lam_sach.doi_ten_cot")

        cot_tai = self._du_lieu["cot_tai"]
        cot_danh_muc = self._lay_dict(lam_sach, "cot_danh_muc", "lam_sach.cot_danh_muc")
        if set(cot_danh_muc) != set(BA_BANG):
            raise LoiCauHinh(
                f"Khoa 'lam_sach.cot_danh_muc' phai co du ba bang {list(BA_BANG)}."
            )
        for bang in BA_BANG:
            ds_dm = self._lay_ds_chuoi(
                cot_danh_muc, bang, f"lam_sach.cot_danh_muc.{bang}"
            )
            if len(set(ds_dm)) != len(ds_dm):
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_danh_muc.{bang}' chua ten cot trung lap."
                )
            cot_la = set(ds_dm) - set(cot_tai[bang])
            if cot_la:
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_danh_muc.{bang}' co cot khong nam trong "
                    f"cot_tai.{bang}: {sorted(cot_la)}"
                )
            cot_id = set(ds_dm) & COT_DINH_DANH
            if cot_id:
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_danh_muc.{bang}' khong duoc chua ma dinh "
                    f"danh: {sorted(cot_id)}"
                )

        self._lay_ds_chuoi(
            lam_sach,
            "tuoi_0_khong_hop_le_voi",
            "lam_sach.tuoi_0_khong_hop_le_voi",
        )
        self._lay_ds_chuoi(
            lam_sach,
            "muc_thuong_hop_le",
            "lam_sach.muc_thuong_hop_le",
        )

        hop_cot_ghep = self._kiem_tra_cot_ghep(lam_sach, cot_tai)
        self._kiem_tra_kieu_dau_ra(lam_sach, hop_cot_ghep)

    def _kiem_tra_cot_ghep(
        self, lam_sach: dict[str, Any], cot_tai: dict[str, list[str]]
    ) -> set[str]:
        """Kiem tra cot_ghep cua ba bang va tra ve hop ten cot dau ra."""
        cot_ghep = self._lay_dict(lam_sach, "cot_ghep", "lam_sach.cot_ghep")
        if set(cot_ghep) != set(BA_BANG):
            raise LoiCauHinh(
                f"Khoa 'lam_sach.cot_ghep' phai co du dung ba bang {list(BA_BANG)}."
            )

        tap_theo_bang: dict[str, set[str]] = {}
        for bang in BA_BANG:
            ds = self._lay_ds_chuoi(cot_ghep, bang, f"lam_sach.cot_ghep.{bang}")
            if len(set(ds)) != len(ds):
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_ghep.{bang}' chua ten cot trung lap."
                )
            tap_bang = set(ds)
            cho_phep = set(cot_tai[bang]) | COT_SINH_THEM[bang]
            cot_la = tap_bang - cho_phep
            if cot_la:
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_ghep.{bang}' co cot khong thuoc "
                    f"cot_tai.{bang}: {sorted(cot_la)}"
                )
            thieu_khoa = set(KHOA_GHEP_BAT_BUOC[bang]) - tap_bang
            if thieu_khoa:
                raise LoiCauHinh(
                    f"Khoa 'lam_sach.cot_ghep.{bang}' thieu cot khoa ghep: "
                    f"{sorted(thieu_khoa)}"
                )
            tap_theo_bang[bang] = tap_bang

        giao_nv = tap_theo_bang["nguoi"] & tap_theo_bang["va_cham"]
        if giao_nv != {"crash_record_id"}:
            raise LoiCauHinh(
                "Khoa 'lam_sach.cot_ghep' co cot giao nhau ngoai le giua nguoi va "
                f"va_cham: {sorted(giao_nv)}"
            )
        giao_nx = tap_theo_bang["nguoi"] & tap_theo_bang["phuong_tien"]
        if giao_nx != {"vehicle_id"}:
            raise LoiCauHinh(
                "Khoa 'lam_sach.cot_ghep' co cot giao nhau ngoai le giua nguoi va "
                f"phuong_tien: {sorted(giao_nx)}"
            )
        giao_vx = tap_theo_bang["va_cham"] & tap_theo_bang["phuong_tien"]
        if giao_vx:
            raise LoiCauHinh(
                "Khoa 'lam_sach.cot_ghep' co cot trung ten giua va_cham va "
                f"phuong_tien: {sorted(giao_vx)}"
            )

        return (
            tap_theo_bang["nguoi"]
            | tap_theo_bang["va_cham"]
            | tap_theo_bang["phuong_tien"]
        )

    def _kiem_tra_kieu_dau_ra(
        self, lam_sach: dict[str, Any], hop_cot_ghep: set[str]
    ) -> None:
        """Kiem tra kieu_cot_dau_ra khop hop cot_ghep, dung kieu giu NA va ten duy nhat."""
        kieu = self._lay_dict(lam_sach, "kieu_cot_dau_ra", "lam_sach.kieu_cot_dau_ra")
        self._kiem_tra_anh_xa_chuoi(kieu, "lam_sach.kieu_cot_dau_ra")

        for cot, ten_kieu in kieu.items():
            if ten_kieu not in KIEU_DAU_RA_HOP_LE:
                raise LoiCauHinh(
                    f"Kieu '{ten_kieu}' cua 'lam_sach.kieu_cot_dau_ra.{cot}' khong "
                    f"thuoc tap kieu giu NA duoc phe duyet: {sorted(KIEU_DAU_RA_HOP_LE)}"
                )

        tap_kieu = set(kieu)
        if tap_kieu != hop_cot_ghep:
            thieu = sorted(hop_cot_ghep - tap_kieu)
            thua = sorted(tap_kieu - hop_cot_ghep)
            raise LoiCauHinh(
                "Khoa 'lam_sach.kieu_cot_dau_ra' khong khop hop 'lam_sach.cot_ghep' "
                f"(thieu={thieu}, thua={thua})."
            )

        doi_ten = lam_sach.get("doi_ten_cot") or {}
        ten_sau_doi = [doi_ten.get(cot, cot) for cot in kieu]
        if len(set(ten_sau_doi)) != len(ten_sau_doi):
            trung = sorted({ten for ten in ten_sau_doi if ten_sau_doi.count(ten) > 1})
            raise LoiCauHinh(
                f"Sau 'lam_sach.doi_ten_cot', ten cot dau ra bi trung lap: {trung}"
            )

    def _kiem_tra_phan_tich(self) -> None:
        """Kiem tra nguong, danh sach va cac bang anh xa trong khoi phan_tich."""
        phan_tich = self._lay_dict(self._du_lieu, "phan_tich", "phan_tich")

        if "so_nguoi_toi_thieu" not in phan_tich:
            raise LoiCauHinh("Thieu khoa bat buoc 'phan_tich.so_nguoi_toi_thieu'.")
        so_toi_thieu = phan_tich["so_nguoi_toi_thieu"]
        if not self._la_so_nguyen(so_toi_thieu) or so_toi_thieu <= 0:
            raise LoiCauHinh(
                "Khoa 'phan_tich.so_nguoi_toi_thieu' phai la so nguyen duong."
            )

        ds_ksi = self._lay_ds_chuoi(
            phan_tich, "muc_thuong_ksi", "phan_tich.muc_thuong_ksi"
        )
        muc_thuong_hop_le = set(self._du_lieu["lam_sach"]["muc_thuong_hop_le"])
        ksi_sai = sorted(set(ds_ksi) - muc_thuong_hop_le)
        if ksi_sai:
            raise LoiCauHinh(
                "Khoa 'phan_tich.muc_thuong_ksi' chua nhan khong nam trong "
                f"'lam_sach.muc_thuong_hop_le': {ksi_sai}"
            )
        self._lay_ds_chuoi(phan_tich, "loai_xe_con", "phan_tich.loai_xe_con")
        ds_cot_phan_nhom = self._lay_ds_chuoi(
            phan_tich, "cot_bat_buoc_phan_nhom", "phan_tich.cot_bat_buoc_phan_nhom"
        )
        cot_phan_nhom_thieu = sorted(COT_PHAN_NHOM_BAT_BUOC - set(ds_cot_phan_nhom))
        if cot_phan_nhom_thieu:
            raise LoiCauHinh(
                "Khoa 'phan_tich.cot_bat_buoc_phan_nhom' thieu cac cot bat buoc: "
                f"{', '.join(cot_phan_nhom_thieu)}."
            )
        self._lay_chuoi(
            phan_tich, "nhom_nguoi_mac_dinh", "phan_tich.nhom_nguoi_mac_dinh"
        )
        self._lay_chuoi(
            phan_tich, "nhom_anh_sang_mac_dinh", "phan_tich.nhom_anh_sang_mac_dinh"
        )
        ds_ap_dung_doi_xe = self._lay_ds_chuoi(
            phan_tich,
            "nhom_nguoi_ap_dung_doi_xe",
            "phan_tich.nhom_nguoi_ap_dung_doi_xe",
        )

        for khoa_anh_xa in ("nhom_nguoi", "nhom_anh_sang"):
            duong_dan_khoa = f"phan_tich.{khoa_anh_xa}"
            anh_xa = self._lay_dict(phan_tich, khoa_anh_xa, duong_dan_khoa)
            self._kiem_tra_anh_xa_chuoi(anh_xa, duong_dan_khoa)

        tap_nhom_nguoi = set(phan_tich["nhom_nguoi"].values())
        nhan_doi_xe_sai = sorted(set(ds_ap_dung_doi_xe) - tap_nhom_nguoi)
        if nhan_doi_xe_sai:
            raise LoiCauHinh(
                "Khoa 'phan_tich.nhom_nguoi_ap_dung_doi_xe' chua nhan khong thuoc "
                f"'phan_tich.nhom_nguoi': {', '.join(nhan_doi_xe_sai)}."
            )

        if "moc_doi_xe" not in phan_tich:
            raise LoiCauHinh("Thieu khoa bat buoc 'phan_tich.moc_doi_xe'.")
        moc_doi_xe = phan_tich["moc_doi_xe"]
        if not isinstance(moc_doi_xe, list) or not moc_doi_xe:
            raise LoiCauHinh(
                "Khoa 'phan_tich.moc_doi_xe' phai la danh sach khong rong."
            )
        for vi_tri, moc in enumerate(moc_doi_xe):
            duong_dan_moc = f"phan_tich.moc_doi_xe[{vi_tri}]"
            if not isinstance(moc, dict):
                raise LoiCauHinh(f"Phan tu tai '{duong_dan_moc}' phai la tu dien.")
            self._lay_chuoi(moc, "ten", f"{duong_dan_moc}.ten")
            if "tu" not in moc or not self._la_so_nguyen(moc["tu"]) or moc["tu"] < 0:
                raise LoiCauHinh(f"Khoa '{duong_dan_moc}.tu' phai la so nguyen >= 0.")
            if "den" not in moc:
                raise LoiCauHinh(f"Thieu khoa bat buoc '{duong_dan_moc}.den'.")
            den = moc["den"]
            if den is not None and (not self._la_so_nguyen(den) or den < moc["tu"]):
                raise LoiCauHinh(
                    f"Khoa '{duong_dan_moc}.den' phai la null hoac so nguyen >= tu."
                )

        quy_tac_so_sanh = (
            (
                "nhom_so_sanh",
                frozenset({"di_bo", "xe_dap", "tren_o_to"}),
                tap_nhom_nguoi,
            ),
            (
                "anh_sang_so_sanh",
                frozenset({"ngay", "dem"}),
                set(phan_tich["nhom_anh_sang"].values()),
            ),
            (
                "doi_xe_so_sanh",
                frozenset({"moi", "cu"}),
                {moc["ten"] for moc in moc_doi_xe},
            ),
        )
        for ten_khoa, tap_vai_tro, tap_nhom_hop_le in quy_tac_so_sanh:
            duong_dan_khoa = f"phan_tich.{ten_khoa}"
            bang_so_sanh = self._lay_dict(phan_tich, ten_khoa, duong_dan_khoa)
            self._kiem_tra_anh_xa_chuoi(bang_so_sanh, duong_dan_khoa)
            if set(bang_so_sanh) != tap_vai_tro:
                ds_vai_tro = ", ".join(sorted(tap_vai_tro))
                raise LoiCauHinh(
                    f"Khoa '{duong_dan_khoa}' phai co dung cac vai tro: {ds_vai_tro}."
                )
            nhom_la = sorted(set(bang_so_sanh.values()) - tap_nhom_hop_le)
            if nhom_la:
                raise LoiCauHinh(
                    f"Gia tri trong '{duong_dan_khoa}' khong thuoc nhom da khai bao: "
                    f"{', '.join(nhom_la)}."
                )
            if len(set(bang_so_sanh.values())) != len(bang_so_sanh):
                raise LoiCauHinh(
                    f"Cac vai tro trong '{duong_dan_khoa}' phai tro toi cac nhom khac nhau."
                )

    def _kiem_tra_bieu_do(self) -> None:
        """Kiem tra dpi va danh sach tep hinh trong khoi bieu_do."""
        bieu_do = self._lay_dict(self._du_lieu, "bieu_do", "bieu_do")
        if "dpi" not in bieu_do:
            raise LoiCauHinh("Thieu khoa bat buoc 'bieu_do.dpi'.")
        dpi = bieu_do["dpi"]
        if not self._la_so_nguyen(dpi) or dpi < 150:
            raise LoiCauHinh("Khoa 'bieu_do.dpi' phai la so nguyen >= 150.")
        if "danh_sach" in bieu_do:
            self._lay_ds_chuoi(bieu_do, "danh_sach", "bieu_do.danh_sach")

    def _kiem_tra_muc_drive(
        self, tu_dien: dict[str, Any], duong_dan_khoa: str
    ) -> dict[str, list[str]]:
        """Chuan hoa moi bang trong ma_tep/sha256 ve danh sach chuoi khong rong."""
        bang_la = sorted(set(tu_dien) - set(BA_BANG))
        if bang_la:
            raise LoiCauHinh(
                f"Khoa '{duong_dan_khoa}' chua bang khong hop le: {', '.join(bang_la)}."
            )
        ket_qua: dict[str, list[str]] = {}
        for bang, gia_tri in tu_dien.items():
            duong_dan_con = f"{duong_dan_khoa}.{bang}"
            if self._la_chuoi_khong_rong(gia_tri):
                ket_qua[bang] = [gia_tri.strip()]
            elif isinstance(gia_tri, list):
                ds = self._lay_ds_chuoi(tu_dien, bang, duong_dan_con)
                ket_qua[bang] = [muc.strip() for muc in ds]
            else:
                raise LoiCauHinh(
                    f"Gia tri cua '{duong_dan_con}' phai la chuoi khong rong "
                    "hoac danh sach chuoi khong rong."
                )
        return ket_qua

    def _kiem_tra_drive(self) -> None:
        """Kiem tra ma_tep va ma bam sha256 (chuoi hoac danh sach) trong khoi drive."""
        if "drive" not in self._du_lieu:
            return
        drive = self._lay_dict(self._du_lieu, "drive", "drive")
        khoa_la = sorted(set(drive) - {"ma_tep", "sha256"})
        if khoa_la:
            raise LoiCauHinh(
                f"Khoi 'drive' chua khoa khong hop le: {', '.join(khoa_la)}."
            )

        ds_ma_tep: dict[str, list[str]] = {}
        if "ma_tep" in drive:
            ma_tep = self._lay_dict(drive, "ma_tep", "drive.ma_tep")
            ds_ma_tep = self._kiem_tra_muc_drive(ma_tep, "drive.ma_tep")

        if "sha256" in drive:
            sha256 = self._lay_dict(drive, "sha256", "drive.sha256")
            ds_sha256 = self._kiem_tra_muc_drive(sha256, "drive.sha256")
            for bang, cac_ma_bam in ds_sha256.items():
                for ma_bam in cac_ma_bam:
                    if len(ma_bam) != 64 or not all(c in KY_TU_HEX for c in ma_bam):
                        raise LoiCauHinh(
                            f"Khoa 'drive.sha256.{bang}' phai chua chuoi hex SHA-256 "
                            "gom 64 ky tu."
                        )
                if bang in ds_ma_tep and len(ds_ma_tep[bang]) != len(cac_ma_bam):
                    raise LoiCauHinh(
                        f"So luong phan tu cua 'drive.ma_tep.{bang}' "
                        f"({len(ds_ma_tep[bang])}) va 'drive.sha256.{bang}' "
                        f"({len(cac_ma_bam)}) phai bang nhau."
                    )

    def __getitem__(self, khoa: str) -> Any:
        """Truy cap gia tri cau hinh theo cu phap cau_hinh[khoa].

        Ngoai le:
            LoiCauHinh: khi khoa khong ton tai trong cau hinh.
        """
        if khoa not in self._du_lieu:
            raise LoiCauHinh(f"Khoa '{khoa}' khong ton tai trong cau hinh.")
        return self._du_lieu[khoa]

    def __contains__(self, khoa: object) -> bool:
        """Kiem tra mot khoa co ton tai trong cau hinh hay khong."""
        return khoa in self._du_lieu

    def lay(self, khoa: str, mac_dinh: Any = None) -> Any:
        """Lay gia tri cua khoa neu co, nguoc lai tra ve gia tri mac dinh."""
        return self._du_lieu.get(khoa, mac_dinh)
