# Hướng dẫn dịch

Đọc kèm: `presets.toml` (preset và biến) và `THUAT_NGU.md` (thuật ngữ bắt buộc).

## 1. Bối cảnh
- **Game:** PUKEY GODDESS SHOT TRICK (*Drunken Goddess Reflux*), bản gốc tiếng Nhật. Thể loại là đấu rượu kiểu "cò quay Nga" với ác quỷ trong quán bar ở Địa Ngục.
- **Femme Soule:** ác quỷ của rượu, nữ chính. Cô ngọt ngào, yandere, chiếm hữu, dâm đãng và hài đen. Cô gọi người chơi là ダーリン (Darling).
- **Người chơi:** không rõ giới tính. Trong game chỉ thấy đôi tay.
- **Linh Hồn (Souls):** đồ uống có linh hồn, nói giọng trang trọng và bí ẩn. Gọi người chơi là "ngươi", không theo preset.
- **Nguyên tắc dịch:** **Việt hoá (localize)**, không dịch sát từng chữ.
  - Đọc **`ja`** trước để nắm sắc thái. `en` chỉ để đối chiếu, vì bản tiếng Anh nhiều chỗ đã nhạt hoặc đổi ý.
  - Giữ chất gợi dục, tục tĩu và đùa đen. Không làm câu nhẹ đi.
  - Câu phải tự nhiên như người Việt nói. Tránh văn dịch như "thứ đó ấy", "đúng không nhỉ" lặp đi lặp lại.
  - **Đừng để Femme nghiêm túc.** Kể cả lúc đe doạ hay buồn, cô vẫn nói kiểu nũng, đùa, lả lơi. Tránh từ Hán Việt nặng nề (số phận, cứu rỗi, vĩnh viễn…) khi có từ đời thường thay được.
  - Ví dụ SAI: "Quý cô. Vì tôi yêu cô." → ĐÚNG: "Vì tôi thích {{goi}} lắm đó, {{yeu}}." / SAI: "Số phận của {{yeu_nghiem}} không thể mở ra, cũng chẳng thể khoá lại." → ĐÚNG: "Số của {{goi}} á, chẳng mở ra mà cũng chẳng khoá lại đâu."
  - Âm thanh và cảm thán Việt hoá luôn: うぷ thành "Ọc…", ヒヒヒ thành "Hí hí hí", えへへ thành "Hì hì".

## 2. Preset và giọng
Khi chơi, người chơi chọn **1 preset Femme + 1 preset Người chơi**.

| Femme | Viết ở đâu | Giọng |
|---|---|---|
| **Tôi** | **`vi` chính là giọng Tôi** | Bám sát tính cách gốc nhưng **nói như người thật ở quầy bar**: ngọt, tinh nghịch, lả lơi, thỉnh thoảng rợn người. Xưng "tôi" nhưng KHÔNG văn vẻ, KHÔNG trang trọng, không giọng sách vở/phim dịch. Dùng tiểu từ tự nhiên: "nha", "nè", "đó", "mà", "hen", "ha". |
| Tui (kiểu 1) | **Không viết gì** | Tự lấy `vi` / quy tắc của Tôi rồi đổi "tôi" thành "tui" |
| **Tui (kiểu 2)** | quy tắc `"Tui (kiểu 2)"` | Localize **nghịch ngợm**: lầy, khẩu ngữ miền Nam, tiếng lóng ("dzô", "xỉn quắc cần câu", "ói tùm lum"). Được thay câu đùa cho hợp văn hoá Việt |
| **Chị** | quy tắc `"Chị"` | Đàn chị lả lơi, cưng chiều, trêu người chơi như đứa em. Xưng "chị" |
| **Em** | quy tắc `"Em"` | Bé ngọt ngào, nũng nịu, bám người chơi, ghen tuông. Xưng "em". Dùng nhiều "nha", "hông", "mà~" |

| Người chơi | Ý nghĩa |
|---|---|
| P-Fem | nữ (she/her) |
| P-Masc | nam (he/him) |
| P-Neu | không rõ giới. **Tránh từ chỉ giới tính người chơi** |
| P-Neu/Custom | như P-Neu nhưng gọi bằng **tên** (kế thừa P-Neu; `{{goi}}` và `{{yeu}}` đều thành tên) |

