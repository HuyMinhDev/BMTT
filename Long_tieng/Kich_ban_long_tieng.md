# Kịch bản lồng tiếng – Video demo SolarWinds/SUNBURST

Dùng cho video `04_Video_demo_SolarWinds_SUNBURST.mp4` (4:45, 36 câu thoại). Video có **phụ đề chạy sẵn**, nên lời đọc cần giữ đúng câu chữ và vào đúng mốc để khớp phụ đề.

## Chuẩn bị

- **Thiết bị:** tai nghe có mic, hoặc điện thoại để cách miệng khoảng 15–20 cm. Phòng kín, tắt quạt và điều hòa, tránh phòng trống dễ vang.
- **Ứng dụng thu:** QuickTime Player (File → New Audio Recording), Voice Memos trên Mac/iPhone, hoặc Audacity. Định dạng nào cũng được: m4a, wav, mp3.
- **Tốc độ:** đọc tự nhiên, khoảng 3–4 tiếng/giây. Mỗi câu đều có dư chỗ: giọng AI cũ đọc chậm hơn người thật.
- **Thử trước:** thu thử câu 01, nghe lại xem âm lượng và tiếng ồn ổn chưa rồi mới thu tiếp.

## Cách đọc thuật ngữ

| Thuật ngữ | Gợi ý đọc |
|---|---|
| SolarWinds | Sô-la-uynz (đọc theo tiếng Anh) |
| SUNBURST | Sân-bớt |
| Orion | Ô-rai-ơn hoặc Ô-ri-ôn, chọn một cách và giữ nguyên |
| DNS | Đê-en-ét |
| SIEM | Xim |
| SOC | Sóc |

## Hai cách thu

**Cách A – Thu một lần cả video** (nhanh, cần đọc liền mạch)

1. Mở `Video_tat_tieng_de_thu_am.mp4` trên máy tính, đeo tai nghe, bật ghi âm trên điện thoại hoặc ứng dụng khác.
2. Vỗ tay một cái rồi bấm Play video. Khi **phụ đề hiện ra thì đọc câu đó**: phụ đề chính là màn hình nhắc chữ.
3. Lưu bản ghi vào `ban_ghi/toan_bo.m4a`. Nếu giọng bị lệch so với hình, chỉnh bằng tham số `--lech` (xem phần Ghép giọng).

**Cách B – Thu từng câu** (khuyến nghị: dễ thu lại câu sai, script tự căn mốc)

1. Mỗi câu thu thành một tệp, đặt tên đúng số câu: `01.m4a`, `02.m4a`, …, `36.m4a`, và để vào thư mục `ban_ghi/`.
2. Không cần canh giờ, không sợ lặng ở đầu hay cuối tệp: script tự cắt khoảng lặng và đặt câu đúng mốc phụ đề.
3. Mỗi câu chỉ cần ngắn hơn cột **Tối đa**. Nếu dài hơn, script tự tăng tốc tối đa ×1,2. Dài hơn nữa thì script báo câu cần thu lại.

## Lời đọc từng câu

Cột **Vào lúc** là thời điểm phụ đề câu đó hiện ra trong video. Cột **Tối đa** là độ dài lớn nhất của câu trước khi đến câu kế tiếp.

### Chương 1 – Mô phỏng cuộc tấn công (0:00–1:40)

**Cảnh `open` – Máy chủ Orion**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **01** | 0:00,1 | 6,0 s | Máy chủ Orion vừa cài một bản cập nhật có chữ ký số hợp lệ. | Mở đầu chậm, rõ ràng. |
| **02** | 0:06,3 | 5,6 s | Điều gì có thể xảy ra tiếp theo? | Lên giọng câu hỏi, gợi tò mò. |

**Cảnh `supply` – Gói cập nhật mang theo SUNBURST**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **03** | 0:12,3 | 11,2 s | Năm hai nghìn không trăm hai mươi, SUNBURST đã có mặt trong bản dựng Orion trước khi SolarWinds ký và phân phối bản cập nhật. | Giọng kể, trung tính. |
| **04** | 0:23,7 | 11,2 s | Thành phần này đi cùng gói cập nhật qua kênh phát hành chính thức đến máy chủ khách hàng. |  |

**Cảnh `install` – Bản cập nhật đến Minh Hải**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **05** | 0:35,4 | 5,8 s | Tại doanh nghiệp giả định Minh Hải, máy chủ nhận và cài gói. |  |
| **06** | 0:41,3 | 11,6 s | Chữ ký hợp lệ xác nhận bên ký và cho thấy nội dung gói vẫn nguyên vẹn kể từ lúc ký. |  |

