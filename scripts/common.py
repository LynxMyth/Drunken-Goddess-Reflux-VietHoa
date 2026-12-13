"""Duong dan va tien ich dung chung cho du an Viet hoa."""
import os, sys, re, unicodedata
from locdata import lp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT_REL = os.path.join('PUKEY_GODDESS_SHOT_TRICK', 'Content', 'Bacchus', 'Text')
SRC_TEXT = os.path.join(ROOT, 'extract', 'legacy', TEXT_REL)
DICH = os.path.join(ROOT, 'dich')
NOI_DUNG = os.path.join(DICH, 'noi_dung')
PRESETS = os.path.join(DICH, 'presets.toml')
MENU = os.path.join(DICH, 'menu.toml')
BUILD = os.path.join(ROOT, 'build')
RETOC = os.path.join(ROOT, 'tools', 'retoc', 'retoc.exe')
MOD_NAME = 'zzz_VietHoaXungHo_P'

# Cac truong co dinh trong moi dong noi dung; moi khoa khac la mot quy tac preset
FIELDS = {'ja', 'en', 'vi', 'ghi_chu', 'nguoi_noi'}

def norm(name):
    """Chuan hoa ten preset: bo khoang trang, khong phan biet hoa thuong."""
    return re.sub(r'\s+', '', unicodedata.normalize('NFC', name)).lower()

def toml_str(s):
    out = ['"']
    for ch in s:
        if ch == '\\': out.append('\\\\')
        elif ch == '"': out.append('\\"')
        elif ch == '\n': out.append('\\n')
        elif ch == '\t': out.append('\\t')
        elif ch == '\r': continue
        elif ord(ch) < 0x20 or ord(ch) == 0x7f: out.append('\\u%04x' % ord(ch))
        else: out.append(ch)
    out.append('"'); return ''.join(out)

def toml_key(k):
    return k if re.fullmatch(r'[A-Za-z0-9_-]+', k) else toml_str(k)

def find_game():
    """Tim thu muc cai game qua cac thu vien Steam."""
    cands = [r'C:\Program Files (x86)\Steam']
    vdf = os.path.join(cands[0], 'steamapps', 'libraryfolders.vdf')
    if os.path.exists(vdf):
        cands += [p.replace('\\\\', '\\') for p in re.findall(r'"path"\s+"([^"]+)"', open(vdf, encoding='utf-8', errors='ignore').read())]
    for c in cands:
        g = os.path.join(c, 'steamapps', 'common', 'PUKEY_GODDESS_SHOT_TRICK')
        if os.path.isdir(os.path.join(g, 'PUKEY_GODDESS_SHOT_TRICK', 'Content', 'Paks')): return g
    return None

def paks_dir(game): return os.path.join(game, 'PUKEY_GODDESS_SHOT_TRICK', 'Content', 'Paks')
