"""Doc preset/menu, chon cau theo to hop preset, kiem tra loi noi dung.

Quy tac chon (cho ca cau lan bien):
  1. Chi xet quy tac ma moi preset trong do deu dang duoc chon (truc tiep hoac qua ke_thua).
  2. Uu tien quy tac nhac TRUC TIEP toi preset con (preset co ke_thua) nhieu nhat.
  3. Sau do uu tien quy tac co nhieu preset nhat (cu the nhat).
  4. Hoa nhau thi lay quy tac viet truoc.  Khong quy tac nao khop -> 'vi' (mac dinh).
"""
import os, re, glob, itertools, tomllib
from locdata import lp
from common import PRESETS, MENU, NOI_DUNG, FIELDS, norm, toml_str

TOKEN = re.compile(r'\{\{\s*([^{}\s]+)\s*\}\}')
PLACEHOLDER = re.compile(r'\{\d+\}')
PRESET_KEYS = {'ten_ngan', 'mo_ta', 'ke_thua', 'thay_tu', 'tranh_lap'}


class Config:
    def __init__(self):
        raw = tomllib.loads(open(lp(PRESETS), encoding='utf-8').read())
        self.groups, self.index, self.var_rules = {}, {}, []
        for g, items in raw.items():
            if g == 'to_hop': continue
            presets = {}
            for name, val in items.items():
                if name.startswith('_') or not isinstance(val, dict): continue
                p = {'name': name, 'group': g, 'ten_ngan': val.get('ten_ngan', name), 'mo_ta': val.get('mo_ta', ''),
                     'parent': norm(val['ke_thua']) if val.get('ke_thua') else None,
                     'thay_tu': val.get('thay_tu', {}), 'tranh_lap': bool(val.get('tranh_lap')),
                     'vars': {k.lower(): v for k, v in val.items() if k not in PRESET_KEYS}}
                presets[name] = p
                if norm(name) in self.index: raise ValueError(f'presets.toml: ten preset bi trung: {name}')
                self.index[norm(name)] = p
                if p['vars']: self.var_rules.append(([norm(name)], p['vars'], name))
            self.groups[g] = {'ten': items.get('_ten_nhom', g), 'presets': presets}
        for key, vars_ in raw.get('to_hop', {}).items():
            self.var_rules.append(([norm(t) for t in key.split('+') if t.strip()], {k.lower(): v for k, v in vars_.items()}, key))
        self.errors = []
        for p in self.index.values():
            seen, cur = set(), p
            while cur['parent']:
                if cur['parent'] not in self.index:
                    self.errors.append(f'presets.toml: "{cur["name"]}" ke_thua preset khong ton tai'); break
                par = self.index[cur['parent']]
                if par['group'] != p['group']: self.errors.append(f'presets.toml: "{p["name"]}" ke_thua preset khac nhom')
                if cur['parent'] in seen: self.errors.append(f'presets.toml: vong lap ke_thua o "{p["name"]}"'); break
                seen.add(cur['parent']); cur = par
        for terms, _, key in self.var_rules:
            for t in terms:
                if t not in self.index: self.errors.append(f'presets.toml: [to_hop."{key}"] co preset khong ton tai: {t}')

    def chain(self, name):
        out, cur = [], self.index.get(norm(name))
        while cur and cur['name'] not in out and len(out) < 10:
            out.append(cur['name']); cur = self.index.get(cur['parent']) if cur['parent'] else None
        return out

    def all_combos(self):
        names = [list(info['presets']) for info in self.groups.values()]
        for c in itertools.product(*names): yield dict(zip(self.groups, c))