**Cảnh `logs` – Hai sự kiện trên cùng máy chủ**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **07** | 0:53,4 | 5,0 s | Orion nạp một thư viện được đánh dấu bất thường. | Nhấn “bất thường”. |
| **08** | 0:58,5 | 9,7 s | Mười hai phút sau, nhật ký DNS nội bộ ghi nhận truy vấn tới một tên miền ngoài chính sách từ cùng máy. |  |
| **09** | 1:08,4 | 7,4 s | SOC chưa có cảnh báo từ hai dòng nhật ký này. | Hạ giọng, nhấn “chưa có cảnh báo”. |

**Cảnh `outbound` – Kết nối ra ngoài đi qua**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **10** | 1:16,3 | 5,6 s | Khi máy chủ thử kết nối tới đích ngoài, luồng đi qua cổng mạng. |  |
| **11** | 1:22,1 | 6,7 s | Ở lượt này, Minh Hải chưa giới hạn các đích được phép kết nối. |  |

**Cảnh `risk` – Đường tới vùng quản trị danh tính**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **12** | 1:29,3 | 6,8 s | Nếu Orion có quyền quá rộng, sự cố có thể lan tới vùng quản trị danh tính. | Nhấn “quá rộng”. |
| **13** | 1:36,3 | 3,6 s | Nét đứt biểu thị nguy cơ đó. |  |

### Chương 2 – Phát lại với phòng thủ (1:40–3:20)

**Cảnh `replay` – Phát lại cùng bản cập nhật**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **14** | 1:40,3 | 3,6 s | Ta quay lại thời điểm cài bản cập nhật. | Đổi nhịp: bắt đầu phần phòng thủ. |
| **15** | 1:44,1 | 5,4 s | Vẫn là máy chủ này, vẫn là gói có chữ ký hợp lệ. |  |
| **16** | 1:49,6 | 6,2 s | Lần này Minh Hải đã áp dụng các biện pháp phòng thủ. | Nhấn “đã áp dụng”, giọng tự tin hơn. |

**Cảnh `block` – Chặn kết nối tại cổng mạng**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **17** | 1:56,3 | 3,3 s | Hai sự kiện xuất hiện lại. |  |
| **18** | 1:59,8 | 4,6 s | Truy vấn vẫn được ghi ở DNS nội bộ. |  |
| **19** | 2:04,5 | 8,2 s | Ngay khi máy chủ thử kết nối ra ngoài, cổng mạng đối chiếu đích với danh sách đã phê duyệt. |  |
| **20** | 2:12,9 | 7,0 s | Đích này nằm ngoài danh sách, nên kết nối bị chặn tại cổng. | Nhấn “bị chặn”. |

**Cảnh `siem` – SIEM ghép hai sự kiện**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **21** | 2:20,3 | 7,5 s | Khi dòng DNS xuất hiện, SIEM tìm thấy sự kiện nạp thư viện trên cùng máy. |  |
| **22** | 2:28,0 | 6,5 s | Hai sự kiện cách nhau mười hai phút, nằm trong cửa sổ ba mươi phút. |  |
| **23** | 2:34,6 | 11,2 s | SIEM ghép chúng thành một cảnh báo và đưa vào hàng đợi để SOC kiểm tra. | Nhấn “một cảnh báo”. |

**Cảnh `segment` – Giới hạn đường quản trị danh tính**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **24** | 2:46,3 | 11,6 s | Khi đường truy cập tới vùng danh tính hiện lên, phân đoạn mạng chặn luồng quản trị tại ranh giới. | Sau câu này có khoảng nghỉ dài, cứ để im. |
| **25** | 2:58,1 | 9,7 s | Tài khoản dịch vụ Orion cũng chỉ có quyền cần cho việc giám sát. |  |
| **26** | 3:07,9 | 12,0 s | Quyền quản trị danh tính nằm ngoài phạm vi được cấp. | Đọc chậm, chốt ý. |

### Chương 3 – Ứng cứu và phục hồi (3:20–4:15)

**Cảnh `verify` – SOC xác minh cảnh báo**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **27** | 3:20,3 | 9,4 s | Nhân viên SOC mở cảnh báo và đối chiếu nhật ký máy chủ, nhật ký DNS và quyết định chặn tại cổng mạng. |  |
| **28** | 3:29,9 | 4,0 s | Các bản ghi đều trỏ về cùng một máy. | Nhấn “cùng một máy”. |

**Cảnh `isolate` – Cô lập máy chủ và bảo toàn nhật ký**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **29** | 3:34,3 | 6,2 s | SOC cô lập máy chủ Orion và bảo toàn nhật ký để điều tra. |  |
| **30** | 3:40,7 | 7,1 s | Bản sao được đưa vào kho bằng chứng trước khi nhóm kỹ thuật khôi phục hệ thống. |  |

