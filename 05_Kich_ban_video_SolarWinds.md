# Kịch bản dựng video SolarWinds/SUNBURST

Bản tham chiếu [05_Video_demo_SolarWinds_SUNBURST.mp4](05_Video_demo_SolarWinds_SUNBURST.mp4) · **4:45 · 1920 × 1080 · 24 fps**. Video tiếng Việt dành cho giảng viên môn Bảo mật hệ thống thông tin. Cảnh lịch sử minh họa vụ SolarWinds ở mức khái niệm. Minh Hải, tên máy, tên miền và nhật ký là giả lập.

## Cách chỉnh sửa

- Sửa nội dung ở cột **Lời thoại** để đổi giọng đọc và phụ đề của bản dựng sau. Giữ nguyên mã cảnh, mốc thời gian và các ngắt `<br>` phân đoạn giọng đọc. Mỗi đoạn nên vừa một hoặc hai dòng phụ đề.
- Hai cột **Hình ảnh hoặc thao tác** và **Chữ hiển thị** ghi lại bố cục của bản hiện tại. Nếu cần đổi chữ trong giao diện minh họa, sửa chuỗi hiển thị tương ứng trong [mẫu khung hình](Mau_dung_video_SolarWinds/khung_hinh.py). Giữ vị trí và kích thước khung để dùng lại bố cục.
- Dựng bản mới bằng lệnh dưới đây từ thư mục chứa tệp này. Mẫu dùng Python 3 với Pillow, FFmpeg và giọng tiếng Việt Linh của macOS.

```sh
python3 Mau_dung_video_SolarWinds/dung_video.py
```

Lệnh đọc bảng bên dưới và xuất `05_Video_demo_SolarWinds_SUNBURST_cap_nhat.mp4`. Dùng `--output` để đặt tên khác.

## Mẫu bố cục

| Thành phần | Cách thể hiện |
|---|---|
| Khung hình | 16:9. Khung thiết kế 1600 × 900 được xuất Full HD. Nền xanh đen `#0A1321`, lưới mờ, thẻ xanh đậm và đường viền `#31465D`. |
| Đầu màn hình | Tên chủ đề và tiêu đề cảnh bên trái. Nhãn **Mô phỏng** màu hổ phách ở góc trên phải trong cả 16 cảnh. Cảnh mở đặt tiêu đề Máy chủ Orion ở giữa, ngay trên thẻ trình cài đặt. |
| Vùng minh họa | Sơ đồ trái sang phải, giao diện SOC dạng thẻ, nhật ký dạng bảng. Luồng ra và đường quản trị dùng mũi tên riêng. Nét đứt biểu thị nguy cơ, dấu × tại điểm chặn. |
| Màu trạng thái | Xanh lam `#8AB9FF` cho luồng và nhãn, hổ phách `#FFD187` cho bất thường hoặc nguy cơ, đỏ nhạt `#FFA39B` cho luồng bị chặn, xanh bạc hà `#77E7BF` cho trạng thái hợp lệ và biện pháp đang có hiệu lực. |
| Chữ và chân màn hình | Avenir Next cho tiêu đề, nội dung và phụ đề. Menlo cho tên máy, tên miền trong bảng và thời gian. Phụ đề căn giữa phía trên thanh tiến trình bốn chương. |
| Cảnh đối chiếu | Hai bảng cân xứng, trước phòng thủ bên trái và sau phòng thủ bên phải. Giữ ba hàng theo thứ tự kết nối ra ngoài, cảnh báo SOC, đường tới vùng danh tính. |

## Mốc chương

| Thời gian | Chương |
|---|---|
| 0:00–1:40 | Mô phỏng cuộc tấn công |
| 1:40–3:20 | Phát lại với phòng thủ |
| 3:20–4:15 | Ứng cứu và phục hồi |
| 4:15–4:45 | So sánh kết quả |

## Nhật ký dùng chung

