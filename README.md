<div align="center">

<img src="installer/assets/femme.gif" width="220" alt="Femme">

# Việt hoá Drunken Goddess Reflux

<sub>Tên trên Steam: <b>PUKEY GODDESS SHOT TRICK</b></sub>

**Bản dịch cộng đồng có chọn cách xưng hô.**
Bạn chọn Femme xưng gì và gọi bạn là gì, hoặc gọi thẳng tên bạn.

[**🌐 Mở bản web**](https://drunkedgodess.lynxmyth.dev) &nbsp;·&nbsp; [**⬇️ Tải trình cài .exe**](../../releases/latest) &nbsp;·&nbsp; [Cài thủ công](#cai-thu-cong)

</div>

---

## ✨ Có gì đặc biệt

- **Dịch kiểu localize, không dịch máy.** Femme nói chuyện tự nhiên, trêu chọc, tán tỉnh và lầy lội như bản gốc.
- **5 cách Femme xưng hô:**
  - **Tôi**: chuẩn như bản gốc
  - **Tui**: như "Tôi" nhưng gần gũi hơn
  - **Tui (lố)**: nghịch, lầy lội, localize nhiều hơn
  - **Chị**: đàn chị lả lơi
  - **Em**: ngọt ngào, nũng nịu
- **8 cách Femme gọi bạn:**
  - **Fem 1, Masc 1, Neu 1**: ba bộ đại từ khác nhau. Lời gọi thân mật "Darling" được dịch ra, ví dụ "người đẹp", "tình yêu".
  - **Fem 2, Masc 2, Neu 2**: đại từ như bản 1 nhưng giữ nguyên chữ **"Darling"**.
  - **Gọi tên 1** và **Gọi tên 2**: Femme gọi thẳng tên bạn. *"Lynx muốn chơi tiếp không?"*
- **Xem câu mẫu trước khi cài.** Bấm thử từng tổ hợp, câu thoại trong bong bóng đổi theo ngay.
- **Tối đa 8 tổ hợp cùng lúc** trong menu Ngôn ngữ của game. Muốn đổi cách xưng hô thì chọn mục khác ngay trong game, không cần cài lại.
- **Không sửa file gốc của game.** Mod nằm riêng trong thư mục `~mods`, gỡ lúc nào cũng được.

## 🖥️ Trình cài (.exe)

<div align="center">
<img src="docs/exe.png" width="760" alt="Giao diện trình cài">
</div>

1. Tải `CaiVietHoa-DrunkenGoddess.exe` ở trang [**Releases**](../../releases/latest). File chỉ khoảng 1 MB.
2. Mở file. Trình cài tự tìm thư mục game qua Steam. Nếu không tìm thấy, bấm **Đổi thư mục** để chọn tay.
3. Gõ tên của bạn (nếu muốn Femme gọi tên), rồi chọn **Femme xưng** và **Femme gọi bạn**.
4. Muốn có thêm lựa chọn trong game thì bấm **+ Thêm bản khác** và chọn tiếp.
5. Bấm **Cài vào game**. Muốn gỡ thì bấm **Gỡ**.

> **Không cần cài thêm gì.** Exe chạy trên .NET Framework có sẵn trong Windows 10/11, không dùng trình duyệt hay webview.
> Exe chưa được ký số nên lần đầu mở, Windows có thể hiện màn hình xanh SmartScreen. Khi đó bấm **More info → Run anyway**.

## 🌐 Bản web

<div align="center">
<img src="docs/web.png" width="760" alt="Giao diện bản web">
</div>

Không muốn chạy exe? Mở [**bản web**](https://drunkedgodess.lynxmyth.dev) và chọn giống hệt như trên.

- Bấm **Tải bản Việt hoá (.zip)**, rồi giải nén vào game theo phần [Cài thủ công](#cai-thu-cong) bên dưới.
- Trên Chrome hoặc Edge có thêm nút **cài thẳng vào thư mục game**. Nút này chỉ dùng được khi game *không* nằm trong `Program Files`.

Mọi thứ chạy ngay trong trình duyệt của bạn. Không có gì được gửi lên máy chủ.

<a id="cai-thu-cong"></a>

## 🛠️ Cài thủ công

Dùng khi bạn tải file `.zip` từ bản web, hoặc trình cài không tìm thấy game.

1. **Mở thư mục game.** Trong Steam, chuột phải vào game → **Manage → Browse local files**.
2. Đi vào:
   ```
   PUKEY_GODDESS_SHOT_TRICK\Content\Paks
   ```
   Đường dẫn đầy đủ thường có dạng
   `...\steamapps\common\PUKEY_GODDESS_SHOT_TRICK\PUKEY_GODDESS_SHOT_TRICK\Content\Paks`
3. Chép **cả thư mục `~mods`** trong file zip vào đó. Nếu đã có sẵn `~mods` thì chép đè 3 file bên trong.
   Kết quả đúng sẽ như sau:
   ```
   Content\Paks\
   ├── PUKEY_GODDESS_SHOT_TRICK-Windows.pak   (file gốc, giữ nguyên)
   ├── ...
   └── ~mods\
       ├── zzz_VietHoaXungHo_P.pak
       ├── zzz_VietHoaXungHo_P.ucas
       └── zzz_VietHoaXungHo_P.utoc
   ```
4. Mở game, vào **Cài đặt → Ngôn ngữ** và chọn mục **Tiếng Việt · …** mà bạn đã tạo, ví dụ `Tiếng Việt · Tôi / Fem 1`.

**Gỡ cài đặt:** xoá 3 file `zzz_VietHoaXungHo_P.*` trong `~mods`.

## ❓ Câu hỏi thường gặp

<details>
<summary><b>Chọn Tiếng Việt rồi mà game vẫn hiện tiếng khác?</b></summary>

Bản Việt hoá "mượn" chỗ của các ngôn ngữ chữ Latin trong game: Français, Deutsch, Italiano, Español, Português, Polski, Русский. Trong menu, các mục đó sẽ được đổi tên thành **Tiếng Việt · …**. Nếu vẫn thấy tên cũ:

- Kiểm tra lại xem 3 file đã nằm đúng trong `Content\Paks\~mods` chưa.
- Khởi động lại game.
</details>

<details>
<summary><b>Muốn đổi cách xưng hô sau khi cài?</b></summary>

Nếu lúc cài bạn đã thêm nhiều bản, chỉ cần chọn mục khác trong **Cài đặt → Ngôn ngữ**. Nếu muốn tổ hợp khác hẳn, mở lại trình cài hoặc bản web, chọn lại rồi cài đè.
</details>

<details>
<summary><b>Game cập nhật thì sao?</b></summary>

Thường mod vẫn chạy. Nếu bản cập nhật thêm thoại mới, những câu đó sẽ hiện tiếng Anh cho tới khi bản Việt hoá được cập nhật.
</details>

<details>
<summary><b>Antivirus báo exe có vấn đề?</b></summary>

Exe không có chữ ký số nên đôi khi bị cảnh báo nhầm. Nếu ngại, bạn dùng bản web: nó làm ra đúng các file giống hệt exe.
</details>

---

## 👩‍💻 Dành cho người dịch / phát triển

<details>
<summary><b>Cấu trúc thư mục</b></summary>

| Đường dẫn | Nội dung |
|---|---|
| `dich/noi_dung/` | 71 file `.toml`, mỗi file là một ngữ cảnh, tổng 1.447 câu. |
| `dich/presets.toml` | Preset xưng hô: kế thừa, thay từ, biến `{{xung}}` `{{goi}}` `{{yeu}}` `{{ten}}`… và bảng theo cặp `[to_hop]`. |
| `dich/HUONG_DAN_DICH.md` | Luật dịch, giọng từng preset, cách dùng biến. |
| `dich/THUAT_NGU.md` | Bảng thuật ngữ bắt buộc. |
| `dich/menu.toml` | Các tổ hợp dùng khi build bằng dòng lệnh. |
| `scripts/` | Đọc, ghi, đóng gói IoStore và kiểm tra chất lượng (Python 3.11+, không cần thư viện ngoài). |
| `web/src/` | Bản web: `engine.js` (lõi) và `app.js`, `index.html` (giao diện). |
| `installer/` | Trình cài WinForms: `Engine.cs` (lõi) và `App.cs` (giao diện). |
| `chon_xung_ho.pyw` | Bộ chọn dành cho người dịch: xem trước, kiểm lỗi, build và cài. |

Lõi đóng gói có ba bản: Python, JS và C#. Cả ba cho ra file mod **giống nhau từng byte**.
</details>

<details>
<summary><b>Chuẩn bị (lần đầu)</b></summary>

Repo không kèm dữ liệu game và công cụ bên thứ ba. Bạn cần tự chuẩn bị:

1. Tải [retoc](https://github.com/trumank/retoc) vào `tools/retoc/`.
2. Trích chữ gốc từ game:
   ```
   tools/retoc/retoc.exe to-legacy --no-shaders --filter "Bacchus/Text/" "<thư mục Content/Paks của game>" extract/legacy
   ```
3. `python -I scripts/tach_ngu_canh.py`. Lệnh này chỉ **thêm** câu mới vào cuối các file ngữ cảnh, không đụng tới phần đã dịch.
</details>

<details>
<summary><b>Build</b></summary>

```
python -I scripts/kiem_tra_chat_luong.py [file…] [--chi-tiet]   # soát lỗi bản dịch
python -I scripts/build.py --cai                               # build theo dich/menu.toml rồi cài vào game
python -I scripts/build.py --go                                # gỡ mod
python -I scripts/build_exe.py                                 # tạo web/dist/viethoa-pukey.html và CaiVietHoa-DrunkenGoddess.exe
```

Exe được biên dịch bằng `csc.exe` có sẵn trong .NET Framework 4, không cần Visual Studio.
</details>

<details>
<summary><b>Giới hạn kỹ thuật</b></summary>

- Bản mod dùng các slot ngôn ngữ chữ Latin: fr, de, it, es, es-419, pt-br, pl, ru. Vì vậy có **tối đa 8 tổ hợp**.
- Mod được đóng gói theo định dạng UE 5.7, vì retoc chưa hỗ trợ 5.8.
- Một vài font trong game (Amarante, MiSans-Normal) thiếu chữ ơ, ư và một số chữ có dấu.
- Câu chưa dịch sẽ hiện tiếng Anh.
</details>

## 📜 Ghi chú

Đây là bản dịch do người hâm mộ làm, phi lợi nhuận, không liên quan tới nhà phát triển hay nhà phát hành game. Mọi quyền với game, nhân vật và hình ảnh thuộc về chủ sở hữu. Hãy mua game trên [Steam](https://store.steampowered.com/app/4150720/) để ủng hộ tác giả.
