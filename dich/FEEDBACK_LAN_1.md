# Feedback lần 1 cho bản dịch

**Gửi:** AI/agent đã dịch `dich/noi_dung/`
**Đọc lại trước:** `dich/HUONG_DAN_DICH.md` và `dich/presets.toml`

Bản dịch hiện đạt yêu cầu về định dạng: 1.432/1.447 dòng, 0 lỗi, giữ nguyên `ja`, `en` và `{0}`. Giọng Tui (kiểu 2) làm tốt.
Phần cần sửa nằm ở **cách dùng hệ preset** và một số lỗi máy móc.

## Tự kiểm tra
Chạy lệnh sau từ thư mục `pukey-viethoa`:
```
python -I scripts/kiem_tra_chat_luong.py            # tóm tắt
python -I scripts/kiem_tra_chat_luong.py --chi-tiet # liệt kê từng dòng
```

| Mục | Hiện tại | Yêu cầu khi nộp lại |
|---|---|---|
| Kiểm tra định dạng | 0 lỗi | **0 lỗi** |
| A. Dấu "……." | 151 | **0** |
| B. "cưng" viết cứng | 68 | **0** |
| C. Nhiều dòng hơn bản gốc | 5 | **0** |
| D. Chữ giao diện quá dài | 12 | đã xem lại từng dòng (xem mục D) |
| E. Thoại chưa có quy tắc cặp | 237 | đã xem lại từng dòng, thêm quy tắc cặp ở chỗ cần (xem mục E) |
| Tổng quy tắc cặp | 1 | tăng lên theo mục E |

## Giới hạn được sửa
- Chỉ sửa `vi`, `nguoi_noi`, `ghi_chu` và các dòng quy tắc preset.
- **Không** đổi `[KHOÁ]`, `ja`, `en`. Không đổi tên file.
- `presets.toml`: chỉ sửa đúng chỗ ghi ở mục F. **Không** đổi các giá trị khác (xem mục G).
- **Không** viết quy tắc cho "Tui (kiểu 1)". Preset này tự kế thừa "Tôi".

---

## A. Dấu ba chấm thừa dấu chấm (151 chỗ)
Bản dịch chép nguyên "……。" thành "…….", tức là thừa dấu chấm.
- Sửa "……." thành "……" và "…." thành "…".
- Áp cho mọi chỗ: `vi` và mọi quy tắc.
- Không đụng tới "……!" hay "……?".

## B. "cưng" viết cứng (68 chỗ, hầu hết trong quy tắc "Chị")
Ví dụ `EVE_100_000`, quy tắc "Chị": `"Chào buổi sáng, cưng."`
Viết cứng thì preset P-Neu/Custom không thay được bằng tên người chơi.
- "cưng" dùng để **gọi người chơi** (thay cho Darling) thì đổi thành `{{yeu}}`. Đứng đầu câu thì dùng `{{Yeu}}`.
- "cưng" là tính từ hoặc không phải lời gọi (ví dụ "bé cưng của ai", "cưng chiều") thì giữ, nhưng thêm `ghi_chu = "cưng: không phải lời gọi"` để lần sau bỏ qua.
- Ví dụ: `"Chị" = "Chào buổi sáng, {{yeu}}."`

## C. Nhiều dòng hơn bản gốc (5 chỗ)
- Ở `Trick.toml` (`SYS_00TRK_09_01…04`) và `UI.toml` (`SYS_ATTENTION_020`), bản dịch có nhiều dòng (`\n`) hơn tiếng Anh.
- Khung chữ có giới hạn, nên hãy gộp lại cho **không nhiều dòng hơn bản gốc**. Ít dòng hơn thì được.

## D. Chữ giao diện quá dài (12 chỗ)
Ví dụ:
- "Wild Vibe" thành "Không khí loạn xà ngầu"
- "Solemn Mood" thành "Không khí trang nghiêm"
- "Cheers, Darling!" thành "{{Yeu}} ơi — trước hết cứ cạn ly đã nào!"

Yêu cầu:
- Nút bấm và tiêu đề: rút gọn, **không quá khoảng 1,5 lần độ dài tiếng Anh**. Ví dụ "Loạn xà ngầu", "Trang nghiêm".
- Câu thoại hiện trong màn hình hệ thống (`SYS_POSE_*`, `EPILOGUE_*`) có thể dài hơn một chút, nhưng giữ gọn. Ví dụ "Cạn ly nào, {{yeu}}!"
- "Key" thành "Chìa khoá" thì **giữ nguyên**, không cần sửa.

