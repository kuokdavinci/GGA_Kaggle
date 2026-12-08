# Generalist Gaming Agent — Kaggle

Repo này lưu tài liệu thiết kế và hướng dẫn triển khai agent cho cuộc thi [Generalist Gaming Agent](https://www.kaggle.com/competitions/generalist-gaming-agent).

## Mục tiêu hiện tại

Mốc đầu tiên là chạy và submit một notebook starter gần như nguyên trạng để xác nhận toàn bộ luồng Kaggle hoạt động, nhận điểm baseline, rồi mới thay đổi chiến thuật. Baseline đầu tiên dùng để kiểm tra pipeline; chưa đại diện cho chiến lược cuối cùng.

## Tài liệu

- [Taxonomy game và đối chiếu GARC](docs/research/game-archetypes-garc-shelf.md): phân loại các archetype từ thumbnail, đối chiếu với public GARC shelf, ghi mức độ khớp và các giới hạn bằng chứng.
- [Thiết kế agent ban đầu](docs/strategy/early-agent-design.md): tách genre, mechanic, control profile; mô hình Reviewer → Coach + Actor; các năng lực và kế hoạch kiểm chứng.
- [Nộp baseline đầu tiên](docs/submission/first-baseline.md): checklist từ việc chấp nhận rules đến khi xem điểm trên leaderboard.

## Nguyên tắc thiết kế

- Đọc controls cụ thể trong mô tả từng game; không suy luận phím chỉ từ genre.
- Tách ý định hành động, binding phím/chuột theo game, và lệnh gửi vào GGA harness.
- Chạy Reviewer song song với policy thăm dò an toàn; game benchmark không dừng để agent suy nghĩ.
- Dùng Coach cho mục tiêu chiến lược ở tần suất thấp hoặc theo sự kiện; Actor xử lý action nhanh.
- Đo kết quả riêng theo từng game mẫu trước khi kết luận một chiến thuật có khả năng tổng quát.
- Giữ nguyên baseline đầu tiên để có mốc so sánh trước mỗi thay đổi.
