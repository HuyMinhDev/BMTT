# Lịch sử chỉnh sửa – Bộ bài nộp Chuyên đề 1 SolarWinds/SUNBURST

Nhóm 1 · Lớp 33CNTT21-PH · Học phần Bảo mật hệ thống thông tin · GVHD: PGS. TS. Nguyễn Duy Hàm

Tệp này ghi lại các phiên bản của bộ bài nộp, từ bản đầu tiên đến bản mới nhất. Mỗi phiên bản ghi kèm mã commit để có thể xem hoặc khôi phục lại bằng `git show <mã>` hoặc `git checkout <mã> -- <tệp>`.

## Tổng quan các phiên bản

| Phiên bản | Ngày | Commit | Người thực hiện | Nội dung chính |
|---|---|---|---|---|
| v1.0 | 06/12/2026 | `7a1d9ac` | Nguyễn Minh Huy | Bản đầu tiên: báo cáo theo chương, slide, bảng tính, video, kịch bản và mã dựng video |
| v1.1 | 23/12/2026 | `aa40f56` | Nguyễn Minh Huy | Hoàn thiện bộ nộp: báo cáo DOCX/PDF, phụ lục kỹ thuật, phiếu phân công, lồng tiếng video |
| v1.2 | 23/12/2026 | `3bfda4f` | Nguyễn Minh Huy | Cập nhật slide trình bày |
| v2.0 | 23/12/2026 | `7009165` → `215f711` | Nguyễn Minh Tân | Đợt chỉnh sửa lớn theo 4 giai đoạn: slide → video → báo cáo → các tệp liên quan |
| v2.1 | 24/12/2026 | _(chưa commit)_ | Nguyễn Thị Thanh Mai | Bổ sung căn cứ pháp lý và chuẩn định lượng rủi ro (ENISA 2012, NIST IR 8286A Rev. 1 2025) vào báo cáo, slide, bảng tính và tài liệu tham khảo |

---

## v1.0 – Bản đầu tiên (06/12/2026, `7a1d9ac`)

- `01_Bao_cao_SolarWinds_theo_chuong.docx`: báo cáo chia theo chương.
- `02_Trinh_bay_SolarWinds_nen_moi.pptx`: slide trình bày.
- `03_Bang_tinh_rui_ro_SolarWinds.xlsx`: bảng tính định lượng rủi ro (SLE, ALE, CBA, ROSI, độ nhạy).
- `04_Video_demo_SolarWinds_SUNBURST.mp4`: video demo tấn công – phòng thủ.
- `05_Kich_ban_video_SolarWinds.md`: kịch bản video.
- `Mau_dung_video_SolarWinds/` (`dung_video.py`, `khung_hinh.py`): mã dựng video.

## v1.1 – Hoàn thiện bộ nộp (23/12/2026, `aa40f56`)

- Báo cáo chuyển thành `01_Bao_cao_SolarWinds.docx` và thêm bản `.pdf` (39 trang).
- Slide đổi tên thành `02_Trinh_bay_SolarWinds.pptx`.
- Thêm phụ lục kỹ thuật `06_Phu_luc_ky_thuat/` và bản nén `06_Phu_luc_ky_thuat_SolarWinds.zip`:
  - dữ liệu log tổng hợp, script kiểm chứng giả thuyết H1, nhật ký, ảnh chụp kết quả;
  - sơ đồ SVG kiến trúc sáu tầng;
  - phiếu phân công.
- Thêm `07_Phieu_phan_cong_va_danh_gia_cheo_IN_VA_KY.docx`.
- Thêm thư mục `Long_tieng/`: kịch bản lồng tiếng, 36 đoạn ghi âm, mốc thời gian, nhạc nền, script ghép giọng, video tắt tiếng để thu âm.
- Video demo cập nhật bản có lồng tiếng; bỏ `05_Kich_ban_video_SolarWinds.md` (nội dung chuyển sang `Long_tieng/Kich_ban_long_tieng.md`).

## v1.2 – Cập nhật slide (23/12/2026, `3bfda4f`)

- Cập nhật `02_Trinh_bay_SolarWinds.pptx` (24 slide, có nhúng video).

---

## v2.0 – Đợt chỉnh sửa theo góp ý chuyên môn (23/12/2026)

Mục tiêu: sửa tên trường, làm rõ cơ chế cốt lõi của vụ SolarWinds (chuỗi cung ứng qua hệ thống build, cách SUNBURST ẩn mình, Golden SAML) và giữ mọi tệp thống nhất với nhau.

Quyết định đã chốt trước khi sửa:
- Tên trường đúng: **Phân hiệu Trường Đại học Thủy Lợi**.
- Video theo phương án 1: giữ thời lượng 4:45 và toàn bộ lời thoại đã thu, chỉ sửa phần hình.

### Giai đoạn 0 – Sao lưu (`7009165`)

- Lưu bản slide trước khi chỉnh sửa để có thể so sánh hoặc khôi phục.

### Giai đoạn 1 – Slide (`24358ab`)

