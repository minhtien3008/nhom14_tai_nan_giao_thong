"""Ve ba bieu do KSI bang Matplotlib, chi ghi PNG vao thu muc duoc chon."""

from abc import ABC, abstractmethod
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.axes import Axes

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDoAn, ThieuCotError
from .phan_tich import BoPhanTich


class BieuDo(ABC):
    """Giao dien ve mot bang tong hop len truc co san."""

    ten_tep: str
    cot_nhom: tuple[str, ...] = ()
    so_hang = 1

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Luu cau hinh; neu bo trong thi doc cau hinh mac dinh."""
        self.cau_hinh = cau_hinh if cau_hinh is not None else CauHinh.mac_dinh()

    def _tong_hop(self, bo_phan_tich: BoPhanTich, df: pd.DataFrame) -> pd.DataFrame:
        return bo_phan_tich.tong_hop(df, list(self.cot_nhom))

    def _kiem_tra_bang(self, bang: pd.DataFrame) -> None:
        if bang.empty:
            raise BangRongError(f"Bang ve {self.ten_tep} khong co dong.")
        cot_can = {*self.cot_nhom, "so_nguoi", "so_ksi", "ty_le_ksi_pct", "du_nguong"}
        cot_thieu = sorted(cot_can - set(bang.columns))
        if cot_thieu:
            raise ThieuCotError(f"Bang ve {self.ten_tep} thieu cot: {cot_thieu}")
        if bang.duplicated(list(self.cot_nhom)).any():
            raise LoiDoAn(f"Bang ve {self.ten_tep} bi trung khoa nhom.")

    def _cac_nhom_nguoi(self) -> list[tuple[str, str, str]]:
        nhom = self.cau_hinh["phan_tich"]["nhom_so_sanh"]
        return [
            (nhom["di_bo"], "Đi bộ", "#2878B5"),
            (nhom["xe_dap"], "Xe đạp", "#E58B2A"),
            (nhom["tren_o_to"], "Trên ô tô", "#368A55"),
        ]

    @staticmethod
    def _gia_tri(dong: pd.Series | None) -> tuple[float, str]:
        if dong is None or dong["so_nguoi"] == 0 or pd.isna(dong["ty_le_ksi_pct"]):
            return float("nan"), "NA"
        nhan = f"{int(dong['so_ksi'])}/{int(dong['so_nguoi'])}"
        if not bool(dong["du_nguong"]):
            nhan += "*"
        return float(dong["ty_le_ksi_pct"]), nhan

    @classmethod
    def _gia_tri_cot_chinh(cls, dong: pd.Series | None) -> tuple[float, str]:
        ty_le, nhan = cls._gia_tri(dong)
        if dong is None or not bool(dong["du_nguong"]):
            return float("nan"), nhan
        return ty_le, nhan

    @staticmethod
    def _dinh_dang_truc(truc: Axes, tieu_de: str, nhan_y: str) -> None:
        truc.set_title(tieu_de)
        truc.set_ylabel(nhan_y)
        truc.set_ylim(bottom=0)
        truc.set_axisbelow(True)
        truc.grid(axis="y", alpha=0.25)

    def _ghi_chu(self, truc: Axes, noi_dung: str) -> None:
        nguong = self.cau_hinh["phan_tich"]["so_nguoi_toi_thieu"]
        truc.text(
            0,
            -0.23,
            f"{noi_dung}\n*: ô dưới {nguong} người. NA: không có tỷ lệ xác định.",
            transform=truc.transAxes,
            fontsize=8,
            va="top",
        )

    @abstractmethod
    def ve(self, truc: Axes | tuple[Axes, Axes], bang_tong_hop: pd.DataFrame) -> None:
        """Ve bang tong hop len mot truc, hoac hai truc rieng cua h3.

        Tham so:
            truc: truc matplotlib, h3 nhan cap truc ty le va so nguoi.
            bang_tong_hop: bang thong ke ung voi cot_nhom.

        Tra ve:
            None; noi dung duoc ve len truc duoc truyen vao.

        Ngoai le:
            BangRongError: bang rong.
            ThieuCotError: thieu cot can thiet.
            LoiDoAn: khoa nhom trung hoac truc khong phu hop.
        """
        raise NotImplementedError


class BieuDoKsiTheoAnhSang(BieuDo):
    """So sanh ty le KSI ban ngay va ban dem cua ba nhom nguoi."""

    ten_tep = "h1_ksi_theo_nhom_anh_sang.png"
    cot_nhom = ("nhom_nguoi", "nhom_anh_sang")

    def ve(self, truc: Axes, bang_tong_hop: pd.DataFrame) -> None:
        """Ve cot nhom, ghi tu so/mau so va danh dau o duoi nguong.

        Tham so:
            truc: truc de ve cac cot ngay va dem.
            bang_tong_hop: bang theo nhom_nguoi va nhom_anh_sang.

        Tra ve:
            None; ve truc tiep len truc.

        Ngoai le:
            BangRongError: bang rong.
            ThieuCotError: thieu cot tong hop.
            LoiDoAn: khoa nhom bi trung.
        """
        self._kiem_tra_bang(bang_tong_hop)
        bang = bang_tong_hop.set_index(list(self.cot_nhom))
        cac_nhom = self._cac_nhom_nguoi()
        anh_sang = self.cau_hinh["phan_tich"]["anh_sang_so_sanh"]
        do_rong = 0.36
        cac_nhan = []
        cac_ty_le = []

        for vai_tro, ten, mau, lech in [
            ("ngay", "Ban ngày", "#2878B5", -do_rong / 2),
            ("dem", "Ban đêm", "#E58B2A", do_rong / 2),
        ]:
            vi_tri = [i + lech for i in range(len(cac_nhom))]
            gia_tri = []
            for x, (nhom, _, _) in zip(vi_tri, cac_nhom):
                khoa = (nhom, anh_sang[vai_tro])
                dong = bang.loc[khoa] if khoa in bang.index else None
                ty_le, nhan = self._gia_tri_cot_chinh(dong)
                gia_tri.append(ty_le)
                cac_nhan.append((x, ty_le, nhan))
                if not pd.isna(ty_le):
                    cac_ty_le.append(ty_le)
            truc.bar(vi_tri, gia_tri, width=do_rong, color=mau, label=ten)

        tran_y = max(1.0, max(cac_ty_le, default=0)) * 1.25
        for x, y, nhan in cac_nhan:
            truc.text(
                x,
                (0 if pd.isna(y) else y) + tran_y * 0.025,
                nhan,
                ha="center",
                fontsize=9,
            )
        nam = self.cau_hinh["nam"]
        self._dinh_dang_truc(truc, f"Tỷ lệ KSI theo nhóm người và ánh sáng, {nam}", "Tỷ lệ KSI (%)")
        truc.set_ylim(0, tran_y)
        truc.set_xticks(range(len(cac_nhom)), [ten for _, ten, _ in cac_nhom])
        truc.set_xlabel("Nhóm người")
        truc.legend()
        self._ghi_chu(truc, "Nhãn trên cột: số KSI/số người biết mức thương tật.")


class BieuDoKsiTheoDoiXe(BieuDo):
    """Ve ty le KSI theo doi xe va muc chung cua nguoi tren xe con."""

    ten_tep = "h2_ksi_theo_doi_xe.png"
    cot_nhom = ("nhom_doi_xe",)

    def _tong_hop(self, bo_phan_tich: BoPhanTich, df: pd.DataFrame) -> pd.DataFrame:
        bang = super()._tong_hop(bo_phan_tich, df)
        nguoi = bo_phan_tich.bo_phan_nhom.phan_nhom(df)
        quy_tac = bo_phan_tich.cau_hinh["phan_tich"]
        tren_xe_con = nguoi["nhom_nguoi"].isin(quy_tac["nhom_nguoi_ap_dung_doi_xe"]) & nguoi[
            "loai_xe"
        ].isin(quy_tac["loai_xe_con"])
        ksi = nguoi.loc[tren_xe_con, "la_ksi"]
        # Muc chung gom ca nguoi thieu nam xe; khong lay trung binh cac ty le.
        bang.attrs["tham_chieu_xe_con"] = {
            "so_nguoi": int(ksi.count()),
            "so_ksi": int(ksi.sum()),
        }
        return bang

    def ve(self, truc: Axes, bang_tong_hop: pd.DataFrame) -> None:
        """Ve cac nhom doi xe theo thu tu YAML va duong tham chieu chung.

        Tham so:
            truc: truc ve cot va duong net dut.
            bang_tong_hop: bang doi xe, attrs chua tham_chieu_xe_con neu co.

        Tra ve:
            None; ve truc tiep len truc.

        Ngoai le:
            BangRongError: bang rong.
            ThieuCotError: thieu cot tong hop.
            LoiDoAn: khoa nhom bi trung.
        """
        self._kiem_tra_bang(bang_tong_hop)
        bang = bang_tong_hop.set_index("nhom_doi_xe")
        moc = self.cau_hinh["phan_tich"]["moc_doi_xe"]
        cac_nhom = [nhom["ten"] for nhom in moc]
        gia_tri, nhan = [], []
        for nhom in cac_nhom:
            dong = bang.loc[nhom] if nhom in bang.index else None
            ty_le, chu = self._gia_tri_cot_chinh(dong)
            gia_tri.append(ty_le)
            nhan.append(chu)
        truc.bar(range(len(cac_nhom)), gia_tri, color="#2878B5", label="Theo đời xe")

        cac_ty_le = [y for y in gia_tri if not pd.isna(y)]
        tham_chieu = bang_tong_hop.attrs.get("tham_chieu_xe_con", {})
        n = tham_chieu.get("so_nguoi", 0)
        if n > 0:
            ty_le_chung = 100 * tham_chieu["so_ksi"] / n
            cac_ty_le.append(ty_le_chung)
            dau = "*" if n < self.cau_hinh["phan_tich"]["so_nguoi_toi_thieu"] else ""
            truc.axhline(
                ty_le_chung,
                color="#555555",
                linestyle="--",
                label=f"Mức chung xe con: {ty_le_chung:.2f}%{dau}",
            )

        tran_y = max(1.0, max(cac_ty_le, default=0)) * 1.25
        for i, (y, chu) in enumerate(zip(gia_tri, nhan)):
            truc.text(
                i,
                (0 if pd.isna(y) else y) + tran_y * 0.025,
                chu,
                ha="center",
                fontsize=9,
            )
        self._dinh_dang_truc(truc, "Tỷ lệ KSI theo tuổi xe con", "Tỷ lệ KSI (%)")
        truc.set_ylim(0, tran_y)
        truc.set_xticks(range(len(cac_nhom)), cac_nhom)
        truc.set_xlabel("Tuổi xe (năm)")
        truc.legend()
        self._ghi_chu(
            truc,
            "Nhãn: số KSI/số người biết mức thương tật. Mức chung gồm cả người thiếu năm xe.",
        )


class BieuDoKsiTheoGio(BieuDo):
    """Ve ty le KSI va so nguoi theo gio trong hai o rieng cung PNG."""

    ten_tep = "h3_ksi_theo_gio.png"
    cot_nhom = ("nhom_nguoi", "gio")
    so_hang = 2

    def ve(self, truc: tuple[Axes, Axes], bang_tong_hop: pd.DataFrame) -> None:
        """Ve ty le o tren, so nguoi biet muc thuong o duoi; bo gio thieu.

        Tham so:
            truc: cap truc ty le va so nguoi, dung chung truc gio.
            bang_tong_hop: bang theo nhom_nguoi va gio.

        Tra ve:
            None; ve len hai truc co san.

        Ngoai le:
            BangRongError: bang rong.
            ThieuCotError: thieu cot tong hop.
            LoiDoAn: khoa nhom trung hoac khong truyen dung hai truc.
        """
        self._kiem_tra_bang(bang_tong_hop)
        if not isinstance(truc, (tuple, list)) or len(truc) != 2:
            raise LoiDoAn("Bieu do theo gio can hai truc rieng: ty le va so nguoi.")
        truc_ty_le, truc_so_nguoi = truc
        bang = bang_tong_hop.set_index(list(self.cot_nhom))
        mien = self.cau_hinh["lam_sach"]["mien_hop_le"]
        cac_gio = list(range(mien["gio_min"], mien["gio_max"] + 1))
        cac_ty_le = []

        for nhom, ten, mau in self._cac_nhom_nguoi():
            du_nguong, duoi_nguong, so_nguoi = [], [], []
            for gio in cac_gio:
                khoa = (nhom, gio)
                dong = bang.loc[khoa] if khoa in bang.index else None
                ty_le, _ = self._gia_tri(dong)
                du = dong is not None and bool(dong["du_nguong"])
                du_nguong.append(ty_le if du else float("nan"))
                duoi_nguong.append(ty_le if not du else float("nan"))
                so_nguoi.append(int(dong["so_nguoi"]) if dong is not None else 0)
                if not pd.isna(ty_le):
                    cac_ty_le.append(ty_le)
            truc_ty_le.plot(cac_gio, du_nguong, marker="o", color=mau, label=ten)
            truc_ty_le.plot(cac_gio, duoi_nguong, marker="x", linestyle="None", color=mau)
            truc_so_nguoi.plot(cac_gio, so_nguoi, marker="o", color=mau, label=ten)

        self._dinh_dang_truc(truc_ty_le, "Tỷ lệ KSI theo giờ", "Tỷ lệ KSI (%)")
        truc_ty_le.set_ylim(0, max(1.0, max(cac_ty_le, default=0)) * 1.2)
        truc_ty_le.legend()
        self._dinh_dang_truc(truc_so_nguoi, "Mẫu số theo giờ", "Số người biết mức thương tật")
        truc_so_nguoi.set_xticks(cac_gio)
        truc_so_nguoi.set_xlabel("Giờ trong ngày")
        truc_so_nguoi.legend()
        if not cac_ty_le:
            truc_ty_le.text(
                0.5,
                0.5,
                "Không có tỷ lệ xác định theo giờ",
                transform=truc_ty_le.transAxes,
                ha="center",
            )
        nguong = self.cau_hinh["phan_tich"]["so_nguoi_toi_thieu"]
        truc_so_nguoi.text(
            0,
            -0.24,
            f"Dấu x: ô dưới {nguong} người, không nối vào đường so sánh chính.\n"
            "Ô không có tỷ lệ để trống. Người thiếu giờ không đưa vào hai ô.",
            transform=truc_so_nguoi.transAxes,
            fontsize=8,
            va="top",
        )


class BoVeBieuDo:
    """Tong hop theo tung bieu do, tao hinh va dong hinh sau khi luu."""

    def __init__(
        self,
        bo_phan_tich: BoPhanTich,
        danh_sach_bieu_do: list[BieuDo],
        *,
        dpi: int = 150,
    ) -> None:
        """Nhan bo phan tich, cac bieu do va do phan giai PNG.

        Tham so:
            bo_phan_tich: bo phan tich dung chung cau hinh voi cac bieu do.
            danh_sach_bieu_do: cac doi tuong bieu do theo thu tu can xuat.
            dpi: do phan giai tu 150 tro len.

        Ngoai le:
            LoiDoAn: dpi sai, danh sach rong, ten tep trung hoac sai dinh dang.
        """
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < 150:
            raise LoiDoAn("DPI cua bieu do phai la so nguyen tu 150 tro len.")
        self.bo_phan_tich = bo_phan_tich
        self.danh_sach_bieu_do = list(danh_sach_bieu_do)
        self.dpi = dpi
        if not self.danh_sach_bieu_do:
            raise LoiDoAn("Danh sach bieu do khong duoc rong.")
        ten_tep = [bieu_do.ten_tep for bieu_do in self.danh_sach_bieu_do]
        if len(set(ten_tep)) != len(ten_tep):
            raise LoiDoAn("Cac bieu do khong duoc ghi trung ten tep.")
        for ten in ten_tep:
            tep = Path(ten)
            if tep.name != ten or tep.suffix.lower() != ".png":
                raise LoiDoAn(f"Ten tep bieu do phai la ten PNG, khong kem thu muc: {ten}")

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinh) -> "BoVeBieuDo":
        """Tao bo ve theo danh sach va dpi trong YAML.

        Tham so:
            cau_hinh: cau hinh dang su dung.

        Tra ve:
            Bo ve chua cac bieu do duoc yeu cau.

        Ngoai le:
            LoiDoAn: ten bieu do khong duoc ho tro hoac cau hinh ve sai.
        """
        cac_lop = [BieuDoKsiTheoAnhSang, BieuDoKsiTheoDoiXe, BieuDoKsiTheoGio]
        theo_ten = {lop.ten_tep: lop for lop in cac_lop}
        cac_ten = cau_hinh["bieu_do"].get("danh_sach", list(theo_ten))
        ten_sai = [ten for ten in cac_ten if ten not in theo_ten]
        if ten_sai:
            raise LoiDoAn(f"Ten bieu do khong duoc ho tro: {ten_sai}")
        return cls(
            BoPhanTich(cau_hinh),
            [theo_ten[ten](cau_hinh) for ten in cac_ten],
            dpi=cau_hinh["bieu_do"]["dpi"],
        )

    def ve(self, nguoi_ghep: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Tong hop va luu cac hinh; khong sua bang nguoi dau vao.

        Tham so:
            nguoi_ghep: bang sau lam sach va ghep.
            thu_muc_ra: thu muc duy nhat duoc ghi PNG.

        Tra ve:
            Danh sach duong dan PNG theo thu tu bieu do.

        Ngoai le:
            BangRongError: bang nguoi rong.
            ThieuCotError: thieu cot can tong hop.
            LoiDoAn: bang tong hop hoac quy tac ve khong hop le.
            OSError: khong tao duoc thu muc hoac ghi tep.
        """
        if nguoi_ghep.empty:
            raise BangRongError("Bang nguoi de ve bieu do khong co dong.")
        cac_bang = [
            bieu_do._tong_hop(self.bo_phan_tich, nguoi_ghep) for bieu_do in self.danh_sach_bieu_do
        ]
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        cac_tep = []
        for bieu_do, bang in zip(self.danh_sach_bieu_do, cac_bang):
            bieu_do.cau_hinh = self.bo_phan_tich.cau_hinh
            if bieu_do.so_hang == 2:
                hinh, hai_truc = plt.subplots(2, 1, figsize=(11, 8), sharex=True)
                truc = (hai_truc[0], hai_truc[1])
            else:
                hinh, truc = plt.subplots(figsize=(11, 6))
            try:
                bieu_do.ve(truc, bang)
                hinh.tight_layout()
                tep = thu_muc / bieu_do.ten_tep
                hinh.savefig(tep, dpi=self.dpi, bbox_inches="tight")
                cac_tep.append(tep)
            finally:
                plt.close(hinh)
        return cac_tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do trong cau hinh mac dinh tu bang nguoi da ghep.

    Tham so:
        df: bang nguoi_ghep theo luoc do sau lam sach.
        thu_muc_ra: thu muc duy nhat duoc ghi PNG.

    Tra ve:
        Danh sach duong dan cac PNG da tao.

    Ngoai le:
        BangRongError: bang rong.
        ThieuCotError: thieu cot de tong hop.
        LoiDoAn: cau hinh hoac bang tong hop khong hop le.
        OSError: khong ghi duoc tep.
    """
    return BoVeBieuDo.tu_cau_hinh(CauHinh.mac_dinh()).ve(df, thu_muc_ra)