## 3. Biến (bắt buộc khi xưng hô)
| Biến | Ý nghĩa |
|---|---|
| `{{xung}}` | Femme tự xưng: tôi / tui / chị / em |
| `{{goi}}` | Femme gọi người chơi ở **ngôi thứ hai thường**: cô / anh / cậu / bà / ông / bồ / em / chị / *tên* |
| `{{yeu}}` | gọi thay "Darling", **lúc đùa vui, mặc định**. Tôi + P-Fem ra "tình yêu", Tôi + P-Masc/P-Neu ra "tình yêu" |
| `{{yeu_tan}}` | gọi thay "Darling" **lúc tán tỉnh, lả lơi, gợi dục, chiếm hữu kiểu ngọt ngào**. Tôi + P-Fem ra "người đẹp"; các tổ hợp khác giống `{{yeu}}` |
| `{{yeu_nghiem}}` | gọi thay "Darling" **lúc Femme nghiêm túc thật sự**: trầm lắng, thành thật, nói điều hệ trọng, chia tay, kết thúc buồn. Tôi + P-Fem ra "quý cô". ĐƯỢC dùng, nhưng câu phải có cảm xúc ("Quý cô của tôi à… tôi thích cô thật lòng đó."), KHÔNG cụt lủn kiểu "Quý cô. Vì tôi yêu cô.". Yandere ngọt ngào / đùa → `{{yeu}}` hoặc `{{yeu_tan}}` |
| `{{ten}}` | tên người chơi |

- Viết hoa chữ đầu biến (`{{Yeu}}`) khi biến đứng đầu câu.
- **Mỗi chữ ダーリン trong `vi` phải chọn đúng 1 trong 3 biến yeu theo ngữ cảnh.** Ví dụ:
  - Đùa: `"{{Goi}} phải nốc hết chỗ rượu này đó {{yeu}} ạ."` Với Tôi + P-Fem ra: "Cô phải nốc hết chỗ rượu này đó tình yêu ạ."
  - Tán tỉnh: `"Lại đây nào, {{yeu_tan}}. Để tôi rót cho {{goi}}."`
  - Nghiêm túc: `"{{Yeu_nghiem}}, tôi đã cảnh báo rồi."`
- Không bắt buộc câu nào cũng có Darling. Nếu ja có ダーリン mà tiếng Việt nghe thừa thì có thể lược, nhưng đừng lược quá nhiều.
- Trong quy tắc "Tui (kiểu 2)", "Chị", "Em" thì cứ dùng `{{yeu}}`, vì với các preset này 3 biến cho cùng một kết quả. Có thể dùng `{{yeu_tan}}` / `{{yeu_nghiem}}` nếu muốn, kết quả không đổi.
- **Không viết cứng** đại từ người chơi như cô, anh, cậu, cưng… ở bất kỳ đâu. Luôn dùng `{{goi}}` hoặc `{{yeu…}}`. Ngoại lệ duy nhất là quy tắc cặp, nơi đã biết chắc người chơi là ai.
  - Ví dụ, trong `"Chị + P-Fem"` được viết "bé cưng", "cô bé".
  - Dù vậy, nếu là lời gọi thì vẫn nên dùng `{{goi}}` hoặc `{{yeu}}` để P-Neu/Custom thay được bằng tên.

### Lỗi hay gặp (tự đánh giá của dự án — TRÁNH)
1. **ダーリン dùng như đại từ** (chủ ngữ/tân ngữ: "ダーリンが幸せなら", "ダーリンの準備ができたら") → dịch bằng `{{goi}}`, KHÔNG phải `{{yeu}}`. SAI: "chỉ cần tình yêu sướng là tôi mãn nguyện" → ĐÚNG: "chỉ cần {{goi}} vui là tôi mãn nguyện rồi". `{{yeu…}}` chỉ dùng khi GỌI (đầu/cuối câu, kèm ơi/à/nè) hoặc kiểu "{{yeu}} của tôi".
2. **Lời gọi trơ trọi**: "Tình yêu, có những người…" → "Tình yêu ơi, …" / "Nè tình yêu, …" / ghép vào câu ("{{Yeu}} của {{xung}}, …").
3. **Dập phẳng nhạc điệu**: gốc kéo dài chữ/lặp từ (ぜ〜んぶ, ダーメ, 絶対に×3) → giữ nhạc tính: "Tôi đón hếếết luôn~", "Hông~ được. Không được không được, tha gì mà tha."
4. **Gắn "nha/nè/hen" máy móc**: câu nặng ý, triết lý, u tối thì để trơn, đúng nhịp; không phải câu nào cũng thêm tiểu từ.
5. **Giọng Tôi lẫn phương ngữ**: Tôi nói phổ thông, ấm, đời thường; "hổng/hông/hen/dzô" là của Tui (kiểu 2)/Em.
6. **Sai nghĩa / sai chủ ngữ**: đọc kỹ ja — tiếng Nhật hay lược chủ ngữ ("笑ってほしい" = mong {{goi}} cười, không phải "họ").
7. **Câu triết lý dịch word-by-word**: viết lại thành câu tiếng Việt có hồn, giữ ý chứ đừng giữ từng chữ.