`02_Trinh_bay_SolarWinds.pptx`: tăng từ 24 lên 28 slide.

- Slide 1: sửa tên trường thành "Phân hiệu Trường Đại học Thủy Lợi".
- **Thêm 4 slide mới:**
  - Slide 5 – Toàn cảnh luồng tấn công: sơ đồ 8 bước từ hệ thống build đến hộp thư.
  - Slide 8 – SUNBURST ẩn mình: 6 đặc điểm (ngủ chờ 12–14 ngày, kiểm tra danh sách chặn, DGA dưới avsvmcloud[.]com, chọn nạn nhân qua CNAME, giả giao thức Orion Improvement Program, kill switch).
  - Slide 12 – Golden SAML: đánh cắp chứng thư ký token AD FS để giả mạo đăng nhập cloud.
  - Slide 27 – Thuật ngữ: 16 thuật ngữ chính.
- **Làm lại 4 slide:**
  - Slide 3: dải thời gian khoảng 9 tháng và ghi chú MTTD.
  - Slide 4: phễu 33.000 → dưới 18.000 → 9 cơ quan liên bang và dưới 100 doanh nghiệp.
  - Slide 6: chuỗi 7 bước Kill Chain dạng mũi tên.
  - Slide 24: 3 thẻ "Cổng nghiệm thu".
- Đánh lại số trang và bổ sung ghi chú thuyết trình cho các slide mới.
- Bảng đối chiếu số slide cũ → mới:

  | Slide cũ | Slide mới |
  |---|---|
  | 1–4 | 1–4 |
  | (mới) | 5 |
  | 5 | 6 |
  | 6 | 7 |
  | (mới) | 8 |
  | 7–9 | 9–11 |
  | (mới) | 12 |
  | 10–23 | 13–26 |
  | (mới) | 27 |
  | 24 | 28 |

### Giai đoạn 2 – Video (`9232930`)

`04_Video_demo_SolarWinds_SUNBURST.mp4` và `Long_tieng/Video_tat_tieng_de_thu_am.mp4`: dựng lại phần hình, giữ nguyên 4:45, 4 chương, 1920×1080 và toàn bộ 36 câu lồng tiếng.

- Cảnh chuỗi cung ứng: thêm nhãn "SUNSPOT chèn SUNBURST", sự kiện "SUNSPOT chèn mã khi build" và nguồn điều tra của CrowdStrike/SolarWinds (11/01/2021).
- Cảnh cài đặt: thêm "SUNBURST ngủ chờ 12–14 ngày" và ghi chú "Chữ ký chỉ bảo vệ gói từ lúc ký, không chứng minh mã trước khi ký là sạch".
- Cảnh kết nối ra ngoài: thêm thông tin vụ thật về DGA dưới avsvmcloud[.]com.
- Cảnh rủi ro: thêm băng thông báo Golden SAML.
- Cảnh danh tính: thêm dấu hiệu phát hiện (phiên cloud không có đăng nhập tương ứng ở AD FS) và biện pháp theo CISA AR21-134A (thay chứng thư ký token, đặt lại krbtgt hai lần).
- `Mau_dung_video_SolarWinds/khung_hinh.py`: dùng font Windows (Segoe UI/Consolas) khi máy không có font macOS. Chữ trong video vì vậy đổi từ Avenir sang Segoe UI.
- Đã thay video nhúng trong slide (nay là slide 19) và ảnh xem trước.
- Kiểm tra: đủ 36/36 câu, độ lớn âm thanh -16,1 LUFS như bản cũ.

### Giai đoạn 3 – Báo cáo (`aaa878c`)

`01_Bao_cao_SolarWinds.docx` và `.pdf`: tăng từ 39 lên 43 trang.

- **Thêm mục 2.4 "Toàn cảnh luồng tấn công và cơ chế SUNBURST":**
  - 2.4.1 Tám bước từ hệ thống build đến hộp thư, kèm Hình 1 mới (sơ đồ luồng tấn công).
  - 2.4.2 Sáu đặc điểm giúp SUNBURST ẩn mình.
- Các mục sau được đánh số lại: 2.4.x → 2.5.x, 2.5 → 2.6.
- Thêm đoạn giải thích Golden SAML ngay sau phần nói về niềm tin SAML.
- Sơ đồ phòng thủ sáu tầng cũ đổi thành **Hình 2**; đã cập nhật chú thích, danh mục hình, Bảng A3 và Bảng C1.
- Viết lại đoạn 1–2 của phần Tóm tắt.
- Thêm **Danh mục từ viết tắt** (26 mục).
- Sửa 3 đường dẫn tài liệu tham khảo bị hỏng.
- Bảng C1 cập nhật số slide mới của từng thành viên.
- Cập nhật lại mục lục, danh mục hình và số trang; xuất lại PDF.

### Giai đoạn 4 – Các tệp liên quan (`215f711`)

