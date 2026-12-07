# Nộp baseline đầu tiên trên Kaggle

## Mục tiêu

Lượt đầu chỉ xác nhận pipeline nộp bài và tạo mốc điểm có thể so sánh. Hãy dùng một starter notebook trong tab Code, giữ nguyên logic agent, và ghi lại chính xác notebook/model version đã submit.

## Trang cần mở

- [Kaggle Overview](https://www.kaggle.com/competitions/generalist-gaming-agent/overview)
- [Kaggle Data — protocol và submission](https://www.kaggle.com/competitions/generalist-gaming-agent/data)
- [Kaggle Code — starter notebooks](https://www.kaggle.com/competitions/generalist-gaming-agent/code)
- [Kaggle: gửi bài từ notebook](https://www.kaggle.com/docs/competitions)

Kaggle Data mô tả hai dạng starter: LLM-based agent và decision model. Chọn một notebook có đủ model/dependency và chạy được; vòng đầu không cần tự thiết kế lại agent.

## Bước 1 — Tham gia cuộc thi

1. Đăng nhập Kaggle và mở trang Overview.
2. Chọn Join Competition, đọc rules và tự chấp nhận rules trên tài khoản của bạn.
3. Sau khi tham gia, mở tab Data và Code.

Kaggle yêu cầu chấp nhận rules trước khi dùng competition data hoặc submit. Hạn entry hiện hiển thị là 22/02/2027 23:59 UTC, tương ứng 23/02/2027 06:59 giờ Việt Nam. Hạn nộp cuối là 01/03/2027 23:59 UTC, tương ứng 02/03/2027 06:59 giờ Việt Nam. Hạn có thể thay đổi; kiểm tra lại trang Overview trước khi nộp.

## Bước 2 — Sao chép một starter notebook

1. Mở tab Code của cuộc thi.
2. Chọn một starter notebook được cung cấp cho cuộc thi và dùng Copy & Edit.
3. Giữ nguyên code cho lượt đầu. Nếu starter yêu cầu Kaggle Model hoặc model weights, gắn resource được notebook yêu cầu vào phần Input.
4. Kiểm tra notebook có input competition và cell khởi chạy GGA inference server theo protocol trong tab Data.

Không dùng notebook gọi API model qua Internet cho lượt này. Competition rerun tắt Internet; mọi model weights và dependency cần thiết phải sẵn có như input hoặc được đóng gói theo cách Kaggle cho phép.

## Bước 3 — Kiểm tra cấu hình và chạy

Theo yêu cầu hiện tại của cuộc thi:

- Notebook CPU/GPU tối đa 9 giờ.
- Internet bị tắt trong submission rerun.
- GPU NVIDIA RTX Pro 6000 96 GB có sẵn cho cuộc thi.
- Startup trước khi inference server lắng nghe tối đa 15 phút.
- Mỗi quyết định phải trả về trong 90 giây; quá hạn thì game kết thúc với điểm tốt nhất đã đạt.

Trong notebook editor, kiểm tra accelerator đúng với yêu cầu của starter. Chạy các cell theo thứ tự và xem log cuối. Nếu starter có bước thử một game mẫu, dùng bước đó để kiểm tra agent khởi động và trả về action trước khi submit.

## Bước 4 — Tạo version và submit

1. Chọn **Save Version → Save & Run All**.
2. Chờ notebook chạy xong, không chỉ dùng Quick Save.
3. Mở notebook version vừa tạo và kiểm tra tab Output. Lượt chạy notebook thường tạo file placeholder **submission.parquet** để Kaggle bật luồng submit.
4. Trong notebook version viewer, chọn **Submit to Competition**.
5. Xác nhận submission xuất hiện trong trang Submissions và chờ trạng thái chấm điểm.

File placeholder từ lượt chạy notebook không phải điểm. Kaggle sẽ rerun agent trên bộ game của cuộc thi; trang Data nói lượt chấm có thể mất khoảng 6 giờ. Bài được đánh giá trên 32 game; public leaderboard là trung bình 16 game, còn private leaderboard dùng 16 game khác để xác định thứ hạng cuối.

## Ghi lại baseline

Sau khi nộp, điền các thông tin này vào nhật ký dự án:

| Trường | Giá trị cần lưu |
|---|---|
| Ngày/giờ submit | |
| Link notebook và version | |
| Loại starter | LLM / decision model |
| Model và version | |
| Submission ID/status | |
| Public score | |
| Runtime và lỗi trong log | |
| Nhận xét | Agent chạy đủ game? Có action bị từ chối hoặc timeout? |

Giữ nguyên notebook baseline này. Những thay đổi tiếp theo nên tạo version mới để so sánh score và log với mốc ban đầu.

## Nếu nút Submit bị mờ hoặc không có

- Kiểm tra rules đã được chấp nhận.
- Đảm bảo notebook có competition data input.
- Dùng Save & Run All và chờ hoàn tất.
- Kiểm tra Output có submission.parquet.
- Xem log từ đầu đến cuối để tìm lỗi khởi động model, thiếu weights hoặc lỗi protocol.
- Đối chiếu lại các yêu cầu mới nhất trong tab Data và Rules.

## Nguồn chính thức

- [Competition Overview và Timeline](https://www.kaggle.com/competitions/generalist-gaming-agent/overview)
- [Competition Data và submission protocol](https://www.kaggle.com/competitions/generalist-gaming-agent/data)
- [Competition starter notebooks](https://www.kaggle.com/competitions/generalist-gaming-agent/code)
- [Kaggle: Submitting from a Notebook](https://www.kaggle.com/docs/competitions)

Thông tin deadline và runtime trong tài liệu này được đối chiếu ngày 07/12/2026. Kiểm tra lại trang Kaggle trước khi thực hiện vì ban tổ chức có thể cập nhật rules hoặc timeline.
