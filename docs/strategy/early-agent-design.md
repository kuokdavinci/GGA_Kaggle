# Thiết kế agent giai đoạn đầu

Tài liệu này chuyển quan sát về game thành taxonomy và cấu trúc agent có thể kiểm chứng. Taxonomy ở đây phục vụ thiết kế policy; nó không phải danh sách genre chính thức của 32 game.

## 1. Phạm vi và giả định

Benchmark có 32 game theo chuỗi thời gian thực. Bốn game luyện tập được công khai; danh sách game thi đấu đầy đủ không được công khai. Trang benchmark ghi “hơn 10 genre”; Kaggle nêu một số ví dụ nhưng không công bố taxonomy đầy đủ.

GARC có một shelf công khai hữu ích để nghiên cứu game, controls và mechanic. Tuy vậy, các game trong hunted list chỉ là ứng viên do nhóm GARC điều tra; trang này ghi rõ chưa xác nhận game nào nằm trong hidden set. Dùng nó làm nguồn tham khảo cho archetype, không dùng làm ground truth về bộ game thi đấu. Xem [Taxonomy game và đối chiếu GARC](../research/game-archetypes-garc-shelf.md).

Nguồn:

- [Benchmark: cách hoạt động](https://generalistgaming.org/benchmark/)
- [Kaggle: Overview](https://www.kaggle.com/competitions/generalist-gaming-agent/overview)
- [Kaggle: Data và protocol](https://www.kaggle.com/competitions/generalist-gaming-agent/data)
- [GARC Games — Kaggle shelf](https://garc.logarb.com/games.html?shelf=kaggle#kit)

Không dùng bốn game mẫu hoặc GARC hunted list để khẳng định phân bố của toàn bộ 32 game. Dùng chúng để tạo giả thuyết, rồi kiểm tra khả năng khái quát trên game khác.

## 2. Tách genre, cơ chế và điều khiển

Mỗi game cần ít nhất ba nhãn độc lập:

| Trường | Câu hỏi cần trả lời | Ví dụ |
|---|---|---|
| Genre/tag | Tác giả hoặc nền tảng gọi game này là gì? | action, roguelike, RTS, racing |
| Cơ chế chơi | Người chơi cần làm gì để tăng tiến độ hoặc tránh thua? | né đạn, đi theo đường, quản lý tài nguyên, xây phòng thủ |
| Control profile | Agent gửi thao tác gì và thao tác kéo dài ra sao? | 4 phím hướng; phím hướng + jump/dash; WASD + chuột ngắm/bắn; click + hotkey |

Các nhãn genre có thể chồng lấn. Genre tạo prior để chọn policy thử nghiệm; mechanic và control profile mới quyết định cách hành động. Ví dụ, một game platformer có thể yêu cầu bấm nhảy theo nhịp, nhưng không phải mọi platformer đều là rhythm game.

## 3. Mô hình ánh xạ hành động

Giữ ba lớp tách biệt:

1. **Ý định ngữ nghĩa:** move, aim, fire, jump, dash, interact, dig, build.
2. **Binding theo game:** ánh xạ ý định sang phím hoặc chuột dựa trên mô tả controls của game.
3. **Lệnh GGA:** chuyển binding sang tool và tham số theo protocol của Kaggle.

Ví dụ: move_left có thể ánh xạ thành ArrowLeft ở một game và A ở game khác. Space có thể là jump, fire, interact hoặc pause; không gán nghĩa chỉ từ genre.

Jev có action space cố định riêng của decision model. Có thể dùng ý tưởng “action catalog” của Jev để chuẩn hóa lựa chọn nội bộ; đầu ra cuối cùng vẫn phải tuân protocol trong Kaggle Data. Nếu dùng Jev-style IDs, cần adapter từ ID sang GGA tool/action và chỉ bật hành động phù hợp với controls của game hiện tại.

### Thuộc tính cần lưu cho mỗi action

- Loại input: key, key combination, mouse move, click, drag, wait hoặc sequence.
- Trạng thái: nhấn một lần, giữ, key-down/key-up.
- Thời lượng hoặc tọa độ nếu tool cần.
- Binding được nêu trong brief hay đã được kiểm chứng bằng thử nghiệm.
- Confidence và kết quả quan sát sau hành động.

## 4. Kiến trúc Reviewer → Coach + Actor

Đây là ba vai trò chức năng, không bắt buộc phải là ba model độc lập.

| Vai trò | Tần suất | Trách nhiệm | Đầu ra |
|---|---|---|---|
| **Reviewer** | Khởi tạo; có thể tiếp tục phân tích nền | Trích xuất mục tiêu, controls, HUD, điều kiện thua, mechanic; nêu giả thuyết và phần chưa rõ | GameSpec gồm objective, control profile, state, confidence, evidence và policy mở đầu |
| **Coach** | Chậm, định kỳ hoặc theo sự kiện | Đọc tiến độ/tài nguyên; chọn mục tiêu ngắn hạn; quyết định khi nào đổi chiến thuật | Plan gồm goal, priorities và điều kiện đánh giá lại |
| **Actor** | Nhanh, mỗi quyết định | Chuyển state hiện tại và plan thành phím/chuột/sequence; kiểm tra hành động có tác dụng | Action gồm binding, duration và expected effect |

### Năm hướng năng lực

1. **Nhận diện luật và controls:** đọc brief, suy luận từ HUD, kiểm chứng binding bằng thử nghiệm an toàn.
2. **Theo dõi trạng thái:** nhận diện vị trí, tài nguyên, máu, địch, tiến độ và thay đổi giữa các frame.
3. **Lập chiến lược:** chọn mục tiêu, thứ tự ưu tiên và đánh đổi rủi ro/tài nguyên.
4. **Điều khiển hành động:** chọn input, nhấn/giữ, thời lượng, click hoặc sequence phù hợp.
5. **Đánh giá và thích nghi:** phát hiện đứng yên, mất máu, tiêu tài nguyên hoặc không tăng điểm; cập nhật policy và memory.

Một decision model có thể nằm bên trong Actor để xử lý phản xạ nhanh; Coach quyết định mục tiêu ở mức cao. Coach không nên phát từng phím ở mọi frame.

Benchmark chạy theo thời gian thực, không dừng game để agent suy nghĩ; score được chuẩn hóa theo tiến độ trong 10 phút. Vì vậy, Reviewer không nên chặn Actor 2–3 phút. Hãy để Reviewer phân tích song song trong khi Actor chạy policy thăm dò ít rủi ro. Coach có thể bắt đầu từ các quan sát đầu tiên và gọi lại khi có sự kiện như tụt máu, score đứng yên, đổi màn hoặc tài nguyên xuống thấp.

## 5. Archetype ban đầu từ bốn game luyện tập

| Archetype | Dấu hiệu trên màn hình | Control profile cần đọc | Policy khởi đầu |
|---|---|---|---|
| **Reactive movement / survival** — Off Line | Đường màu xanh, chướng ngại màu cam, vật phẩm hồi máu, thanh sức khỏe | Phím mũi tên; brief không nêu nút phụ | Giữ nhân vật trên đường, tránh ô cam, chỉ lệch hướng lấy ô xanh khi rủi ro hợp lý. Dùng đoạn di chuyển ngắn rồi kiểm tra lại. |
| **Movement + aim/fire** — Asteroid Capitalist | Tàu, địch, đạn, đợt tấn công và điểm/số tiền | WASD hoặc mũi tên để di chuyển; chuột để ngắm và bắn | Tách né tránh khỏi ngắm/bắn. Quan sát mật độ đạn và địch trước khi chọn thời lượng hành động. |
| **Dungeon navigation + resource trade-off** — Blarglike | Dungeon, đường đi, tường và chỉ số pin | Phím mũi tên; M tắt/mở âm thanh | Theo dõi vị trí, lối đi và pin. Va vào tường tốn pin nhưng có thể ảnh hưởng nutrient flow; kiểm tra lợi ích và chi phí trước khi kết luận. |
| **RTS / resource management** — CaveBots | Bản đồ căn cứ, tài nguyên, bot, công trình và mối đe dọa lên Core | Chuột hoặc mũi tên để pan camera; Q/W/E/R cho hành động được gợi ý; click trái để đào, click phải để di chuyển | Học vòng lặp tài nguyên → năng lượng/công trình → đơn vị/phòng thủ. Ưu tiên bảo vệ Core và kiểm tra sau mỗi chuỗi click/hotkey. |
| **Platformer / obstacle traversal** — archetype tham khảo | Góc nhìn ngang, nền tảng, khoảng trống, chướng ngại, nhân vật đang nhảy | Đọc brief để biết hướng di chuyển, jump, dash hoặc nút phụ thực sự có sẵn | Dùng thao tác ngắn quanh mép và lúc tiếp đất. Chỉ dùng dash/jump khi quan sát được trạng thái và thời điểm phù hợp. |

Mô tả gốc:

- [Asteroid Capitalist](https://garlov.itch.io/asteroid-capitalist)
- [Blarglike](https://alexandersshen.itch.io/blarglike)
- [CaveBots](https://quasilyte.itch.io/cavebots)
- [Off Line](https://dolorfox.itch.io/off-line)

Các archetype mở rộng từ thumbnail và đối chiếu các ứng viên GARC được ghi trong [tài liệu taxonomy và GARC shelf](../research/game-archetypes-garc-shelf.md). Trong đó có rhythm/timing, puzzle không gian, maze chase, Sokoban, tower defense và turn-based strategy. Đây là các giả thuyết tham khảo, không phải thành phần đã xác nhận của hidden set.

## 6. Quy trình nhận diện game mới

1. Đọc brief và trích xuất mục tiêu, controls, điều kiện thua, tài nguyên và chỉ số tiến độ.
2. Nhận diện góc nhìn, nhân vật/đối tượng, địa hình, địch/chướng ngại và HUD.
3. Tạo control profile riêng: phím, chuột, tổ hợp, nhấn/giữ và nút phụ.
4. Thử một thao tác ngắn, ít rủi ro; đối chiếu thay đổi hình ảnh hoặc HUD để kiểm tra binding.
5. Chọn archetype mechanic gần nhất, chạy policy ban đầu rồi cập nhật theo feedback.
6. Khi bắt đầu game mới, reset trạng thái riêng; chỉ giữ kinh nghiệm chung đã có bằng chứng.

Genre là prior, không phải bằng chứng rằng phím hoặc mechanic cụ thể có tồn tại.

## 7. Điểm chung cần xây trước

- Đọc mục tiêu và controls từ brief.
- Nhận diện vị trí, chướng ngại, tài nguyên, sức khỏe và tiến độ từ ảnh.
- Học quan hệ nhân quả giữa action và thay đổi trên màn hình.
- Chọn độ dài hành động phù hợp với tốc độ game và độ trễ model.
- Tách quyết định chiến lược chậm khỏi điều khiển phản xạ nhanh.
- Giữ state qua các quyết định trong game, đồng thời reset state riêng khi game mới bắt đầu.

## 8. Kế hoạch kiểm chứng

Trước khi đổi policy, chạy một starter notebook và lưu baseline. So sánh lần lượt:

1. Actor đơn.
2. Actor + Coach gọi theo sự kiện hoặc chu kỳ chậm.
3. Actor dùng decision model cho phản xạ nhanh + Coach cho chiến lược.

Với mỗi game, ghi:

| Metric | Dùng để trả lời |
|---|---|
| Score và score theo game | Policy có tạo tiến độ và khái quát được không? |
| Score tăng theo thời gian | Actor có đứng yên hoặc lặp hành động kém hiệu quả không? |
| Latency p50/p95 | Coach/Actor mất bao lâu để trả action? |
| Invalid actions | Binding hoặc tham số có sai không? |
| Action mix | Agent đang di chuyển, tương tác hay chờ quá nhiều? |
| Health/resource trend | Hành động đang giúp sống sót hay tiêu hao tài nguyên? |
| Số lần Coach đổi plan | Coach can thiệp đúng lúc hay gây nhiễu? |

Giữ nguyên starter, model và cấu hình khi so sánh. Mục tiêu vòng đầu là baseline tái lập được; chỉ giữ thành phần Coach nếu mức tăng score bù được độ trễ và chi phí suy luận.