- **Phiếu phân công** (`07_...docx` và bản trong `06_Phu_luc_ky_thuat/phan_cong/`):
  - Số slide mới:
    - Nguyễn Minh Huy: slide 1, 17–19, 21, 24–25 (7 slide).
    - Nguyễn Minh Tân: slide 2–14, 26–28 (16 slide).
    - Nguyễn Thị Thanh Mai: slide 15–16, 20, 22–23 (5 slide).
  - Số mục mới: 2.5.1–2.5.6, 2.5.7, 2.6. Thêm mục 2.4 và Hình 1 vào phần của Tân. Hình 1 → Hình 2 ở phần của Mai.
  - Tên trường ở đầu phiếu: "PHÂN HIỆU TRƯỜNG ĐẠI HỌC THỦY LỢI".
- **Phụ lục kỹ thuật:**
  - Đổi tên sơ đồ thành `so_do/hinh2_kien_truc_sau_tang.svg`; README trỏ đúng Hình 2 và thêm hướng dẫn chạy trên Windows.
  - `kiem_chung_phat_hien.py`: tự chuyển đầu ra sang UTF-8, sửa lỗi `UnicodeEncodeError` khi in tiếng Việt trên Windows. Kết quả không đổi: TP 3, FP 1, FN 1, TN 3; Precision 75%, Recall 75%; 8/8 ca và 4/4 ca biên.
  - Thêm `.gitattributes` giữ kiểu xuống dòng LF, để thư mục giống từng byte với bản zip và mã SHA-256 dữ liệu khớp với nhật ký.
  - Đóng gói lại `06_Phu_luc_ky_thuat_SolarWinds.zip`.
- **Bảng tính Excel:** đã rà soát, không cần sửa (không chứa tên trường, số mục, số hình hay số slide).
- **Kiểm tra chéo:** báo cáo, slide và phiếu khớp nhau về số liệu (18.000; 33.000; ALE 4,90 → 1,37; 96,11%), MSSV, lớp, GVHD và tên trường.

---

## v2.1 – Căn cứ pháp lý và chuẩn định lượng rủi ro (24/12/2026, _chưa commit_)

Người thực hiện: Nguyễn Thị Thanh Mai (phần phụ trách: mục pháp lý, slide 15–16, 20, 22–23; bảng tính rủi ro).

Mục tiêu: bổ sung căn cứ pháp lý cho phần khuyến nghị và làm rõ cơ sở chuẩn mực cho các tham số định lượng rủi ro (ALE/ARO/SLE), bổ sung thêm hai nguồn chuẩn bên cạnh NIST SP 800-30.

> **Lưu ý:** các thay đổi dưới đây đã sửa trong tệp nhưng **chưa commit**. Sau khi commit, cập nhật lại cột Commit trong bảng tổng quan và tiêu đề mục này.

### Báo cáo `01_Bao_cao_SolarWinds.docx` và `.pdf`

- **Pháp lý:** cập nhật **Bảng 14** phần căn cứ pháp lý.
- **Mục 4.2** – bổ sung hai nguồn chuẩn cho ước lượng tần suất/thiệt hại (ARO, ALE):
  - **ENISA (2012)** – phương pháp đánh giá rủi ro.
  - **NIST IR 8286A Rev. 1 (2025)** – gắn kết rủi ro an ninh mạng với rủi ro doanh nghiệp.
  - Giữ **NIST SP 800-30** ở mục 2.6 (và slide 14) làm khung tham chiếu chính; hai nguồn trên là bổ trợ.
- **Danh mục tài liệu tham khảo:** thêm mục ENISA (2012) và NIST IR 8286A Rev. 1 (2025) theo APA 7.

### Slide `02_Trinh_bay_SolarWinds.pptx`

- **Slide 20** – cập nhật nội dung căn cứ pháp lý khớp với Bảng 14.
- **Slide 22** – bổ sung ENISA và NIST IR 8286A làm nguồn chuẩn cho tham số định lượng rủi ro.

### Bảng tính `03_Bang_tinh_rui_ro_SolarWinds.xlsx`

- Sheet **Hướng dẫn**: ghi rõ nguồn chuẩn (ENISA 2012, NIST IR 8286A Rev. 1 2025) bên cạnh SP 800-30 cho các tham số SLE/ARO/ALE. Công thức và kết quả (ALE 4,90 → 1,37; ROSI 96,11%) không đổi.

### Phụ lục kỹ thuật

- `06_Phu_luc_ky_thuat/so_do/hinh2_kien_truc_sau_tang.svg`: chỉnh lại mũi tên của **Hình 2** (sơ đồ phòng thủ sáu tầng).
- Đóng gói lại `06_Phu_luc_ky_thuat_SolarWinds.zip` cho khớp.

---

## Việc còn lại sau v2.0

- [ ] In lại và ký lại phiếu `07_Phieu_phan_cong_va_danh_gia_cheo_IN_VA_KY.docx` vì nội dung đã đổi.
- [ ] Nhóm xác nhận lại phân công slide (Nguyễn Minh Tân đang phụ trách 16/28 slide).
- [ ] Bổ sung trích dẫn riêng cho câu về kill switch trong báo cáo (thông báo của FireEye).
