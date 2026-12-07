# Thiết kế agent giai đoạn đầu

Tài liệu này biến quan sát về game thành một cách phân loại phục vụ thiết kế agent. Đây là taxonomy cơ chế và điều khiển; nó không phải danh sách genre chính thức của 32 game.

## 1. Phạm vi và giả định

Benchmark có 32 game theo chuỗi thời gian thực. Bốn game luyện tập được công khai; các game còn lại được giữ kín. Trang benchmark ghi “hơn 10 genre”; trang cuộc thi Kaggle ghi 10 genre và nêu một số ví dụ. Chưa có danh sách đầy đủ các genre hoặc game thi đấu.

Nguồn:

- [Benchmark: cách hoạt động](https://generalistgaming.org/benchmark/)
- [Kaggle: Overview](https://www.kaggle.com/competitions/generalist-gaming-agent/overview)
- [Kaggle: Data và protocol](https://www.kaggle.com/competitions/generalist-gaming-agent/data)

Vì vậy, không dùng bốn game mẫu để khẳng định phân bố của toàn bộ 32 game. Dùng chúng để tạo và kiểm tra những giả thuyết ban đầu về năng lực agent.

## 2. Tách genre, cơ chế và điều khiển

Mỗi game cần có ít nhất ba nhãn độc lập:

| Trường | Câu hỏi cần trả lời | Ví dụ |
|---|---|---|
| Genre/tag | Người tạo game hoặc nền tảng gọi game này là gì? | action, roguelike, RTS, racing |
| Cơ chế chơi | Người chơi cần làm gì để tăng tiến độ hoặc tránh thua? | né đạn, đi theo đường, quản lý tài nguyên, xây phòng thủ |
| Control profile | Agent gửi thao tác gì và thao tác kéo dài ra sao? | 4 phím hướng; phím hướng + jump/dash; WASD + chuột ngắm/bắn; click + hotkey |

Các nhãn genre có thể chồng lấn. Ví dụ CaveBots vừa được gắn tag RTS, automation, sandbox và tower defense. Vì thế, genre giúp chọn giả thuyết ban đầu; cơ chế và control profile mới quyết định policy cùng action adapter.

## 3. Mô hình ánh xạ hành động

Giữ ba lớp tách biệt:

1. **Ý định ngữ nghĩa:** move, aim, fire, jump, dash, interact, dig, build.
2. **Binding theo game:** ánh xạ ý định sang phím hoặc chuột dựa trên mô tả controls của game.
3. **Lệnh GGA:** chuyển binding sang tool và tham số theo protocol của Kaggle.

Ví dụ: ý định move_left có thể ánh xạ thành ArrowLeft ở một game và A ở game khác. Space có thể là jump, fire, interact hoặc pause; không được gán nghĩa chỉ từ genre.

Jev có một action space cố định riêng của decision model. Có thể dùng ý tưởng “action catalog” của Jev để chuẩn hóa lựa chọn nội bộ, nhưng đầu ra cuối cùng vẫn phải tuân theo protocol trong Kaggle Data. Nếu dùng Jev-style IDs, cần adapter từ ID sang GGA tool/action và chỉ bật các hành động phù hợp với controls của game hiện tại.

### Các thuộc tính cần lưu cho mỗi action

- Loại input: key, key combination, mouse move, click, drag, wait hoặc sequence.
- Trạng thái: nhấn một lần, giữ, key-down/key-up.
- Thời lượng hoặc tọa độ nếu tool cần.
- Binding đã được nêu trong brief hay mới được kiểm chứng bằng thử nghiệm.
- Confidence và kết quả quan sát sau hành động.

## 4. Các archetype ban đầu từ game mẫu

| Archetype | Dấu hiệu trên màn hình | Control profile cần đọc | Policy khởi đầu |
|---|---|---|---|
| **Reactive movement / survival** — Off Line | Đường màu xanh, chướng ngại màu cam, vật phẩm hồi máu, thanh sức khỏe | Phím mũi tên; mô tả game không nêu nút phụ | Giữ nhân vật trên đường, tránh ô cam, chỉ lệch hướng để lấy ô xanh khi rủi ro hợp lý. Bắt đầu bằng đoạn di chuyển ngắn rồi kiểm tra lại. |
| **Movement + aim/fire** — Asteroid Capitalist | Tàu, địch, đạn, đợt tấn công và điểm/số tiền | WASD hoặc phím mũi tên để di chuyển; chuột để ngắm và bắn | Tách né tránh khỏi ngắm/bắn. Giữ di chuyển khi có đe dọa; quan sát mật độ đạn và địch trước khi chọn thời lượng hành động. |
| **Dungeon navigation + resource trade-off** — Blarglike | Dungeon thay đổi, đường đi, tường và chỉ số pin | Phím mũi tên; M tắt/mở âm thanh | Theo dõi vị trí, lối đi và pin. Va vào tường tốn pin nhưng cũng ảnh hưởng đến nutrient flow; cần quan sát lợi ích và chi phí trước khi kết luận đó là lỗi. |
| **RTS / resource management** — CaveBots | Bản đồ căn cứ, tài nguyên, bot, công trình và mối đe dọa lên Core | Chuột hoặc phím mũi tên để pan camera; Q/W/E/R cho hành động được gợi ý; click trái để đào; click phải để di chuyển | Học vòng lặp tài nguyên → năng lượng/công trình → đơn vị/phòng thủ. Ưu tiên bảo vệ Core và kiểm tra kết quả sau mỗi chuỗi click/hotkey. |
| **Platformer / obstacle traversal** — genre được Kaggle nêu làm ví dụ, chưa phải một trong bốn game mẫu đã xác định | Góc nhìn ngang, nền tảng, khoảng trống, chướng ngại, nhân vật đang nhảy | Đọc brief để tìm hướng di chuyển, jump, dash hoặc nút phụ thực sự có sẵn | Dùng thao tác ngắn quanh mép và lúc tiếp đất. Chỉ dùng dash/jump khi quan sát được trạng thái và thời điểm phù hợp. |

Mô tả gốc của các game mẫu:

- [Asteroid Capitalist](https://garlov.itch.io/asteroid-capitalist)
- [Blarglike](https://alexandershen.itch.io/blarglike)
- [CaveBots](https://quasilyte.itch.io/cavebots)
- [Off Line](https://dolorfox.itch.io/off-line)

## 5. Quy trình nhận diện game mới

1. Đọc brief và trích xuất mục tiêu, controls, điều kiện thua, tài nguyên và chỉ số tiến độ.
2. Nhận diện góc nhìn, nhân vật/đối tượng, địa hình, địch/chướng ngại và HUD.
3. Tạo control profile riêng cho game: phím, chuột, tổ hợp phím, thao tác nhấn/giữ và nút phụ.
4. Thử một thao tác ngắn, ít rủi ro; đối chiếu thay đổi hình ảnh hoặc HUD để kiểm tra binding.
5. Chọn archetype cơ chế gần nhất, chạy policy ban đầu, rồi cập nhật theo feedback.
6. Khi bắt đầu game mới, reset trạng thái riêng của game; chỉ giữ lại kinh nghiệm chung đã có bằng chứng.

Genre là prior, không phải bằng chứng rằng phím hoặc cơ chế cụ thể có tồn tại.

## 6. Điểm chung cần xây trước

- Đọc mục tiêu và controls từ brief.
- Nhận diện vị trí, chướng ngại, tài nguyên, sức khỏe và tiến độ từ ảnh.
- Học quan hệ nhân quả giữa action và thay đổi trên màn hình.
- Chọn độ dài hành động phù hợp với tốc độ game và độ trễ model.
- Bảo toàn trạng thái qua các quyết định trong game, đồng thời reset khi game mới bắt đầu.

## 7. Kế hoạch kiểm chứng

Trước khi thay đổi policy, chạy một starter notebook và lưu baseline. Với mỗi game mẫu, ghi:

| Metric | Dùng để trả lời |
|---|---|
| Score | Agent có tạo tiến độ không? |
| Score theo game | Một policy có chỉ hợp một game không? |
| Latency p50/p95 | Agent suy luận mất bao lâu? |
| Refused/invalid actions | Binding hoặc tham số có sai không? |
| Action mix | Agent đang di chuyển, tương tác hay chờ quá nhiều? |
| Health/resource trend | Hành động đang giúp sống sót hay tiêu hao tài nguyên? |

So sánh thay đổi sau mỗi lần chỉnh policy với cùng một starter, model và cấu hình chạy. Mục tiêu vòng đầu là có baseline tái lập được, chưa phải tối ưu điểm.
