"""Tao trinh cai CaiVietHoa-DrunkenGoddess.exe: ung dung WinForms goc (khong webview), .NET Framework 4 co san trong Windows.
python -I scripts/build_exe.py
Ra: web/dist/CaiVietHoa-DrunkenGoddess.exe
"""
import os, sys, subprocess, json, gzip
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROOT, MOD_NAME
import build_web

FW = os.path.join(os.environ.get('WINDIR', r'C:\Windows'), r'Microsoft.NET\Framework64\v4.0.30319')
CSC = os.path.join(FW, 'csc.exe')
INST = os.path.join(ROOT, 'installer')
WORK = os.path.join(INST, '_build')
DIST = os.path.join(ROOT, 'web', 'dist')


def main():
    os.makedirs(WORK, exist_ok=True); os.makedirs(DIST, exist_ok=True)
    cfg, rows, samples = build_web.data()
    build_web.template()
    data = json.dumps({'cfg': cfg, 'rows': rows, 'samples': samples}, ensure_ascii=False, separators=(',', ':')).encode()
    open(os.path.join(WORK, 'data.json.gz'), 'wb').write(gzip.compress(data, 9, mtime=0))
    base = os.path.join(build_web.WORK, MOD_NAME)
    open(os.path.join(WORK, 'tpl.utoc'), 'wb').write(open(base + '.utoc', 'rb').read())
    open(os.path.join(WORK, 'tpl.pak'), 'wb').write(open(base + '.pak', 'rb').read())
    open(os.path.join(WORK, 'tpl.ucas.gz'), 'wb').write(gzip.compress(open(base + '.ucas', 'rb').read(), 9, mtime=0))
    out = os.path.join(DIST, 'CaiVietHoa-DrunkenGoddess.exe')
    res = ['data.json.gz', 'tpl.utoc', 'tpl.ucas.gz', 'tpl.pak']
    args = [CSC, '/nologo', '/target:winexe', '/optimize+', '/platform:anycpu', '/codepage:65001',
            '/reference:System.dll', '/reference:System.Core.dll', '/reference:System.Drawing.dll',
            '/reference:System.Windows.Forms.dll', '/reference:' + os.path.join(FW, 'System.Web.Extensions.dll'),
            '/win32icon:' + os.path.join(INST, 'assets', 'icon.ico'),
            '/resource:' + os.path.join(INST, 'assets', 'femme.gif') + ',femme.gif',
            *['/resource:' + os.path.join(WORK, r) + ',' + r for r in res],
            '/out:' + out, os.path.join(INST, 'Engine.cs'), os.path.join(INST, 'App.cs')]
    r = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if r.stdout.strip() or r.stderr.strip(): print(r.stdout, r.stderr)
    if r.returncode: raise SystemExit('csc loi')
    print(f'{out}  ({os.path.getsize(out) / 1024:.0f} KB)')


if __name__ == '__main__':
    build_web.main()
    main()
