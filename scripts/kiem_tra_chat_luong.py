"""Soat chat luong ban dich (bo sung cho nut "Kiem tra loi" cua bo chon).
python -I scripts/kiem_tra_chat_luong.py                      -> toan bo, tom tat
python -I scripts/kiem_tra_chat_luong.py --chi-tiet           -> liet ke tung dong
python -I scripts/kiem_tra_chat_luong.py <file/thu muc> ...   -> chi kiem cac file do
"""
import sys, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import preset as P
from common import FIELDS, norm

DETAIL = '--chi-tiet' in sys.argv
cfg = P.Config(); rows = P.load_content()
from common import NOI_DUNG
paths = [a for a in sys.argv[1:] if not a.startswith('--')]
if paths:
    want = [os.path.relpath(os.path.abspath(a), NOI_DUNG).replace('/', '\\').rstrip('\\') for a in paths]
    rows = {k: v for k, v in rows.items() if any(v[0] == w or v[0].startswith(w + '\\') for w in want)}
    print(f'Chi kiem {len(rows)} dong trong: {", ".join(want)}')
THOAI = ('01', '02', '03', '04', '05', '06')          # thu muc thoai Femme
femme_only = {norm(n) for n in cfg.groups['femme']['presets']}

def texts(row):
    return [(x, v) for x, v in row.items() if (x == 'vi' or x not in FIELDS) and isinstance(v, str) and v.strip()]

checks = collections.OrderedDict((k, []) for k in (
    'A. Dau "…." thua dau cham',
    'B. "cưng" viet cung trong quy tac/vi (nen dung {{yeu}})',
    'C. Nhieu dong (\\n) hon ban goc (de tran khung)',
    'D. Chu giao dien dai hon nhieu so voi tieng Anh',
    'E. Quy tac giong y het vi (thua)',
    'F. Thoai Femme co ダーリン nhung vi khong dung bien yeu/goi (xem lai)',
    'G. Dai tu NGUOI CHOI viet cung trong quy tac chi theo Femme (phai dung {{goi}}/{{yeu}})',
    'H. Goi nguoi choi 2 lan trong 1 cau (vd "Mây cần..., Mây à" / "tình yêu ... tình yêu")',
    'I. Dung {{yeu_nghiem}} ("quý cô") - chi nen rat hiem, xem lai tung cau',
    'J. {{yeu}} bi dung nhu DAI TU (chu ngu/tan ngu) - nen la {{goi}}; {{yeu}} chi de GOI',
    'K. Loi goi tro troi dau cau ("Tình yêu, ..." / "Quý cô. ...") - them ơi/à/nè hoac ghep cau',
    'L. "tôi" viet cung trong vi ma thieu quy tac Tui (kieu 2)/Chị/Em -> preset do se hien "tôi" (dung {{xung}})',
))
NEED_L = {norm('Tui (kiểu 2)'), norm('Chị'), norm('Em')}
YEU = r'\{\{\s*[Yy]eu\w*\s*\}\}'
# sau {{yeu}} ma la tu ngu (khong phai dau cau / tieu tu goi / "cua") -> dang dung nhu dai tu
J_RE = re.compile(YEU + r'(?!\s*(?:của|ơi|à|ạ|nè|nhé|nha|hen|ha|ới|yêu|ơ|$|[,.!?…~」』”"\)―—\-]))\s+\S')
J_PRE = re.compile(r'(?:là|cho|với|để|khi|thì|mà|rằng|nếu|vì|tại|thấy|giúp|bắt|nhìn|thương|yêu|thích|ghét|đợi|chờ|gặp|của)\s+' + YEU, re.I)
K_RE = re.compile(r'(?:^|\n)' + YEU + r'\s*[,.](?!\.)')
TEN = 'Zin'
H_CTX = [(f'{f} + P-Neu/Custom', P.Ctx(cfg, {'femme': f, 'player': 'P-Neu/Custom'}, TEN), TEN) for f in cfg.groups['femme']['presets']] + \
        [('Tôi + P-Masc', P.Ctx(cfg, {'femme': 'Tôi', 'player': 'P-Masc'}), 'tình yêu')]
