"""Khung lớp vẽ biểu đồ theo mục 6 và 8 của PLAN.md."""

from abc import ABC, abstractmethod
from pathlib import Path


class BieuDo(ABC):
    """Giao diện chung cho các biểu đồ vẽ lên trục có sẵn."""

    ten_tep: str

    @abstractmethod
    def ve(self, truc, bang_tong_hop) -> None:
        """Vẽ số liệu tổng hợp lên trục được truyền vào."""
        raise NotImplementedError


class BieuDoKsiTheoAnhSang(BieuDo):
    """Biểu đồ cột so sánh tỷ lệ KSI ngày và đêm theo nhóm người."""

    ten_tep = "h1_ksi_theo_nhom_anh_sang.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Vẽ cột ngày và đêm theo nhóm người, ghi số KSI/tổng số người."""
        raise NotImplementedError


class BieuDoKsiTheoDoiXe(BieuDo):
    """Biểu đồ cột tỷ lệ KSI theo nhóm tuổi xe với mức tham chiếu chung."""

    ten_tep = "h2_ksi_theo_doi_xe.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Vẽ cột theo nhóm tuổi xe và đường tham chiếu tỷ lệ KSI chung."""
        raise NotImplementedError


class BieuDoKsiTheoGio(BieuDo):
    """Biểu đồ đường tỷ lệ KSI theo giờ, kèm số người trên trục phụ."""

    ten_tep = "h3_ksi_theo_gio.png"

    def ve(self, truc, bang_tong_hop) -> None:
        """Vẽ tỷ lệ KSI theo giờ và số người trên trục phụ."""
        raise NotImplementedError


class BoVeBieuDo:
    """Điều phối bộ phân tích và danh sách biểu đồ."""

    def __init__(
        self,
        bo_phan_tich,
        danh_sach_bieu_do: list[BieuDo],
        *,
        dpi: int = 150,
    ) -> None:
        self.bo_phan_tich = bo_phan_tich
        self.danh_sach_bieu_do = list(danh_sach_bieu_do)
        self.dpi = dpi

    def ve(self, nguoi_ghep, thu_muc_ra: str | Path) -> list[Path]:
        """Gọi lần lượt các biểu đồ và lưu PNG vào thư mục đầu ra."""
        raise NotImplementedError

    
def ve_bieu_do(df, thu_muc_ra: str | Path) -> list[Path]:
    """Nhận DataFrame đã ghép và vẽ ba biểu đồ mặc định bằng BoVeBieuDo."""
    raise NotImplementedError
