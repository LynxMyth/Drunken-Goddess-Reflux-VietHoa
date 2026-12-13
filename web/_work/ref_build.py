# Ban tham chieu Python cho bo dong goi web: in ra json du lieu + file mod de so voi node
import sys, os, json
sys.path.insert(0, 'scripts'); sys.stdout.reconfigure(encoding='utf-8')
import preset as P, build_web as BW
from iostore_patch import Container, zen_split, zen_join
from locdata import parse, build as build_loc
MENU = [{'slot': 'fr', 'label': 'Tiếng Việt · Tôi / Nữ', 'combo': {'femme': 'Tôi', 'player': 'P-Fem'}, 'ten': None},
        {'slot': 'de', 'label': 'Tiếng Việt · Tui / Lynx', 'combo': {'femme': 'Tui (kiểu 1)', 'player': 'P-Neu/Custom'}, 'ten': 'Lynx'},
        {'slot': 'it', 'label': 'Tiếng Việt · Tui lầy / Nam', 'combo': {'femme': 'Tui (kiểu 2)', 'player': 'P-Masc'}, 'ten': None},
        {'slot': 'pl', 'label': 'Tiếng Việt · Chị / Gọi tên', 'combo': {'femme': 'Chị', 'player': 'P-Neu/Custom'}, 'ten': 'Mây Đỏ'},
        {'slot': 'ru', 'label': 'Tiếng Việt · Em / Trung tính', 'combo': {'femme': 'Em', 'player': 'P-Neu'}, 'ten': None},
        {'slot': 'es', 'label': 'Tiếng Việt · Tôi / Kiểu 4', 'combo': {'femme': 'Tôi', 'player': 'P-Fem-D'}, 'ten': None},
        {'slot': 'es-419', 'label': 'Tiếng Việt · Em / Lynx (Darling)', 'combo': {'femme': 'Em', 'player': 'P-Neu/Custom-D'}, 'ten': 'Lynx'}]
cfg_json, rows_out, samples = BW.data()
json.dump({'cfg': cfg_json, 'rows': rows_out, 'menu': MENU}, open('web/_work/test_in.json', 'w', encoding='utf-8'), ensure_ascii=False)
cfg = P.Config(); rows = P.load_content()
base = 'web/_work/zzz_VietHoaXungHo_P'
c = Container(open(base + '.utoc', 'rb').read(), open(base + '.ucas', 'rb').read())
LNG = {'fr': 'SYS_05BTN_LNG_060', 'de': 'SYS_05BTN_LNG_070', 'it': 'SYS_05BTN_LNG_100', 'pl': 'SYS_05BTN_LNG_120', 'ru': 'SYS_05BTN_LNG_050', 'es': 'SYS_05BTN_LNG_080', 'es-419': 'SYS_05BTN_LNG_090'}
ctxs = [P.Ctx(cfg, m['combo'], m['ten']) for m in MENU]
for i, ch in enumerate(c.chunks):
    if c.ids[i][11] != 1: continue
    h, e, p = zen_split(ch); d = parse(e); C = [x.lower() for x in d['cultures']]
    for ent in d['entries']:
        row = rows.get(ent['key'], (None, {}))[1]; en = ent['texts'][C.index('en')]
        for m, ctx in zip(MENU, ctxs):
            t = ctx.resolve(row); ent['texts'][C.index(m['slot'])] = t if t is not None else en
            if ent['key'] == LNG[m['slot']]: ent['texts'] = [m['label']] * len(ent['texts'])
    c.chunks[i] = zen_join(h, build_loc(d), p)
t, u = c.write()
open('web/_work/ref.utoc', 'wb').write(t); open('web/_work/ref.ucas', 'wb').write(u)
print('ref ok', len(t), len(u))