# quy tac chi theo 1 preset Femme ap cho MOI preset nguoi choi -> khong duoc viet cung cach goi nguoi choi
HARD = {norm('Chị'): r'em', norm('Em'): r'anh|chị', norm('Tui (kiểu 2)'): r'bà|ông|bồ', norm('Tôi'): r'cô|anh|cậu'}
pair_rules = 0
for key, (rel, row) in rows.items():
    is_thoai = rel[:2] in THOAI
    for x, v in texts(row):
        if re.search(r'…\.(?!\.)', v): checks['A. Dau "…." thua dau cham'].append((rel, key, x, v))
        if is_thoai and re.search(r'(?<!\w)cưng(?!\w)', P.TOKEN.sub('', v), re.I) and row.get('nguoi_noi', '') not in ('Người chơi', 'Linh hồn'):
            checks['B. "cưng" viet cung trong quy tac/vi (nen dung {{yeu}})'].append((rel, key, x, v))
        if v.count('\n') > row.get('en', '').count('\n'):
            checks['C. Nhieu dong (\\n) hon ban goc (de tran khung)'].append((rel, key, x, f'en {row["en"].count(chr(10))} dong / vi {v.count(chr(10))} dong'))
        if rel[:2] in ('09', '10') and len(row.get('en', '')) <= 30 and len(v) > len(row['en']) * 1.6 + 4:
            checks['D. Chu giao dien dai hon nhieu so voi tieng Anh'].append((rel, key, x, f'{row["en"]!r} -> {v!r}'))
    rules = [x for x in row if x not in FIELDS]
    pairs = [x for x in rules if any(len(alt) > 1 for alt in P.parse_rule(x))]
    pair_rules += len(pairs)
    who = row.get('nguoi_noi', '').strip().lower()
    if is_thoai and (not who or 'femme' in who):
        for x in rules:
            alts = P.parse_rule(x)
            if isinstance(row[x], str) and all(len(a) == 1 and a[0] in HARD for a in alts):
                body = P.TOKEN.sub('', row[x])
                hit = re.findall(rf'(?<!\w)({HARD[alts[0][0]]})(?!\w)', body, flags=re.I)
                if hit: checks['G. Dai tu NGUOI CHOI viet cung trong quy tac chi theo Femme (phai dung {{goi}}/{{yeu}})'].append((rel, key, x, f'{hit} | {row[x]}'))
    if is_thoai and (not who or 'femme' in who):
        for name, ctx, word in H_CTX:
            try: out = ctx.resolve(row) or ''
            except KeyError: continue
            for line in out.split('\n'):
                if len(re.findall(rf'(?<!\w){word}(?!\w)', line, re.I)) >= 2:
                    checks['H. Goi nguoi choi 2 lan trong 1 cau (vd "Mây cần..., Mây à" / "tình yêu ... tình yêu")'].append((rel, key, name, line)); break
    if is_thoai and (not who or 'femme' in who):
        for x, v in texts(row):
            if J_RE.search(v) or J_PRE.search(v):
                checks['J. {{yeu}} bi dung nhu DAI TU (chu ngu/tan ngu) - nen la {{goi}}; {{yeu}} chi de GOI'].append((rel, key, x, v)); break
        for x, v in texts(row):
            if K_RE.search(v):
                checks['K. Loi goi tro troi dau cau ("Tình yêu, ..." / "Quý cô. ...") - them ơi/à/nè hoac ghep cau'].append((rel, key, x, v)); break
    if (is_thoai or rel.startswith('10')) and (not who or 'femme' in who) and re.search(r'(?<!\w)tôi(?!\w)', row.get('vi', ''), re.I):
        have = {t for x in rules for alt in P.parse_rule(x) for t in alt if len(alt) == 1}
        if NEED_L - have:
            checks['L. "tôi" viet cung trong vi ma thieu quy tac Tui (kieu 2)/Chị/Em -> preset do se hien "tôi" (dung {{xung}})'].append((rel, key, 'vi', row['vi']))
    for x, v in texts(row):
        if re.search(r'\{\{\s*yeu_nghiem', v, re.I):
            checks['I. Dung {{yeu_nghiem}} ("quý cô") - chi nen rat hiem, xem lai tung cau'].append((rel, key, x, v)); break
    for x in rules:
        if isinstance(row[x], str) and row[x].strip() == row.get('vi', '').strip():
            checks['E. Quy tac giong y het vi (thua)'].append((rel, key, x, row[x]))
    who = row.get('nguoi_noi', '').strip().lower()
    if is_thoai and 'ダーリン' in row.get('ja', '') and (not who or 'femme' in who) and row.get('vi', '').strip() \
            and not re.search(r'\{\{\s*(yeu|goi)', row['vi'], re.I):
        checks['F. Thoai Femme co ダーリン nhung vi khong dung bien yeu/goi (xem lai)'].append((rel, key, 'vi', row['vi']))

errs, warns, done = P.validate(rows, cfg, P.load_menu())
print(f'Kiem tra dinh dang: {len(errs)} loi, {len(warns)} canh bao, da dich {done}/{len(rows)}')
for e in errs[:30]: print('  LOI:', e)
for w in warns[:10]: print('  CANH BAO:', w)
print(f'Tong quy tac theo cap (vd "Chị + P-Fem"): {pair_rules}')
for name, items in checks.items():
    print(f'\n{name}: {len(items)}')
    for rel, key, x, v in (items if DETAIL else items[:5]):
        print(f'  {rel} [{key}] ({x}): {str(v)[:140]}')
    if not DETAIL and len(items) > 5: print(f'  ... (them {len(items) - 5}, chay voi --chi-tiet de xem het)')