**Cảnh `identity` – Rà soát hệ thống danh tính**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **31** | 3:48,3 | 6,4 s | SOC kiểm tra đăng nhập bất thường và thay đổi đặc quyền ở hệ thống danh tính. |  |
| **32** | 3:54,9 | 9,9 s | Cần rà soát các hệ thống liên quan trước khi đóng sự cố vì dấu vết xâm nhập có thể nằm ngoài máy chủ Orion. | Câu dài, ngắt hơi sau “sự cố”. |

**Cảnh `restore` – Khôi phục Orion từ nguồn sạch**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **33** | 4:05,3 | 9,5 s | Nhóm kỹ thuật dựng lại Orion từ bộ cài sạch đã kiểm chứng, rồi kiểm tra hoạt động trước khi kết nối lại. |  |

### Chương 4 – So sánh kết quả (4:15–4:45)

**Cảnh `compare` – Minh Hải trước và sau phòng thủ**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **34** | 4:15,3 | 9,9 s | Trước phòng thủ, kết nối đi qua, SOC chưa có cảnh báo từ hai sự kiện, và quyền rộng có thể mở đường tới vùng danh tính. | Ngắt hơi sau mỗi dấu phẩy. |
| **35** | 4:25,4 | 8,5 s | Sau phòng thủ, kết nối bị chặn, SOC có cảnh báo, và đường quản trị bị giới hạn. | Đọc nhanh hơn câu trước một chút, giọng tích cực. |

**Cảnh `close` – Minh Hải trước và sau phòng thủ**

| Câu | Vào lúc | Tối đa | Lời đọc | Ghi chú |
|---|---|---|---|---|
| **36** | 4:34,4 | 10,5 s | Ngay cả khi bản cập nhật đã được cài, doanh nghiệp vẫn có thể phát hiện hành vi bất thường và giới hạn phạm vi ảnh hưởng. | Câu kết, đọc chậm và chắc. |

## Ghép giọng vào video

Mở Terminal tại thư mục `Long_tieng` rồi chạy một trong các lệnh sau. Video mới được lưu thành `04_Video_demo_SolarWinds_SUNBURST_giong_that.mp4` ở thư mục chuyên đề; video gốc giữ nguyên.

```sh
cd Long_tieng
python3 ghep_giong.py --kiem-tra                       # Cách B: báo câu thiếu hoặc quá dài
python3 ghep_giong.py                                  # Cách B: ghép 01–36 trong ban_ghi/
python3 ghep_giong.py --mot-file ban_ghi/toan_bo.m4a   # Cách A
python3 ghep_giong.py --mot-file ban_ghi/toan_bo.m4a --lech=-0.5   # Cách A, giọng vào sớm hơn 0,5 giây
```

Ở cách A, `--lech` dương làm giọng vào **muộn** hơn, âm làm giọng vào **sớm** hơn. Đo nhanh: tiếng vỗ tay ở đầu bản ghi cách lúc bấm Play bao nhiêu giây thì đặt `--lech` bằng số âm tương ứng.

Script cần `ffmpeg` (máy đã có). Mỗi lần ghép đều tự lọc tiếng ù tần số thấp và chuẩn hóa âm lượng về −16 LUFS, mức nghe thoải mái trên loa lớp học.

## Nhạc nền và xử lý giọng

Mặc định script tự làm sạch giọng (giảm ồn, EQ, giảm xì, cân âm lượng, nén nhẹ, gate mềm, fade) và chèn bản nhạc ambient tự tạo `nhac_nen_tu_tao.m4a`. Nhạc tự hạ khoảng 6 dB khi có lời và luôn thấp hơn giọng khoảng 20 dB.

```sh
python3 ghep_giong.py --am-luong-nhac -30          # nhạc nhỏ hơn (mặc định -27)
python3 ghep_giong.py --am-luong-nhac -24          # nhạc to hơn một chút
python3 ghep_giong.py --nhac bai_khac.mp3          # dùng bản nhạc khác (tự lặp nếu ngắn)
python3 ghep_giong.py --khong-nhac                 # chỉ có giọng
python3 tao_nhac_nen.py                            # tạo lại nhạc nền tự sáng tác
```

Nếu dùng nhạc khác, chọn nhạc không bản quyền (ví dụ YouTube Audio Library) vì video sẽ được trình chiếu và nộp bài.

## Sau khi ghép

- Xem lại toàn bộ video một lượt, chú ý câu 24–26 (cảnh `segment`, có khoảng nghỉ dài) và câu 34–36.
- Khi đã ưng ý, dùng video mới thay cho `04_Video_demo_SolarWinds_SUNBURST.mp4` trong bộ nộp bài, nhớ giữ một bản sao video cũ.
- Lời đọc giống hệt phụ đề. Nếu muốn đổi câu chữ, phụ đề sẽ không khớp nữa và phải dựng lại video bằng `Mau_dung_video_SolarWinds/`.
