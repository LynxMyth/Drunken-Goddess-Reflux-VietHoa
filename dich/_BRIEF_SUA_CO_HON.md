# Brief: sửa cho có hồn (lượt 3)

Chủ dự án nhận xét: *"Được phép dùng Quý cô, nhưng đừng dịch kiểu vô hồn thế kia. Tự đánh giá lại xem phần dịch nào chưa tự nhiên, còn khô khan, vô hồn, rồi sửa lại."*

## Đọc trước
- `dich/HUONG_DAN_DICH.md`, nhất là mục **"Lỗi hay gặp"**, có 7 lỗi do chính dự án tự đánh giá ra.
- `dich/THUAT_NGU.md` và `dich/presets.toml` (không sửa hai file này).

## Cách làm với MỖI dòng thoại Femme trong file của bạn
1. Đọc `ja` trước để cảm cái giọng: Femme đang đùa, đang lả lơi, đang rợn người hay đang thật lòng.
2. Đọc to `vi` và các quy tắc "Tui (kiểu 2)", "Chị", "Em", thay biến bằng các tổ hợp sau:
   - Tôi + Kiểu 1: cô / tình yêu / người đẹp / quý cô
   - Tôi + Kiểu 2: anh / tình yêu
   - Em + Kiểu 2: anh / anh yêu
   - Chị + Kiểu 1: em / cưng
   - Gọi tên: Lynx
3. **Chấm điểm từ 1 đến 5** cho mỗi câu, theo hai tiêu chí: có hồn như người thật nói không, và có đúng sắc thái của câu gốc không.
   - Từ 4 điểm trở lên: GIỮ NGUYÊN.
   - Từ 3 điểm trở xuống: viết lại.
4. Khi viết lại:
   - Sửa đúng 7 lỗi trong mục "Lỗi hay gặp".
   - Giữ nhạc điệu: kéo dài chữ, lặp từ, ngắt câu như bản gốc.
   - Mỗi preset giữ giọng riêng:
     - Tôi: phổ thông, ấm áp, lả lơi.
     - Tui (kiểu 2): lầy, giọng miền Nam.
     - Chị: đàn chị cưng chiều.
     - Em: nũng nịu.
   - **Được dùng `{{yeu_nghiem}}` (ra "quý cô")** ở những lúc Femme nghiêm túc thật sự, nhưng câu phải có cảm xúc. Không viết kiểu "Quý cô. Vì tôi yêu cô."
5. **Giữ luật cũ**:
   - Không viết cứng cách gọi người chơi, ngoại trừ trong quy tắc cặp. Dùng `{{goi}}` và `{{yeu…}}`.
   - Không thêm dòng so với bản gốc.
   - Giữ `{0}`. Dấu ba chấm viết "……", không viết "…….".
   - Không đổi `[KHOÁ]`, `ja`, `en`. Giữ nguyên `nguoi_noi` và `ghi_chu` đang có.
   - Tên Mánh, tên rượu phải đúng theo bảng thuật ngữ.

## Kiểm tra (chỉ chạy trên file của bạn, vì các agent khác đang sửa file khác)
```
python -I F:\VH\pukey-viethoa\scripts\kiem_tra_chat_luong.py <file...> --chi-tiet
```
Yêu cầu:
- 0 lỗi định dạng.
- Các mục A, B, C, E, G bằng 0.
- Mục **J** (dùng `{{yeu}}` như đại từ) và **K** (lời gọi trơ trọi): xem từng dòng và sửa hết những chỗ đúng là lỗi.
- Mục J có thể báo nhầm ở các câu như "Đúng là {{yeu}} của tôi". Những câu đó giữ được.

## Báo cáo cuối (ngắn gọn)
- Số câu đã chấm, số câu bị chấm 3 điểm trở xuống và đã viết lại.
- Mục J và K: số trước → số sau.
- Số chỗ dùng "quý cô" và lý do.
- 6 ví dụ trước → sau tiêu biểu nhất.
- Dòng tóm tắt của script kiểm tra.
