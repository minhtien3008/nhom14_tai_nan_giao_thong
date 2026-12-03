"""Khung trinh dien cac giai doan phan tich tai nan Chicago."""

from pathlib import Path

from src.tai_nan_giao_thong.cau_hinh import CauHinh
from src.tai_nan_giao_thong.lop_co_so import LoiCauHinh, LoiDoAn

TEP_NHAT_KY_MAC_DINH = Path("ket_qua") / "nhat_ky.log"


def _ghi_nhat_ky(tep: Path, noi_dung: str) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    with tep.open("a", encoding="utf-8") as f:
        f.write(f"{noi_dung}\n")


def _nap(_cau_hinh: CauHinh) -> None:
    """Diem noi cho buoc kiem danh muc, tai trang thieu va doc ba bang."""
    raise LoiDoAn("Cho BoTaiDuLieu, danh muc SHA-256 va nap_du_lieu cua Huy.")


def _lam_sach(cau_hinh: CauHinh) -> None:
    """Kiem tra ba tep ban giao tu buoc nap truoc khi noi phan lam sach."""
    duong_dan = cau_hinh["duong_dan"].get("thu_muc_tam")
    if not duong_dan:
        raise LoiCauHinh("Thieu duong_dan.thu_muc_tam trong cau hinh.")
    thu_muc_tam = Path(duong_dan)
    for ten in ("va_cham", "phuong_tien", "nguoi"):
        tep = thu_muc_tam / f"{ten}_tho.pkl"
        if not tep.exists():
            raise LoiDoAn(f"Thieu {tep}. Hay chay giai doan nap truoc.")
    raise LoiDoAn("Cho noi BoLamSach va BoGhepNguon cua Tien.")


def _phan_tich(_cau_hinh: CauHinh) -> None:
    """Diem noi cho bang tong hop va tep tom tat."""
    raise LoiDoAn("Cho BoPhanTich cua Khiem va bang nguoi da ghep.")


def _bieu_do(_cau_hinh: CauHinh) -> None:
    """Diem noi cho viec xuat hinh va cap nhat tep tom tat."""
    raise LoiDoAn("Cho BoVeBieuDo va ket qua giai doan phan-tich.")


def main(giai_doan: str = "", tep_cau_hinh: str = "cau_hinh.yaml") -> int:
    """Chon va dieu phoi cac giai doan tu thu muc goc cua kho.

    Tham so:
        giai_doan: ten mot giai doan hoac tat-ca; de trong thi hoi nguoi dung.
        tep_cau_hinh: duong dan den tep cau hinh.

    Tra ve:
        0 khi hoan tat, 1 khi gap loi xu ly, 2 khi ten giai doan sai.
    """
    cac_buoc = {
        "nap": _nap,
        "lam-sach": _lam_sach,
        "phan-tich": _phan_tich,
        "bieu-do": _bieu_do,
    }
    if giai_doan == "":
        print("Cac lua chon:", ", ".join(cac_buoc), "hoac tat-ca.")
        giai_doan = input("Nhap ten giai doan: ").strip()

    if giai_doan == "tat-ca":
        danh_sach = list(cac_buoc)
    elif giai_doan in cac_buoc:
        danh_sach = [giai_doan]
    else:
        print(f"Loi: Giai doan '{giai_doan}' khong hop le.")
        return 2

    viec = f"Doc cau hinh {tep_cau_hinh}"
    tep_nhat_ky = TEP_NHAT_KY_MAC_DINH
    try:
        tep = Path(tep_cau_hinh)
        if not tep.exists():
            raise LoiCauHinh(f"Khong tim thay tep {tep}.")
        cau_hinh = CauHinh.tu_tep(tep)
        ten_nhat_ky = cau_hinh["duong_dan"].get("tep_nhat_ky", str(tep_nhat_ky))
        tep_nhat_ky = Path(ten_nhat_ky)
        for ten in danh_sach:
            viec = ten
            _ghi_nhat_ky(tep_nhat_ky, f"Bat dau {ten}")
            cac_buoc[ten](cau_hinh)
            _ghi_nhat_ky(tep_nhat_ky, f"Hoan tat {ten}")
            print(f"[xong] {ten}")
        return 0
    except NotImplementedError:
        thong_bao = f"{viec}: mo-dun dang o dang khung."
    except (LoiDoAn, FileNotFoundError, PermissionError, UnicodeDecodeError) as loi:
        thong_bao = f"{viec}: {loi}"
    print(f"Loi: {thong_bao}")
    try:
        _ghi_nhat_ky(tep_nhat_ky, f"Loi: {thong_bao}")
    except (FileNotFoundError, PermissionError) as loi:
        print(f"Khong ghi duoc {tep_nhat_ky}: {loi}")
    return 1


if __name__ == "__main__":
    main()
