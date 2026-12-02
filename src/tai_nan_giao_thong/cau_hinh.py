"""Doc cau_hinh.yaml va kiem tra gia tri cau hinh."""

from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import LoiCauHinh

DUONG_DAN_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"

KHOA_BAT_BUOC = (
    "nhom",
    "thanh_vien",
    "seed",
    "nam",
    "duong_dan",
    "api",
    "cot_tai",
    "cot_bat_buoc",
    "lam_sach",
    "phan_tich",
    "bieu_do",
)
BA_BANG = ("va_cham", "phuong_tien", "nguoi")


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
        except yaml.YAMLError as loi:
            raise LoiCauHinh(f"Loi cu phap YAML trong tep {tep}: {loi}") from loi
        except OSError as loi:
            raise LoiCauHinh(f"Khong doc duoc tep cau hinh {tep}: {loi}") from loi

        return cls(du_lieu, duong_dan=tep)

    @classmethod
    def mac_dinh(cls) -> "CauHinh":
        """Doc tep cau_hinh.yaml mac dinh o thu muc goc cua du an."""
        return cls.tu_tep(DUONG_DAN_MAC_DINH)

    @staticmethod
    def _la_so_nguyen(gia_tri: Any) -> bool:
        """Kiem tra gai tri la int that hay khong (loai bo kha nang gia tri do la kieu bool)."""
        return isinstance(gia_tri, int) and not isinstance(gia_tri, bool)

    def _kiem_tra(self) -> None:
        """Kiem tra su ton tai va mien gia tri cua cac khoa bat buoc trong cau hinh.

        Ngoai le:
            LoiCauHinh: khi thieu khoa bat buoc hoac gia tri nam ngoai mien hop le.
        """
        # 1. Kiem tra du khoa cap cao nhat:
        thieu = [khoa for khoa in KHOA_BAT_BUOC if khoa not in self._du_lieu]
        if thieu:
            raise LoiCauHinh(f"Thieu khoa bat buoc trong cau hinh {','.join(thieu)}")

        # 2. Kiem tra seed va nam phan tich
        if not self._la_so_nguyen(self._du_lieu["seed"]):
            raise LoiCauHinh("Khoa 'seed' phai la so nguyen.")
        nam = self._du_lieu["nam"]
        if not self._la_so_nguyen(nam) or not (1900 <= nam <= 2100):
            raise LoiCauHinh(f"Khoa 'nam' khong hop le: {nam}")

        # 3. Kiem tra tham so API phan trang
        api = self._du_lieu["api"]
        if not isinstance(api, dict):
            raise LoiCauHinh("Khoa 'api' khong phai la tu dien")
        for khoa_duong in ("kich_thuoc_trang", "thoi_gian_cho"):
            gia_tri = api.get(khoa_duong)
            if not self._la_so_nguyen(gia_tri) or gia_tri <= 0:
                raise LoiCauHinh(f"api.{khoa_duong} phai la so nguyen duong.")
        thu_lai = api.get("so_lan_thu_lai")
        if not self._la_so_nguyen(thu_lai) or thu_lai < 0:
            raise LoiCauHinh("api.so_lan_thu_lai phai la so nguyen >= 0.")

        # 4. Kiem tra cot_tai af cot_bat_buoc cua ca 3 bang
        cot_tai = self._du_lieu["cot_tai"]
        cot_bat_buoc = self._du_lieu["cot_bat_buoc"]
        if not isinstance(cot_tai, dict) or not isinstance(cot_bat_buoc, dict):
            raise LoiCauHinh("'cot_tai' va 'cot_bat_buoc' phai la tu dien.")

        for bang in BA_BANG:
            ds_tai = cot_tai.get(bang)
            ds_bat_buoc = cot_bat_buoc.get(bang)
            if not isinstance(ds_tai, list) or not ds_tai:
                raise LoiCauHinh(f"cot_tai.{bang} phai la danh sach khong rong.")
            if not isinstance(ds_bat_buoc, list) or not ds_bat_buoc:
                raise LoiCauHinh(f"cot_bat_buoc.{bang} phai la danh sach khong rong.")
            cot_thieu = set(ds_bat_buoc) - set(ds_tai)
            if cot_thieu:
                raise LoiCauHinh(
                    f"Bang '{bang}' co cot_bat_buoc khong nam trong cot_tai: {sorted(cot_thieu)}"
                )

        # 5. Kiem tra dpi bieu do (>= 150 theo yeu cau de bai)
        bieu_do = self._du_lieu["bieu_do"]
        dpi = bieu_do.get("dpi") if isinstance(bieu_do, dict) else None
        if not self._la_so_nguyen(dpi) or dpi < 150:
            raise LoiCauHinh("bieu_do.dpi phai la so nguyen >= 150")

    def __getitem__(self, khoa: str) -> Any:
        """Truy cap gia tri cau hinh theo cu phap cau_hinh[khoa].

        Ngoai le:
            LoiCauHinh: khi khoa khong ton tai trong cau hinh.
        """
        if khoa not in self._du_lieu:
            raise LoiCauHinh(f"Khoa '{khoa}' khong ton tai trong cau hinh")
        return self._du_lieu[khoa]

    def __contains__(self, khoa: object) -> bool:
        """Kiem tra mot khoa co ton tai trong cau hinh hay khong."""
        return khoa in self._du_lieu

    def lay(self, khoa: str, mac_dinh: Any = None) -> Any:
        """Lay gia tri cua khoa neu co, nguoc lai tra ve gia tri mac dinh."""
        return self._du_lieu.get(khoa, mac_dinh)
