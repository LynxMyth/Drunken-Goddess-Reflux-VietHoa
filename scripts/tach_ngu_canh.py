"""Tach chu cua game thanh cac file .toml theo ngu canh trong dich/noi_dung/.
Chay lai sau khi game cap nhat: chi THEM dong moi vao cuoi file, khong dung toi phan da dich.
python -I scripts/tach_ngu_canh.py
"""
import sys, os, glob, tomllib, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locdata import parse, lp
from common import SRC_TEXT, NOI_DUNG, toml_str, toml_key
from ngucanh import place

files = collections.OrderedDict()
for f in sorted(glob.glob(lp(SRC_TEXT) + '\\*.uexp')):
    asset = os.path.basename(f)[len('DA_LocalizeTextData_'):-5]
    d = parse(open(f, 'rb').read()); C = [c.lower() for c in d['cultures']]
    for e in d['entries']:
        folder, name, desc, who = place(asset, e['key'])
        t = dict(zip(C, e['texts']))
        files.setdefault((folder, name), {'asset': asset, 'desc': desc, 'who': who, 'rows': []})['rows'].append(
            (e['key'], t['ja'] or '', t['en'] or ''))

def row_text(key, ja, en):
    return f"\n[{toml_key(key)}]\nja = {toml_str(ja)}\nen = {toml_str(en)}\nvi = \"\"\n"

made = added = 0
for (folder, name), info in files.items():
    path = lp(os.path.join(NOI_DUNG, folder, name + '.toml'))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path):
        have = set(tomllib.loads(open(path, encoding='utf-8').read()))
        new = [r for r in info['rows'] if r[0] not in have]
        if new:
            with open(path, 'a', encoding='utf-8') as f:
                f.write('\n# --- dòng mới sau khi game cập nhật ---\n' + ''.join(row_text(*r) for r in new))
            added += len(new)
        continue
    head = (f"# Ngữ cảnh: {info['desc']}\n"
            f"# Người nói chủ yếu: {info['who']}\n"
            f"# Nguồn trong game: DA_LocalizeTextData_{info['asset']} ({len(info['rows'])} dòng)\n"
            f"# Cách điền: xem dich/HUONG_DAN_DICH.md. Chỉ sửa 'vi', 'ghi_chu', 'nguoi_noi' và thêm dòng quy tắc preset.\n"
            f"# 'ja' (bản gốc) và 'en' chỉ để tham khảo, sửa cũng không có tác dụng.\n")
    open(path, 'w', encoding='utf-8', newline='\n').write(head + ''.join(row_text(*r) for r in info['rows']))
    made += 1
print(f'Tao {made} file moi, them {added} dong moi vao file cu. Tong {len(files)} file ngu canh.')
