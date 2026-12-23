# Phụ lục A – Hiện vật và tái lập thử nghiệm

Chuyên đề 1 · Phân tích chiến dịch SolarWinds/SUNBURST và xây dựng chiến lược phòng thủ nhiều lớp · Nhóm 1 · Lớp 33CNTT21-PH

Bộ phụ lục này cho phép chạy lại bài kiểm chứng giả thuyết hunt **H1 – Orion có kết nối ngoài hồ sơ** ở mục 4.1, Bảng 11, Bảng 15 và Bảng A2 của báo cáo.

## Chạy lại

```bash
python3 kiem_chung_phat_hien.py              # cửa sổ 30 phút như trong báo cáo
python3 kiem_chung_phat_hien.py --cua-so 29  # thử độ nhạy của cửa sổ
python3 kiem_chung_phat_hien.py --khong-ghi  # chỉ in kết quả, không ghi đè nhat_ky/
```

Script cần Python 3.8 trở lên và chỉ dùng thư viện chuẩn. Nó đọc dữ liệu cục bộ, không kết nối mạng. Trên Windows dùng `python` hoặc `py` thay cho `python3`; script tự chuyển đầu ra sang UTF-8 nên in được tiếng Việt trên cmd/PowerShell.

Kết quả mong đợi với cửa sổ 30 phút: **TP = 3, FP = 1, FN = 1, TN = 3**, **Precision = 75%**, **Recall = 75%**, khớp **8/8** ca trong Bảng A2.

## Nội dung

| Đường dẫn | Nội dung | Liên hệ báo cáo |
|---|---|---|
| `du_lieu/su_kien_tong_hop.jsonl` | 16 sự kiện tổng hợp theo UTC: EDR nạp thư viện, DNS và trạng thái cảm biến | Mục 4.1 |
| `du_lieu/nhan_ca.csv` | Nhãn của 8 ca (P1–P4 dương, N1–N4 âm) và kết quả kỳ vọng | Bảng A2 |
| `du_lieu/chinh_sach_dns.json` | Danh sách đích DNS được phép cho vùng Orion | Bảng 9, Bảng 11 |
| `kiem_chung_phat_hien.py` | Áp dụng quy tắc H1, tạo ticket thiếu dữ liệu, tính chỉ số, kiểm tra biên | Mục 4.1, Bảng 15 |
| `nhat_ky/ket_qua_kiem_chung.log` | Nhật ký kết quả, có SHA-256 của dữ liệu đầu vào | Bảng 15 |
| `nhat_ky/canh_bao.jsonl` | Cảnh báo H1 và ticket thiếu dữ liệu ở dạng máy đọc được | Mục 3.4.1 |
| `anh_chup/ket_qua_kiem_chung.png` | Ảnh kết quả chạy script, dựng từ đúng nội dung nhật ký | Mục 4.1 |
| `so_do/hinh2_kien_truc_sau_tang.svg` | Sơ đồ gốc dạng vector của Hình 2 (Defense-in-Depth và micro-segmentation) | Mục 3.2, Hình 2 |
| `phan_cong/Phieu_phan_cong_va_danh_gia_cheo.docx` | Phiếu phân công công việc và phiếu đánh giá chéo thành viên | Quy cách nộp sản phẩm |

## Quy tắc H1

Script ghi cảnh báo P1 khi trên **cùng một máy** có:

1. sự kiện EDR nạp thư viện ngoài hồ sơ (`baseline = ngoai_ho_so`), và
2. truy vấn DNS tới đích không thuộc `chinh_sach_dns.json`,

với điều kiện DNS xảy ra **sau** sự kiện nạp và cách không quá **30 phút**, tính cả mốc 30 phút. Nếu có DNS ngoài chính sách trong khi cảm biến EDR của máy báo mất kết nối, script tạo ticket **THIẾU DỮ LIỆU** thay vì bỏ qua.

## Tám ca kiểm chứng

| Ca | Thiết kế | Kết quả |
|---|---|---|
| P1, P2, P3 | Cùng máy, DNS ngoài chính sách sau nạp thư viện 5, 30 và 18 phút | TP |
| P4 | Cảm biến EDR mất kết nối, chỉ còn DNS | FN, sinh ticket GAP-001 |
| N1 | Canary hợp lệ nhưng log thiếu ngữ cảnh phê duyệt thay đổi | FP |
| N2 | DNS tới đích được phép | TN |
| N3 | Nạp thư viện và DNS ở hai máy khác nhau | TN |
| N4 | DNS xảy ra trước nạp thư viện 31 phút (sai thứ tự, ngoài cửa sổ) | TN |

Ngoài 8 ca trên, script còn chạy 4 ca biên dựng trong bộ nhớ: đúng 30 phút, 31 phút, DNS trước 5 phút và khác máy. Các ca này không được tính vào chỉ số.

## Giới hạn

- Toàn bộ tên máy (`MH-*`) và tên miền (`*.test`) đều là giả. Bộ dữ liệu không chứa mã độc hay hiện vật thật của SUNBURST.
- Tám ca được thiết kế trước để kiểm tra logic của quy tắc. Precision và Recall **không** đo hiệu quả trên production và **không** dùng để hiệu chỉnh EF hoặc ARO ở mục 4.2 (xem Phụ lục B).
- Dòng "Thời điểm chạy" trong nhật ký đổi theo mỗi lần chạy. Các dòng SHA-256 và kết quả không đổi nếu dữ liệu không đổi.
