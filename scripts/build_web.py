"""Tao ban web (1 file HTML tu chua) va du lieu cho trinh cai .exe.
python -I scripts/build_web.py
Ra: web/dist/viethoa-pukey.html
"""
import re, shutil, sys, os, json, gzip, base64, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.stdout.reconfigure(encoding='utf-8')
import preset as P
from common import ROOT, FIELDS, RETOC, MOD_NAME, norm
from locdata import lp

WEB = os.path.join(ROOT, 'web')
WORK = os.path.join(WEB, '_work')
DIST = os.path.join(WEB, 'dist')

# Ten hien thi than thien cho nguoi choi
UI = {  # ten ngan, goi y, mo ta cho nguoi choi
    'Tôi': ('Tôi', 'Chuẩn như bản gốc', 'Femme xưng “tôi”, giọng như bản gốc: ngọt ngào, chiếm hữu, hơi đáng sợ.'),
    'Tui (kiểu 1)': ('Tui', 'Như “Tôi”, gần gũi hơn', 'Giống hệt “Tôi”, chỉ đổi thành “tui” cho gần gũi.'),
    'Tui (kiểu 2)': ('Tui (lố)', 'Nghịch, lầy lội', 'Femme xưng “tui”, localize nhiều hơn.'),
    'Chị': ('Chị', 'Đàn chị lả lơi', 'Femme làm đàn chị lả lơi, cưng chiều và trêu bạn như đứa em.'),
    'Em': ('Em', 'Ngọt ngào, nũng nịu', 'Femme làm bé ngọt ngào, nũng nịu, bám bạn không rời.'),
    'P-Fem': ('Fem 1', '', ''),
    'P-Masc': ('Masc 1', '', ''),
    'P-Neu': ('Neu 1', '', ''),
    'P-Neu/Custom': ('Gọi tên 1', '', 'Như Neu 1, nhưng Femme ưu tiên gọi thẳng tên bạn.'),
    'P-Fem-D': ('Fem 2', '', ''),
    'P-Masc-D': ('Masc 2', '', ''),
    'P-Neu-D': ('Neu 2', '', ''),
    'P-Neu/Custom-D': ('Gọi tên 2', '', 'Như Gọi tên 1, nhưng lời gọi thân mật vẫn là “Darling”.'),
}
# Link repo GitHub (để trống thì trang web ẩn các link GitHub)
GITHUB_URL = 'https://github.com/LynxMyth/Drunken-Goddess-Reflux-VietHoa'

SAMPLES = ['EVE_000_000', 'EVE_022_020', 'BAR_TALK_PHASE020_020_000', 'EVE_END08_040', 'EVE_030_050',
           'BAR_TALK_CHALLENGE_092_010', 'BAR_TALK_PHASE030_060_000', 'EVE_040_020', 'EVE_120_000',
           'BATTLE_D-TRICK_PHASE020_010', 'BAR_TALK_PHASE030_000_000', 'EVE_023_040']


def b64gz(data):
    return base64.b64encode(gzip.compress(data, 9, mtime=0)).decode()


def template():
    base = os.path.join(WORK, MOD_NAME)
    if not os.path.exists(base + '.utoc'):
        os.makedirs(WORK, exist_ok=True)
        subprocess.run([RETOC, 'to-zen', '--version', 'UE5_7', lp(os.path.join(ROOT, 'extract', 'legacy')), base + '.utoc'], check=True)
    return {ext: b64gz(open(base + '.' + ext, 'rb').read()) for ext in ('utoc', 'ucas', 'pak')}


def data():
    cfg = P.Config()
    if cfg.errors: raise SystemExit('\n'.join(cfg.errors))
    rows = P.load_content()
    errs, _, _ = P.validate(rows, cfg, [])
    if errs: raise SystemExit('Ban dich con loi:\n' + '\n'.join(errs[:20]))
    presets = []
    for g, info in cfg.groups.items():
        for name, p in info['presets'].items():
            short, hint, desc = UI.get(name, (p['ten_ngan'], '', p['mo_ta']))
            presets.append({'name': name, 'group': g, 'parent': p['parent'], 'thay_tu': p['thay_tu'],
                            'tranh_lap': p['tranh_lap'], 'short': short, 'hint': hint, 'desc': desc})
    groups = [{'id': g, 'ten': info['ten'], 'presets': list(info['presets'])} for g, info in cfg.groups.items()]
    var_rules = [[terms, vars_, key] for terms, vars_, key in cfg.var_rules]
    out_rows = {}
    for key, (rel, row) in rows.items():
        rules = [[k, v] for k, v in row.items() if k not in FIELDS and isinstance(v, str)]
        vi, who = row.get('vi', ''), row.get('nguoi_noi', '')
        if not vi and not rules: continue
        r = {}
        if vi: r['vi'] = vi
        if who: r['who'] = who
        if rules: r['rules'] = rules
        out_rows[key] = r
    samples = [{'key': k, 'ja': rows[k][1]['ja'], 'tone': ('tan' if 'yeu_tan' in rows[k][1]['vi'].lower() else
                'nghiem' if 'yeu_nghiem' in rows[k][1]['vi'].lower() else 'yeu')} for k in SAMPLES if k in rows]
    cfg_json = {'groups': groups, 'presets': presets, 'varRules': var_rules}
    return cfg_json, out_rows, samples


def main():
    cfg_json, rows, samples = data()
    tpl = template()
    video = base64.b64encode(open(os.path.join(WEB, 'assets', 'femme.mp4'), 'rb').read()).decode()
    payload = {'cfg': cfg_json, 'rows': b64gz(json.dumps(rows, ensure_ascii=False, separators=(',', ':')).encode()),
               'samples': samples, 'tpl': tpl, 'modName': MOD_NAME}
    src = os.path.join(WEB, 'src')
    html = open(os.path.join(src, 'index.html'), encoding='utf-8').read()
    def put(marker, text):
        nonlocal html
        assert marker in html, marker
        html = html.replace(marker, text)
    put('/*__ENGINE__*/', open(os.path.join(src, 'engine.js'), encoding='utf-8').read())
    put('/*__APP__*/', open(os.path.join(src, 'app.js'), encoding='utf-8').read())
    put('"__DATA__"', json.dumps(payload, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    put('__FEMME_VIDEO__', 'data:video/mp4;base64,' + video)
    if GITHUB_URL:
        html = html.replace('__GITHUB__', GITHUB_URL.rstrip('/')).replace('<!--GH-->', '').replace('<!--/GH-->', '')
    else:
        html = re.sub(r'<!--GH-->.*?<!--/GH-->\n?', '', html, flags=re.S)
    assert '__GITHUB__' not in html
    os.makedirs(DIST, exist_ok=True)
    out = os.path.join(DIST, 'viethoa-pukey.html')
    open(out, 'w', encoding='utf-8', newline='\n').write(html)
    pub = os.path.join(WEB, 'public')   # robots.txt, sitemap.xml, og.jpg, favicon.ico: chép kèm lên server
    for f in os.listdir(pub):
        shutil.copyfile(os.path.join(pub, f), os.path.join(DIST, f))
    print(f'{out}  ({os.path.getsize(out) / 1024:.0f} KB, {len(rows)} dong, {len(samples)} cau mau)')


if __name__ == '__main__':
    main()