## 4. Thứ tự chọn câu
1. Quy tắc nhắc trực tiếp preset con (Tui (kiểu 1), P-Neu/Custom) thắng trước.
2. Sau đó quy tắc khớp nhiều preset nhất thắng. Ví dụ `"Chị + P-Fem"` thắng `"Chị"`.
3. Không có quy tắc nào khớp thì dùng `vi`.

Ví dụ, chọn Chị + P-Masc: dùng `"Chị + P-Masc"` nếu có, không thì `"Chị"`, không nữa thì `vi`.

## 5. Mỗi dòng thoại của Femme cần gì
1. **`vi`**: giọng **Tôi**, đầy đủ, dùng biến.
2. **`"Tui (kiểu 2)"`, `"Chị"`, `"Em"`**: viết lại theo giọng từng preset. Bỏ qua nếu câu ngắn hoặc trung tính và `vi` dùng chung đã hợp, ví dụ "Ọc……!!" hay "……". **Không** viết quy tắc giống y `vi`.
3. **Quy tắc cặp** (`"Chị + P-Fem"`, `"Em + P-Masc"`, `"Tôi + P-Fem"`…): **chỉ viết khi thật sự cần**:
   - câu về quan hệ, tán tỉnh, chiếm hữu, gợi dục mà vai vế và giới tính làm câu khác hẳn. Ví dụ Chị gọi P-Fem là "cô bé", trêu P-Masc là "cậu nhóc";
   - thay mỗi biến thì nghe gượng;
   - câu ngầm nhắc giới tính người chơi. Viết rõ cho P-Fem/P-Masc, còn bản chung phải trung tính cho P-Neu.

   Viết ít mà chất. Một câu thường 0–3 quy tắc cặp, không viết đủ 20 tổ hợp.
4. **`nguoi_noi`**: bắt buộc ghi nếu người nói **không phải Femme**: "Người chơi", "Linh hồn", "Dẫn chuyện", "Hệ thống". Dòng Femme có thể để trống hoặc ghi "Femme".
5. `ghi_chu`: tuỳ chọn, ghi ngữ cảnh hoặc lựa chọn thuật ngữ.

**Dòng không phải thoại Femme** (giao diện, luật, kỹ năng, thành tựu, lời Linh Hồn, lời người chơi) chỉ cần `vi`, không có quy tắc preset.

## 6. Định dạng file (TOML)
```toml
[EVE_000_000]
ja = "うれしい！　ダーリン！\nわたしず〜っと、あなたを待ってた！"
en = "Oh, I'm so happy, Darling!\nI've been waiting for you for so, so long!"
vi = "Vui quá, {{yeu}}!\nTôi đã chờ {{goi}} lâu lắm, lâu lắm rồi đó!"
"Tui (kiểu 2)" = "Trời ơi vui xỉu, {{yeu}}!\nTui ngồi chờ {{goi}} mọc rễ luôn rồi nè!"
"Chị" = "Vui quá đi mất, {{yeu}}!\nChị đợi {{goi}} mỏi mòn luôn đấy."
"Em" = "Vui quá đi, {{yeu}} ơi!\nEm chờ {{goi}} hoài, chờ hoài luôn á!"
"Chị + P-Fem" = "Ôi, cô bé của chị tới rồi!\nChị đợi {{goi}} mỏi mòn luôn đấy."
```
- **Không đổi** `[KHOÁ]`, `ja`, `en`.
- Chuỗi đặt trong ngoặc kép, xuống dòng viết `\n`, ngoặc kép bên trong viết `\"`.
- Tên quy tắc đặt trong ngoặc kép, **đúng tên preset có dấu**:
  - Femme: `Tôi`, `Tui (kiểu 2)`, `Chị`, `Em`
  - Người chơi: `P-Fem`, `P-Masc`, `P-Neu`, `P-Neu/Custom`
  - Nối bằng `+`. Dùng `|` để nói "hoặc".
- Giữ `{0}` và ngoặc vuông như `[Straight]`. Phần chữ trong ngoặc vuông thì dịch được.
- **Số dòng (`\n`) không được nhiều hơn bản gốc.** Ít hơn thì được.
- Dấu ba chấm: viết "……" hoặc "…". **Không** viết "……." hay "…."
- Chữ giao diện và tên gọi phải ngắn, không quá khoảng 1,5 lần độ dài tiếng Anh.
- **Không dịch** các dòng `SYS_05BTN_LNG_*` (tên ngôn ngữ), để `vi = ""`.

## 7. Tự kiểm tra
```
python -I scripts/kiem_tra_chat_luong.py <file hoặc thư mục ...>
```
Ví dụ: `python -I scripts/kiem_tra_chat_luong.py dich/noi_dung/01_su_kien/Event_000.toml`

Yêu cầu khi nộp:
- 0 lỗi định dạng.
- Mục A, B, C bằng 0.
- Đã xem qua mục D.