## E. Thiếu quy tắc theo cặp (QUAN TRỌNG NHẤT)
Hiện có 652 quy tắc "Tui (kiểu 2)", 445 quy tắc "Em", 430 quy tắc "Chị", nhưng **chỉ 1 quy tắc cặp**. Vì vậy P-Fem, P-Masc, P-Neu chỉ khác nhau đúng một chữ trong biến, không có câu nào được Việt hoá theo vai vế.

Ý của chủ dự án là cùng một câu có thể đổi **cả cấu trúc lẫn giọng** theo cặp Femme × Người chơi. Ví dụ:
```toml
vi = "Hãy uống cạn ly này đi."
"P-Fem" = "Cô hãy uống cạn ly này đi."
"Chị + P-Fem" = "Bé cưng, uống cạn ly này cho chị coi nào."
"Em + P-Masc" = "Anh uống cạn ly này đi mà~"
"Tui (kiểu 2) + P-Fem" = "Bà nốc cạn ly này lẹ lên coi!"
"Tôi + P-Neu | Tôi + P-Neu/Custom" = "Mời {{goi}} cạn ly."
```

**Việc cần làm:** chạy `--chi-tiet` và xem từng câu trong **237 câu** ở mục E. Thêm quy tắc cặp khi rơi vào một trong các trường hợp:
- Câu nói về **quan hệ, tình cảm, chiếm hữu, tán tỉnh, gợi dục**. Vai vế (chị chiều em, em nũng anh, Femme trêu bà/ông) làm câu nghe khác hẳn.
- Thay mỗi biến mà nghe **gượng**. Ví dụ Em + P-Neu: "Em… cậu…"; Tôi + P-Masc: "Tôi… anh…".
- Câu có chỗ ngầm chỉ **giới tính người chơi**. Với P-Fem và P-Masc có thể viết rõ, còn P-Neu phải tránh.

Ưu tiên theo thứ tự:
1. `01_su_kien/`: cốt truyện và các END
2. `02_femme_o_bar/`
3. `03_tro_chuyen_bar/`
4. `06_ket_thuc/`
5. `04_tran_dau/`: chỉ những câu tình cảm hoặc trêu chọc

Không cần quy tắc cặp cho câu chung chung, ví dụ "Rốt cuộc nó là thứ gì nhỉ?" hay "Ọc……!!".

**Ghi chú:**
- Dùng đúng tên preset có dấu: `Tôi`, `Tui (kiểu 2)`, `Chị`, `Em`, `P-Fem`, `P-Masc`, `P-Neu`, `P-Neu/Custom`.
- Quy tắc cặp nhắc tới `P-Neu` cũng áp cho `P-Neu/Custom`, vì Custom kế thừa Neu. Riêng quy tắc nhắc trực tiếp `P-Neu/Custom` thì thắng mọi quy tắc khác. Chỉ viết quy tắc Custom riêng khi muốn gọi tên kiểu khác, ví dụ "{{ten}} à,…".
- Trong quy tắc cặp vẫn **dùng biến** khi gọi người chơi, để Custom thay được bằng tên.

## F. Sửa `presets.toml`: P-Neu/Custom gọi tên cả ở chỗ "Darling"
Hiện Custom chỉ thay `{{goi}}` bằng tên, còn `{{yeu}}` vẫn là "cưng". Thêm `yeu` vào preset Custom:
```toml
[player."P-Neu/Custom"]
...
goi = "{{ten}}"
yeu = "{{ten}}"
```
Sau khi sửa, hãy kiểm tra những câu kiểu "{{Yeu}} ơi, {{goi}}…" có bị lặp tên hai lần không. Nếu lặp, viết quy tắc `"P-Neu/Custom"` riêng cho câu đó.

## G. CHỜ CHỦ DỰ ÁN DUYỆT (KHÔNG tự sửa)
Hai chỗ sau bị lệch tông do giá trị gợi ý trong `[to_hop]`. Chủ dự án sẽ tự quyết:
- **Tôi + mọi preset người chơi:** `yeu = "cưng"`, nên ra câu như "Vui quá đi mất, cưng! Tôi đã chờ anh…", trộn "tôi", "cưng" và "anh".
- **Em + P-Neu:** `goi = "cậu"`. Kiểu "Em… cậu…" nghe không hợp.

Agent có thể **đề xuất** giá trị trong phần trả lời, nhưng không sửa `presets.toml` ở hai chỗ này.

---

## Khi nộp lại
1. Chạy `python -I scripts/kiem_tra_chat_luong.py` và dán phần tóm tắt vào câu trả lời.
2. Liệt kê các file đã sửa và số quy tắc cặp đã thêm cho từng file.
3. Nêu đề xuất cho mục G, nếu có.
