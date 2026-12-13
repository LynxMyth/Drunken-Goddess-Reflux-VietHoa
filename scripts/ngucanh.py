"""Quy tac chia noi dung game thanh cac file theo ngu canh."""
import re

# (asset, thu muc, mo ta ngu canh, nguoi noi chu yeu, ham lay ten nhom tu key)
def _tok(rx, default):
    def f(key):
        m = re.match(rx, key); return m.group(1) if m else default
    return f

RULES = {
    'Event':      ('01_su_kien', 'Cảnh sự kiện / cốt truyện (có lựa chọn, các kết thúc END).', 'Femme (chủ yếu)',
                   _tok(r'EVE_(CHALLENGE|DEMO|[A-Z]*\d+)', 'KHAC')),
    'Bar_Femme':  ('02_femme_o_bar', 'Femme nói ở quầy bar lúc bắt đầu / trước trận kế tiếp.', 'Femme', lambda k: 'Bar_Femme'),
    'BarTalk':    ('03_tro_chuyen_bar', 'Các mẩu trò chuyện của Femme ở quầy bar (mỗi mẩu 2 câu _000 và _010), chia theo giai đoạn PHASE.', 'Femme',
                   _tok(r'BAR_TALK_(PHASE\d+|CHALLENGE)', 'KHAC')),
    'Battle':     ('04_tran_dau', 'Thoại trong ván đấu rượu (rót, huỷ, chọn, cạn ly, thắng/thua...). Chia theo loại tình huống.', 'Femme',
                   _tok(r'BATTLE_([^_]+)', 'KHAC')),
    'Past':       ('05_qua_khu', 'Đoạn hồi tưởng quá khứ.', 'chưa rõ', lambda k: 'Past'),
    'EndingCall': ('06_ket_thuc', 'Tên và lời thoại ở các kết thúc (ENDING).', 'Femme', lambda k: 'EndingCall'),
    'Bar_Souls':  ('07_linh_hon', 'Lời của các Linh hồn (Souls) mà người chơi uống. _000 là tên, _010/_020 là lời nói.', 'Linh hồn',
                   _tok(r'SOULS_(?:SPECIAL|UNIQUE|COMMON)_(PRIDE|SLOTH|LUST|WRATH|GREED|ENVY|GLUTTONY|DAREKA|ICE)', 'KHAC')),
    'SoulsSkill': ('08_ky_nang_linh_hon', 'Tên và mô tả kỹ năng của Linh hồn.', 'giao diện', lambda k: 'SoulsSkill'),
    'Trick':      ('09_luat_choi', 'Mô tả các Trick (chiêu) trong ván đấu.', 'giao diện', lambda k: 'Trick'),
    'FamRule':    ('09_luat_choi', 'Luật của Femme.', 'giao diện', lambda k: 'FamRule'),
    'Drink':      ('09_luat_choi', 'Tên các loại rượu.', 'giao diện', lambda k: 'Drink'),
    'Help':       ('10_giao_dien', 'Trang hướng dẫn.', 'giao diện', lambda k: 'Help'),
    'Item':       ('10_giao_dien', 'Vật phẩm, ghi chú (MEMO).', 'giao diện', lambda k: 'Item'),
    'UI':         ('10_giao_dien', 'Nút bấm, menu, cài đặt. Các dòng SYS_05BTN_LNG_* là tên ngôn ngữ: KHÔNG cần dịch (sẽ tự thay).', 'giao diện', lambda k: 'UI'),
    'System':     ('10_giao_dien', 'Thông báo hệ thống, màn hình khởi động, lưu/tải.', 'giao diện', lambda k: 'System'),
    'Trophy':     ('10_giao_dien', 'Tên và mô tả thành tựu Steam.', 'giao diện', lambda k: 'Trophy'),
    'DEMO':       ('10_giao_dien', 'Chữ của bản demo (có thể không xuất hiện ở bản đầy đủ).', 'giao diện', lambda k: 'DEMO'),
}

def place(asset, key):
    folder, desc, who, fn = RULES[asset]
    g = fn(key)
    name = g if g in (asset,) else f'{asset}_{g}'
    return folder, name, desc, who
