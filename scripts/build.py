"""Dong goi ban dich thanh mod cho game, moi muc trong menu.toml = 1 ngon ngu trong game.
python -I scripts/build.py            -> chi build vao build/mod
python -I scripts/build.py --cai      -> build roi chep vao Content/Paks/~mods cua game
python -I scripts/build.py --go       -> go mod khoi game
"""
import sys, os, glob, struct, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from locdata import parse, build as build_uexp, lp
from common import ROOT, SRC_TEXT, TEXT_REL, BUILD, RETOC, MOD_NAME, find_game, paks_dir
import preset as P

LNG_KEY = {'en': 'SYS_05BTN_LNG_000', 'ja': 'SYS_05BTN_LNG_010', 'zh-hans': 'SYS_05BTN_LNG_020',
           'zh-hant': 'SYS_05BTN_LNG_030', 'ko': 'SYS_05BTN_LNG_040', 'ru': 'SYS_05BTN_LNG_050',
           'fr': 'SYS_05BTN_LNG_060', 'de': 'SYS_05BTN_LNG_070', 'es': 'SYS_05BTN_LNG_080',
           'es-419': 'SYS_05BTN_LNG_090', 'it': 'SYS_05BTN_LNG_100', 'pt-br': 'SYS_05BTN_LNG_110',
           'pl': 'SYS_05BTN_LNG_120', 'tr': 'SYS_05BTN_LNG_130', 'th': 'SYS_05BTN_LNG_140'}
SLOTS_OK = ['fr', 'de', 'it', 'es', 'es-419', 'pt-br', 'pl', 'ru', 'tr', 'en']

def patch_header(uasset, old_e, new_e):
    a = bytearray(uasset); A = len(a)
    for old, new in ((old_e - 4, new_e - 4), (A + old_e - 4, A + new_e - 4)):
        hits = [i for i in range(len(a) - 7) if struct.unpack_from('<q', a, i)[0] == old]
        if len(hits) != 1: raise RuntimeError(f'Khong tim thay duy nhat truong kich thuoc {old} ({hits})')
        struct.pack_into('<q', a, hits[0], new)
    return bytes(a)

def run(log=print):
    cfg = P.Config(); menu = P.load_menu(); rows = P.load_content()
    errs, warns, done = P.validate(rows, cfg, menu)
    for w in warns[:30]: log('CANH BAO: ' + w)
    if errs:
        for e in errs[:50]: log('LOI: ' + e)
        raise RuntimeError(f'{len(errs)} loi, sua truoc khi build.')
    if not menu: raise RuntimeError('menu.toml chua co muc nao.')
    for m in menu:
        if m['slot'] not in SLOTS_OK: raise RuntimeError(f'slot "{m["slot"]}" khong duoc phep')
    log(f'Da dich {done}/{len(rows)} dong (dong chua dich se hien tieng Anh).')
    stage = os.path.join(BUILD, 'stage'); out = os.path.join(BUILD, 'mod')
    shutil.rmtree(lp(BUILD), ignore_errors=True)
    os.makedirs(lp(os.path.join(stage, TEXT_REL))); os.makedirs(lp(out))
    seen = set()
    ctxs = [P.Ctx(cfg, m['chon'], m.get('ten_nguoi_choi')) for m in menu]
    for f in sorted(glob.glob(lp(SRC_TEXT) + '\\*.uexp')):
        raw = open(f, 'rb').read(); d = parse(raw); C = [c.lower() for c in d['cultures']]
        for e in d['entries']:
            seen.add(e['key'])
            row = rows.get(e['key'], (None, {}))[1]
            en = e['texts'][C.index('en')]
            for m, ctx in zip(menu, ctxs):
                try: t = ctx.resolve(row)
                except KeyError as k: raise RuntimeError(f'[{e["key"]}] bien {k} khong co trong preset da chon ({m["ten"]})')
                e['texts'][C.index(m['slot'])] = t if t is not None else en
                if e['key'] == LNG_KEY[m['slot']]: e['texts'] = [m['ten']] * len(e['texts'])
        new = build_uexp(d)
        dst = os.path.join(stage, TEXT_REL, os.path.basename(f))
        open(lp(dst), 'wb').write(new)
        open(lp(dst[:-5] + '.uasset'), 'wb').write(patch_header(open(f[:-5] + '.uasset', 'rb').read(), len(raw), len(new)))
    extra = set(rows) - seen
    if extra: log(f'CANH BAO: {len(extra)} dong trong noi_dung khong co trong game (vd {sorted(extra)[:3]})')
    r = subprocess.run([RETOC, 'to-zen', '--version', 'UE5_7', lp(stage), os.path.join(out, MOD_NAME + '.utoc')],
                       capture_output=True, text=True, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    if r.returncode: raise RuntimeError('retoc loi:\n' + r.stdout + r.stderr)
    log('Build xong: ' + ', '.join(f'{m["slot"]}="{m["ten"]}"' for m in menu))
    return out

def install(log=print):
    game = find_game()
    if not game: raise RuntimeError('Khong tim thay thu muc game.')
    mods = os.path.join(paks_dir(game), '~mods'); os.makedirs(mods, exist_ok=True)
    uninstall(lambda *_: None)
    for x in os.listdir(lp(os.path.join(BUILD, 'mod'))):
        shutil.copy2(lp(os.path.join(BUILD, 'mod', x)), os.path.join(mods, x))
    log('Da cai vao ' + mods)

def uninstall(log=print):
    game = find_game()
    if not game: raise RuntimeError('Khong tim thay thu muc game.')
    mods = os.path.join(paks_dir(game), '~mods'); n = 0
    for x in glob.glob(os.path.join(mods, MOD_NAME + '.*')): os.remove(x); n += 1
    log(f'Da go {n} file mod.' if n else 'Game chua cai mod.')

if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        if '--go' in sys.argv: uninstall()
        else:
            run()
            if '--cai' in sys.argv: install()
    except RuntimeError as e:
        print(e); sys.exit(1)