Hai lượt phát dùng nguyên hai dòng bên dưới. Truy vấn được ghi tại DNS nội bộ. Quyết định chặn trong lượt phòng thủ xuất hiện ở lần thử kết nối ra ngoài sau truy vấn.

```text
09:00:00  MH-ORION-01  Nạp thư viện  mh-telemetry.dll      Bất thường
09:12:00  MH-ORION-01  Truy vấn DNS  sync.minhhai.example   Ngoài chính sách
```

## Kịch bản từng cảnh

| Mã cảnh | Mốc thời gian | Hình ảnh hoặc thao tác | Chữ hiển thị | Lời thoại |
|---|---|---|---|---|
| `open` | 0:00–0:12 | Mở thẳng vào máy chủ Orion. Thanh tiến trình chạy từ gần hoàn tất đến 100%, dấu chữ ký hợp lệ hiện trên trình cài đặt. | **Máy chủ Orion**<br>Trình cài đặt Orion · Chữ ký hợp lệ · Đã cài bản cập nhật | Máy chủ Orion vừa cài một bản cập nhật có chữ ký số hợp lệ.<br>Điều gì có thể xảy ra tiếp theo? |
| `supply` | 0:12–0:35 | Ba khối nối tiếp. Gắn SUNBURST vào bản dựng và bản cập nhật, rồi hiện dấu ký số, sau đó đưa gói qua kênh chính thức tới máy chủ khách hàng. | **Gói cập nhật mang theo SUNBURST**<br>Quy trình tạo bản phát hành SolarWinds → Bản cập nhật Orion → Máy chủ khách hàng<br>SUNBURST vào bản dựng · Ký gói cập nhật · Phân phối qua kênh chính thức | Năm hai nghìn không trăm hai mươi, SUNBURST đã có mặt trong bản dựng Orion trước khi SolarWinds ký và phân phối bản cập nhật.<br>Thành phần này đi cùng gói cập nhật qua kênh phát hành chính thức đến máy chủ khách hàng. |
| `install` | 0:35–0:53 | Phóng vào trình cài đặt Orion của Minh Hải, điền tên máy và cho thanh tiến trình chạy tới 100%. | **Bản cập nhật đến Minh Hải**<br>Minh Hải · MH-ORION-01<br>Chữ ký hợp lệ · Đã cài bản cập nhật | Tại doanh nghiệp giả định Minh Hải, máy chủ nhận và cài gói.<br>Chữ ký hợp lệ xác nhận bên ký và cho thấy nội dung gói vẫn nguyên vẹn kể từ lúc ký. |
| `logs` | 0:53–1:16 | Mở nhật ký tổng hợp. Hiện dòng nạp thư viện, nhảy đồng hồ từ 09:00 tới 09:12 rồi hiện truy vấn DNS. Hàng đợi SOC giữ nguyên. | **Hai sự kiện trên cùng máy chủ**<br>Hai bản ghi ở mục Nhật ký dùng chung<br>Chưa có cảnh báo từ hai sự kiện | Orion nạp một thư viện được đánh dấu bất thường.<br>Mười hai phút sau, nhật ký DNS nội bộ ghi nhận truy vấn tới một tên miền ngoài chính sách từ cùng máy.<br>SOC chưa có cảnh báo từ hai dòng nhật ký này. |
| `outbound` | 1:16–1:29 | Cho mũi tên đi từ Orion qua cổng mạng đến đích bên ngoài. Xung chuyển động trên đoạn sau cổng. | **Kết nối ra ngoài đi qua**<br>MH-ORION-01 → Cổng mạng → sync.minhhai.example<br>Luồng ra chưa giới hạn · Kết nối đi qua | Khi máy chủ thử kết nối tới đích ngoài, luồng đi qua cổng mạng.<br>Ở lượt này, Minh Hải chưa giới hạn các đích được phép kết nối. |
| `risk` | 1:29–1:40 | Vẽ mũi tên nét đứt từ vùng Orion tới vùng quản trị danh tính để biểu thị đường lan truyền có thể xảy ra. | **Đường tới vùng quản trị danh tính**<br>Vùng Orion ⇢ Vùng quản trị danh tính<br>Nguy cơ nếu quyền quá rộng | Nếu Orion có quyền quá rộng, sự cố có thể lan tới vùng quản trị danh tính.<br>Nét đứt biểu thị nguy cơ đó. |
| `replay` | 1:40–1:56 | Quay lại cùng trình cài đặt và cùng máy chủ. Giữ bố cục cảnh cài đặt để người xem đối chiếu. | **Phát lại cùng bản cập nhật**<br>Minh Hải · Sau khi áp dụng phòng thủ<br>MH-ORION-01 · Chữ ký hợp lệ | Ta quay lại thời điểm cài bản cập nhật.<br>Vẫn là máy chủ này, vẫn là gói có chữ ký hợp lệ.<br>Lần này Minh Hải đã áp dụng các biện pháp phòng thủ. |
| `block` | 1:56–2:20 | Phát lại hai dòng nhật ký từ cảnh logs. Thẻ cảnh báo bật khi dòng DNS xuất hiện. Khi máy thử kết nối ra ngoài, đánh dấu chặn ở cổng mạng. | **Chặn kết nối tại cổng mạng**<br>Hai bản ghi ở mục Nhật ký dùng chung<br>Cảnh báo mới cho SOC · Kết nối bị chặn · Đích chưa được phê duyệt | Hai sự kiện xuất hiện lại.<br>Truy vấn vẫn được ghi ở DNS nội bộ.<br>Ngay khi máy chủ thử kết nối ra ngoài, cổng mạng đối chiếu đích với danh sách đã phê duyệt.<br>Đích này nằm ngoài danh sách, nên kết nối bị chặn tại cổng. |
| `siem` | 2:20–2:46 | Tô sáng cùng tên máy ở hai dòng. Đặt 09:00 và 09:12 trên trục 30 phút rồi nối sang thẻ cảnh báo. | **SIEM ghép hai sự kiện**<br>Tương quan sự kiện trên MH-ORION-01<br>Cách nhau 12 phút · Cửa sổ tương quan 30 phút<br>Cảnh báo MH-014 · Chờ SOC kiểm tra | Khi dòng DNS xuất hiện, SIEM tìm thấy sự kiện nạp thư viện trên cùng máy.<br>Hai sự kiện cách nhau mười hai phút, nằm trong cửa sổ ba mươi phút.<br>SIEM ghép chúng thành một cảnh báo và đưa vào hàng đợi để SOC kiểm tra. |
| `segment` | 2:46–3:20 | Cho yêu cầu quản trị giả định chạy theo nét đứt rồi dừng ở ranh giới hai vùng. Mở thẻ quyền tài khoản dịch vụ Orion. | **Giới hạn đường quản trị danh tính**<br>Ranh giới phân đoạn · Luồng quản trị bị chặn<br>Quyền tối thiểu · Chỉ cấp quyền giám sát cần thiết<br>Quản trị danh tính · Chưa được cấp | Khi đường truy cập tới vùng danh tính hiện lên, phân đoạn mạng chặn luồng quản trị tại ranh giới.<br>Tài khoản dịch vụ Orion cũng chỉ có quyền cần cho việc giám sát.<br>Quyền quản trị danh tính nằm ngoài phạm vi được cấp. |
| `verify` | 3:20–3:34 | Mở hồ sơ cảnh báo. Lần lượt làm sáng các thẻ nhật ký máy chủ, DNS và bản ghi cổng mạng, rồi nhấn mạnh tên máy trùng khớp. | **SOC xác minh cảnh báo**<br>Cảnh báo MH-014 · MH-ORION-01<br>Nhật ký máy chủ · Nhật ký DNS · Bản ghi cổng mạng | Nhân viên SOC mở cảnh báo và đối chiếu nhật ký máy chủ, nhật ký DNS và quyết định chặn tại cổng mạng.<br>Các bản ghi đều trỏ về cùng một máy. |
| `isolate` | 3:34–3:48 | Chuyển trạng thái máy chủ sang đã cô lập. Lần lượt hiện thẻ bản sao nhật ký và kho bằng chứng. | **Cô lập máy chủ và bảo toàn nhật ký**<br>MH-ORION-01 · Đã cô lập<br>Bản sao nhật ký · Kho bằng chứng | SOC cô lập máy chủ Orion và bảo toàn nhật ký để điều tra.<br>Bản sao được đưa vào kho bằng chứng trước khi nhóm kỹ thuật khôi phục hệ thống. |
| `identity` | 3:48–4:05 | Làm sáng ba thẻ rà soát danh tính. Hiện tham chiếu CISA AR21-134A ở cuối khung nội dung. | **Rà soát hệ thống danh tính**<br>Đăng nhập bất thường · Thay đổi đặc quyền · Phạm vi ảnh hưởng | SOC kiểm tra đăng nhập bất thường và thay đổi đặc quyền ở hệ thống danh tính.<br>Cần rà soát các hệ thống liên quan trước khi đóng sự cố vì dấu vết xâm nhập có thể nằm ngoài máy chủ Orion. |
| `restore` | 4:05–4:15 | Lần lượt hiện nguồn cài sạch, bước dựng lại trong vùng cô lập và bước kiểm tra trước khi kết nối lại. | **Khôi phục Orion từ nguồn sạch**<br>Nguồn cài sạch · Dựng lại Orion · Kết nối lại<br>Đã kiểm tra hoạt động · Kết nối lại có kiểm soát | Nhóm kỹ thuật dựng lại Orion từ bộ cài sạch đã kiểm chứng, rồi kiểm tra hoạt động trước khi kết nối lại. |
| `compare` | 4:15–4:34 | Đặt hai bảng trước và sau phòng thủ cạnh nhau, mỗi bảng có ba hàng theo cùng thứ tự. | **Minh Hải trước và sau phòng thủ**<br>Kết nối ra ngoài · Đi qua cổng mạng / Bị chặn tại cổng mạng<br>Cảnh báo SOC · Chưa có từ hai sự kiện / Có cảnh báo để SOC kiểm tra<br>Đường tới vùng danh tính · Có nguy cơ nếu quyền quá rộng / Phân đoạn mạng và quyền tối thiểu | Trước phòng thủ, kết nối đi qua, SOC chưa có cảnh báo từ hai sự kiện, và quyền rộng có thể mở đường tới vùng danh tính.<br>Sau phòng thủ, kết nối bị chặn, SOC có cảnh báo, và đường quản trị bị giới hạn. |
| `close` | 4:34–4:45 | Giữ nguyên hai bảng. Bật ba chỉ báo ở cột sau phòng thủ và giữ nhãn Mô phỏng đến khung hình cuối. | **Minh Hải trước và sau phòng thủ**<br>Giữ kết quả đối chiếu ba hàng của cảnh trước | Ngay cả khi bản cập nhật đã được cài, doanh nghiệp vẫn có thể phát hiện hành vi bất thường và giới hạn phạm vi ảnh hưởng. |


## Nguồn tham chiếu

- Báo cáo điều tra về SUNBURST xuất hiện trong bản dựng Orion. [Công bố của SolarWinds](https://www.sec.gov/Archives/edgar/data/1739942/000173994221000015/swi-20210111.htm)
- Việc ký số các bản dựng Orion bị ảnh hưởng. [Thông báo chữ ký số của SolarWinds](https://www.solarwinds.com/sa-overview/new-digital-certificate)
- Rà soát hệ thống liên quan và vùng quản trị danh tính khi ứng cứu. [Hướng dẫn CISA AR21-134A](https://www.cisa.gov/sites/default/files/publications/AR21-134A_Remediating_Networks_Affected_by_the_SolarWinds_and_Active_Directory_M365_Compromise.pdf)