class Ctx:
    """Mot to hop preset da chon (+ ten nguoi choi)."""
    def __init__(self, cfg, combo, ten=None):
        self.cfg, self.combo, self.ten = cfg, combo, ten
        self.depth = {}       # ten chuan hoa -> (nhom, do sau, nhom co ke thua?)
        self.thay = []        # (preset con, {tu: thay})
        for g, name in combo.items():
            ch = cfg.chain(name)
            for d, n in enumerate(ch): self.depth[norm(n)] = (g, d, len(ch) > 1)
            for n in ch:
                p = cfg.index[norm(n)]
                if p['thay_tu']: self.thay.append((norm(n), p['thay_tu']))
        self.vars = {}
        names = set()
        for _, v, _ in cfg.var_rules: names.update(v)
        for var in names:
            best = None
            for i, (terms, vars_, _) in enumerate(cfg.var_rules):
                if var not in vars_: continue
                s = self.score(terms)
                if s is not None and (best is None or s > best[0]): best = (s, -i, vars_[var])
            if best: self.vars[var] = best[2]
        if ten: self.vars['ten'] = ten
        # tranh_lap: trong 1 dong, tu goi da xuat hien roi thi lan sau dung gia tri cua preset cha
        self.fb = None
        for g, name in combo.items():
            p = cfg.index.get(norm(name))
            if p and p['tranh_lap'] and p['parent'] and not getattr(cfg, '_building_fb', False):
                alt = dict(combo); alt[g] = cfg.index[p['parent']]['name']
                cfg._building_fb = True
                try: self.fb = Ctx(cfg, alt, ten)
                finally: cfg._building_fb = False

    def score(self, terms):
        if not terms: return None
        groups, direct_child = set(), 0
        for t in terms:
            if t not in self.depth: return None
            g, d, inherits = self.depth[t]
            if g in groups: return None
            groups.add(g)
            if d == 0 and inherits: direct_child += 1
        return (direct_child, len(terms))

    def pick(self, row):
        """-> (text, ten quy tac hoac None)"""
        best = None
        for i, (k, v) in enumerate(row.items()):
            if k in FIELDS or not isinstance(v, str): continue
            for alt in parse_rule(k):
                s = self.score(alt)
                if s is not None and (best is None or (s, -i) > best[0]): best = ((s, -i), v, k)
        return (best[1], best[2]) if best else (row.get('vi', ''), None)

    def value(self, name, depth=0):
        low = name.lower()
        if low not in self.vars: raise KeyError(name)
        v = self.expand(self.vars[low], depth + 1) if depth < 5 else self.vars[low]
        return v[:1].upper() + v[1:] if name[:1].isupper() else v

    def expand(self, text, depth=0):
        if depth or not self.fb:
            return TOKEN.sub(lambda m: self.value(m.group(1), depth), text)
        out, pos = '', 0          # ca cau (moi dong) tinh chung: da goi roi thi lan sau dung gia tri cha
        for m in TOKEN.finditer(text):
            out += text[pos:m.start()]; pos = m.end()
            v = self.value(m.group(1))
            if v and self.ten and v.lower() == self.ten.lower() and re.search(rf'(?<!\w){re.escape(v)}(?!\w)', out, re.I):
                try: v = self.fb.value(m.group(1))
                except KeyError: pass
            out += v
        return out + text[pos:]

    def resolve(self, row):
        """Chuoi cuoi cung, hoac None neu chua dich."""
        text, rule = self.pick(row)
        if not text.strip(): return None
        text = text.replace('\r\n', '\n')
        who = row.get('nguoi_noi', '').strip().lower()
        if self.thay and (not who or 'femme' in who):
            direct = {t for alt in (parse_rule(rule) if rule else []) for t in alt}
            for owner, table in self.thay:
                if owner in direct: continue          # cau viet rieng cho preset nay: giu nguyen
                for a, b in table.items():
                    text = re.sub(rf'(?<!\w){re.escape(a)}(?!\w)', b, text)
        return self.expand(text)


def parse_rule(key):
    """'P-Fem + Em | P-Neu' -> [[p-fem, em], [p-neu]]"""
    return [[norm(t) for t in alt.split('+') if t.strip()] for alt in key.split('|')]


def load_menu():
    if not os.path.exists(lp(MENU)): return []
    return tomllib.loads(open(lp(MENU), encoding='utf-8').read()).get('muc', [])


def save_menu(items):
    out = ['# Các mục hiện trong Cài đặt -> Ngôn ngữ của game. Mỗi mục = 1 tổ hợp preset.',
           '# File này do công cụ chon_xung_ho.pyw ghi; sửa tay cũng được.',
           '# slot: ngôn ngữ gốc bị thay. Dùng được: fr de it es es-419 pt-br pl ru (tr, en nếu cần).',
           '# ten_nguoi_choi: tên dùng cho biến {{ten}} (preset P-Neu/Custom).', '']
    for m in items:
        chon = ', '.join(f'{k} = {toml_str(v)}' for k, v in m['chon'].items())
        out += ['[[muc]]', f'slot = {toml_str(m["slot"])}', f'ten = {toml_str(m["ten"])}']
        if m.get('ten_nguoi_choi'): out.append(f'ten_nguoi_choi = {toml_str(m["ten_nguoi_choi"])}')
        out += [f'chon = {{ {chon} }}', '']
    open(lp(MENU), 'w', encoding='utf-8', newline='\n').write('\n'.join(out))


