# Generalist Gaming Agent — Kaggle

Repo này lưu tài liệu thiết kế và hướng dẫn triển khai agent cho cuộc thi [Generalist Gaming Agent](https://www.kaggle.com/competitions/generalist-gaming-agent).

## Mục tiêu hiện tại

Mốc đầu tiên là chạy và submit một notebook starter gần như nguyên trạng để xác nhận toàn bộ luồng Kaggle hoạt động, nhận điểm baseline, rồi mới thay đổi chiến thuật. Baseline đầu tiên dùng để kiểm tra pipeline; chưa đại diện cho chiến lược cuối cùng.

## Tài liệu

- [Thiết kế agent ban đầu](docs/strategy/early-agent-design.md): phân biệt genre, cơ chế chơi, bộ điều khiển, tín hiệu nhận diện và chính sách hành động.
- [Nộp baseline đầu tiên](docs/submission/first-baseline.md): checklist từ việc chấp nhận rules đến khi xem điểm trên leaderboard.

## Nguyên tắc thiết kế

- Đọc controls cụ thể trong mô tả từng game; không suy luận phím chỉ từ genre.
- Tách ý định hành động, binding phím/chuột theo game, và lệnh gửi vào GGA harness.
- Đo kết quả riêng theo từng game mẫu trước khi kết luận một chiến thuật có khả năng tổng quát.
- Giữ nguyên baseline đầu tiên để có mốc so sánh trước mỗi thay đổi.