def load_content():
    """{key: (duong dan tuong doi, dict dong)} theo thu tu file."""
    rows = {}
    for f in sorted(glob.glob(lp(NOI_DUNG) + '\\*\\*.toml')):
        rel = os.path.relpath(f, lp(NOI_DUNG))
        try: data = tomllib.loads(open(f, encoding='utf-8').read())
        except tomllib.TOMLDecodeError as e: raise ValueError(f'{rel}: loi cu phap TOML: {e}')
        for k, v in data.items():
            if isinstance(v, dict): rows[k] = (rel, v)
    return rows


def validate(rows, cfg, menu):
    errs, warns = list(cfg.errors), []
    known_vars = {'ten'}
    for _, v, _ in cfg.var_rules: known_vars.update(v)
    done = 0
    for key, (rel, row) in rows.items():
        en = row.get('en', '')
        if row.get('vi', '').strip(): done += 1
        rules = [(k, v) for k, v in row.items() if k not in FIELDS]
        for k, v in rules:
            if not isinstance(v, str): errs.append(f'{rel} [{key}]: "{k}" phai la chuoi'); continue
            for alt in parse_rule(k):
                for t in alt:
                    if t not in cfg.index: errs.append(f'{rel} [{key}]: quy tac "{k}" co preset khong ton tai: "{t}"')
                gs = [cfg.index[t]['group'] for t in alt if t in cfg.index]
                if len(gs) != len(set(gs)): errs.append(f'{rel} [{key}]: quy tac "{k}" co 2 preset cung nhom (khong bao gio khop)')
        if not row.get('vi', '').strip() and rules:
            warns.append(f'{rel} [{key}]: co quy tac preset nhung "vi" (mac dinh) dang trong')
        for k, v in [('vi', row.get('vi', ''))] + rules:
            if not isinstance(v, str) or not v.strip(): continue
            if sorted(PLACEHOLDER.findall(v)) != sorted(PLACEHOLDER.findall(en)):
                errs.append(f'{rel} [{key}] ({k}): so cho {{0}} khac ban goc: {PLACEHOLDER.findall(en)}')
            for t in TOKEN.findall(v):
                if t.lower() not in known_vars: errs.append(f'{rel} [{key}] ({k}): bien {{{{{t}}}}} khong co trong presets.toml')
    # thu moi to hop: bien nao thieu?
    missing = {}
    if not errs:
        for combo in cfg.all_combos():
            ctx = Ctx(cfg, combo, ten='Tên')
            for key, (rel, row) in rows.items():
                try: ctx.resolve(row)
                except KeyError as k:
                    missing.setdefault((str(k), ' + '.join(combo.values())), []).append(f'{rel} [{key}]')
    for (var, combo), where in missing.items():
        errs.append(f'bien {var} khong co gia tri khi chon {combo} (vd {where[0]}, tong {len(where)} dong) -> them vao presets.toml')
    slots = [m.get('slot') for m in menu]
    if len(slots) != len(set(slots)): errs.append('menu.toml: co slot bi dung 2 lan')
    for m in menu:
        for g, n in m.get('chon', {}).items():
            if norm(n) not in cfg.index: errs.append(f'menu.toml: muc "{m.get("ten")}" chon preset khong ton tai: {n}')
        if set(cfg.groups) - set(m.get('chon', {})):
            errs.append(f'menu.toml: muc "{m.get("ten")}" chua chon du cac nhom {sorted(cfg.groups)}')
        elif not m.get('ten_nguoi_choi'):
            ctx = Ctx(cfg, m['chon'])
            if any('{{ten}}' in v.replace(' ', '') for v in ctx.vars.values()):
                errs.append(f'menu.toml: muc "{m.get("ten")}" can ten_nguoi_choi')
    return errs, warns, done
