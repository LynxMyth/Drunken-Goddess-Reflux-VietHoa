"""Bộ chọn xưng hô cho bản Việt hoá PUKEY GODDESS SHOT TRICK.

Nháy đúp để mở (cần Python 3.11+). Chọn preset cho từng nhóm, thêm tổ hợp vào menu
Ngôn ngữ của game, xem trước câu thoại, rồi build và cài mod.
"""
import os, sys, threading, queue, traceback
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'scripts'))
import preset as P                                   # noqa: E402
import build as B                                    # noqa: E402
from common import find_game, norm, NOI_DUNG         # noqa: E402
from locdata import lp                               # noqa: E402

SLOT_NAMES = {'fr': 'Français', 'de': 'Deutsch', 'it': 'Italiano', 'es': 'Español (España)',
              'es-419': 'Español (Latinoamérica)', 'pt-br': 'Português (Brasil)', 'pl': 'Polski',
              'ru': 'Русский', 'tr': 'Türkçe (không khuyên dùng)', 'en': 'English'}
DEFAULT_SLOTS = ['fr', 'de', 'it', 'es', 'es-419', 'pt-br', 'pl', 'ru']


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Việt hoá PUKEY GODDESS SHOT TRICK · Bộ chọn xưng hô')
        self.geometry('1180x780')
        self.q = queue.Queue()
        self.lists = {}
        self.build_ui()
        self.reload()
        self.after(100, self.pump)

    # ---------------- giao diện ----------------
    def build_ui(self):
        game = find_game()
        top = ttk.Frame(self, padding=6); top.pack(fill='x')
        ttk.Label(top, text='Game: ' + (game or 'KHÔNG TÌM THẤY'), foreground='#060' if game else '#a00').pack(side='left')
        ttk.Button(top, text='Tải lại preset & nội dung', command=self.reload).pack(side='right')

        body = ttk.PanedWindow(self, orient='horizontal'); body.pack(fill='both', expand=True, padx=6)
        left = ttk.Frame(body); body.add(left, weight=1)
        right = ttk.Frame(body); body.add(right, weight=2)

        self.group_frame = ttk.Frame(left); self.group_frame.pack(fill='both', expand=True)
        nf = ttk.Frame(left); nf.pack(fill='x', pady=2)
        ttk.Label(nf, text='Tên người chơi {{ten}} (cho P-Neu/Custom):').pack(side='left')
        self.name_var = tk.StringVar(value='Mây')
        e = ttk.Entry(nf, textvariable=self.name_var, width=16); e.pack(side='left', padx=4)
        e.bind('<KeyRelease>', lambda ev: self.preview())
        ttk.Button(nf, text='Gán tên cho mục đang chọn', command=self.set_player_name).pack(side='left')
        self.combo_lbl = ttk.Label(left, foreground='#05a', wraplength=470); self.combo_lbl.pack(fill='x')
        ttk.Button(left, text='➕ Thêm tổ hợp đang chọn vào menu game', command=self.add_combo).pack(fill='x', pady=4)

        mf = ttk.LabelFrame(left, text='Menu Ngôn ngữ trong game (tối đa 8–10 mục)', padding=4)
        mf.pack(fill='both', expand=True)
        self.tree = ttk.Treeview(mf, columns=('slot', 'ten', 'chon'), show='headings', height=8)
        for c, w, t in (('slot', 60, 'Slot'), ('ten', 220, 'Tên hiện trong game'), ('chon', 220, 'Preset')):
            self.tree.heading(c, text=t); self.tree.column(c, width=w, stretch=c != 'slot')
        self.tree.pack(fill='both', expand=True)
        self.tree.bind('<<TreeviewSelect>>', self.on_menu_select)
        bf = ttk.Frame(mf); bf.pack(fill='x', pady=2)
        ttk.Button(bf, text='Đổi tên', command=self.rename).pack(side='left')
        ttk.Label(bf, text=' Slot:').pack(side='left')
        self.slot_var = tk.StringVar()
        self.slot_box = ttk.Combobox(bf, textvariable=self.slot_var, values=list(SLOT_NAMES), width=8, state='readonly')
        self.slot_box.pack(side='left'); self.slot_box.bind('<<ComboboxSelected>>', self.change_slot)
        ttk.Button(bf, text='Xoá', command=self.remove).pack(side='right')

        af = ttk.Frame(left); af.pack(fill='x', pady=4)
        for t, cmd in (('Kiểm tra lỗi', self.check), ('Build', lambda: self.job(False)),
                       ('Build + cài vào game', lambda: self.job(True)), ('Gỡ mod', self.uninstall)):
            ttk.Button(af, text=t, command=cmd).pack(side='left', expand=True, fill='x', padx=1)

        pf = ttk.LabelFrame(right, text='Xem trước theo tổ hợp đang chọn', padding=4); pf.pack(fill='both', expand=True)
        row = ttk.Frame(pf); row.pack(fill='x')
        self.file_var = tk.StringVar()
        self.file_box = ttk.Combobox(row, textvariable=self.file_var, state='readonly', width=60)
        self.file_box.pack(side='left', fill='x', expand=True); self.file_box.bind('<<ComboboxSelected>>', lambda e: self.preview())
        self.only_rule = tk.BooleanVar(value=False)
        ttk.Checkbutton(row, text='Chỉ dòng có quy tắc preset', variable=self.only_rule, command=self.preview).pack(side='left')
        self.prev = tk.Text(pf, wrap='word', font=('Segoe UI', 10)); self.prev.pack(fill='both', expand=True)
        self.prev.tag_config('key', foreground='#888'); self.prev.tag_config('en', foreground='#555')
        self.prev.tag_config('vi', foreground='#000', font=('Segoe UI', 10, 'bold'))
        self.prev.tag_config('rule', foreground='#b05'); self.prev.tag_config('miss', foreground='#c60')

        self.log = tk.Text(self, height=8, wrap='word', background='#f6f6f6'); self.log.pack(fill='x', padx=6, pady=6)

    def build_groups(self):
        old = self.current() if self.lists else {}
        for w in self.group_frame.winfo_children(): w.destroy()
        self.lists = {}
        for g, info in self.cfg.groups.items():
            fr = ttk.LabelFrame(self.group_frame, text=info['ten'], padding=4); fr.pack(fill='both', expand=True, pady=2)
            lb = tk.Listbox(fr, height=min(8, max(3, len(info['presets']))), exportselection=False)
            names = list(info['presets'])
            for n in names: lb.insert('end', n)
            lb.pack(fill='x')
            desc = ttk.Label(fr, wraplength=430, foreground='#444'); desc.pack(fill='x')
            idx = names.index(old[g]) if old.get(g) in names else 0
            if names: lb.selection_set(idx)
            def on_sel(e, g=g, lb=lb, desc=desc, names=names):
                s = lb.curselection()
                if s:
                    p = self.cfg.groups[g]['presets'][names[s[0]]]
                    extra = ('\nKế thừa: ' + self.cfg.index[p['parent']]['name']) if p['parent'] else ''
                    desc.config(text=p['mo_ta'] + extra)
                self.preview()
            lb.bind('<<ListboxSelect>>', on_sel)
            self.lists[g] = (lb, names); on_sel(None)

    # ---------------- dữ liệu ----------------
    def reload(self):
        try:
            self.cfg = P.Config()
            self.menu = P.load_menu()
            self.rows = P.load_content()
        except Exception as e:
            messagebox.showerror('Lỗi đọc dữ liệu', str(e)); return
        files = sorted({rel for rel, _ in self.rows.values()})
        self.file_box['values'] = files
        if self.file_var.get() not in files and files: self.file_var.set(files[0])
        self.build_groups(); self.refresh_menu(); self.preview()
        for e in self.cfg.errors: self.say('LỖI: ' + e)
        self.say(f'Đã tải {len(self.cfg.index)} preset, {len(self.rows)} dòng, {len(files)} file ngữ cảnh.')

    def current(self):
        out = {}
        for g, (lb, names) in self.lists.items():
            s = lb.curselection()
            if s: out[g] = names[s[0]]
        return out

    def refresh_menu(self):
        self.tree.delete(*self.tree.get_children())
        for i, m in enumerate(self.menu):
            nm = f" (tên: {m['ten_nguoi_choi']})" if m.get('ten_nguoi_choi') else ''
            self.tree.insert('', 'end', iid=str(i), values=(m['slot'], m['ten'], ' + '.join(m['chon'].values()) + nm))

    def save(self):
        P.save_menu(self.menu); self.refresh_menu()

    # ---------------- menu ----------------
    def add_combo(self):
        combo = self.current()
        if len(combo) != len(self.cfg.groups): return messagebox.showwarning('Thiếu', 'Chọn đủ 1 preset cho mỗi nhóm.')
        if any({norm(v) for v in m['chon'].values()} == {norm(v) for v in combo.values()} for m in self.menu):
            return messagebox.showinfo('Đã có', 'Tổ hợp này đã có trong menu.')
        used = {m['slot'] for m in self.menu}
        free = [s for s in DEFAULT_SLOTS if s not in used]
        if not free: return messagebox.showwarning('Hết chỗ', 'Đã dùng hết 8 slot an toàn. Xoá bớt hoặc đổi slot sang tr/en.')
        short = ' / '.join(self.cfg.index[norm(v)]['ten_ngan'] for v in combo.values())
        item = {'slot': free[0], 'ten': 'Tiếng Việt · ' + short, 'chon': combo}
        if self.needs_name(combo): item['ten_nguoi_choi'] = self.name_var.get().strip() or 'Mây'
        self.menu.append(item); self.save()

    def needs_name(self, combo):
        return any('{{ten}}' in v.replace(' ', '') for v in P.Ctx(self.cfg, combo).vars.values())

    def set_player_name(self):
        i = self.selected_item()
        if i is None: return messagebox.showinfo('Chọn mục', 'Chọn một mục trong menu trước.')
        self.menu[i]['ten_nguoi_choi'] = self.name_var.get().strip(); self.save()

    def selected_item(self):
        s = self.tree.selection()
        return int(s[0]) if s else None

    def on_menu_select(self, e):
        i = self.selected_item()
        if i is None: return
        self.slot_var.set(self.menu[i]['slot'])
        if self.menu[i].get('ten_nguoi_choi'): self.name_var.set(self.menu[i]['ten_nguoi_choi'])
        for g, name in self.menu[i]['chon'].items():           # chọn lại preset tương ứng để xem trước
            if g in self.lists:
                lb, names = self.lists[g]
                if name in names:
                    lb.selection_clear(0, 'end'); lb.selection_set(names.index(name)); lb.event_generate('<<ListboxSelect>>')

    def rename(self):
        i = self.selected_item()
        if i is None: return
        t = simpledialog.askstring('Đổi tên', 'Tên hiện trong menu Ngôn ngữ của game:', initialvalue=self.menu[i]['ten'], parent=self)
        if t: self.menu[i]['ten'] = t.strip(); self.save()

    def change_slot(self, e):
        i = self.selected_item(); s = self.slot_var.get()
        if i is None: return
        if any(m['slot'] == s for j, m in enumerate(self.menu) if j != i):
            return messagebox.showwarning('Trùng slot', f'Slot {s} đã được dùng.')
        if s in ('tr', 'en') and not messagebox.askyesno('Chắc chưa?', 'tr: tiếng Thổ viết hoa i thành İ, có thể lỗi chữ.\nen: sẽ mất tiếng Anh gốc.\nVẫn dùng?'):
            return
        self.menu[i]['slot'] = s; self.save()

    def remove(self):
        i = self.selected_item()
        if i is not None: del self.menu[i]; self.save()

    # ---------------- xem trước ----------------
    def preview(self):
        if not hasattr(self, 'rows'): return
        combo = self.current(); rel = self.file_var.get()
        self.prev.delete('1.0', 'end')
        if len(combo) != len(self.cfg.groups): return
        ctx = P.Ctx(self.cfg, combo, self.name_var.get().strip() or None)
        def show(v):
            try: return ctx.expand(v)
            except KeyError: return v
        self.combo_lbl.config(text='Biến của tổ hợp này: ' + ', '.join(
            f'{{{{{k}}}}} = {show(v)}' for k, v in sorted(ctx.vars.items())))
        for key, (r, row) in self.rows.items():
            if r != rel: continue
            rules = [k for k in row if k not in P.FIELDS and isinstance(row[k], str)]
            if self.only_rule.get() and not rules: continue
            self.prev.insert('end', key + '\n', 'key')
            self.prev.insert('end', row.get('en', '') + '\n', 'en')
            try:
                t = ctx.resolve(row)
                _, used = ctx.pick(row)
                if t is None: self.prev.insert('end', '(chưa dịch → hiện tiếng Anh)\n', 'miss')
                else:
                    self.prev.insert('end', t + '\n', 'vi')
                    if used: self.prev.insert('end', f'↑ theo quy tắc [{used}]\n', 'rule')
            except KeyError as k:
                self.prev.insert('end', f'LỖI: biến {k} không có trong preset đang chọn\n', 'miss')
            self.prev.insert('end', '\n')

    # ---------------- build ----------------
    def say(self, s):
        self.log.insert('end', s + '\n'); self.log.see('end')

    def pump(self):
        while not self.q.empty(): self.say(self.q.get())
        self.after(100, self.pump)

    def check(self):
        self.reload()
        errs, warns, done = P.validate(self.rows, self.cfg, self.menu)
        for w in warns[:40]: self.say('Cảnh báo: ' + w)
        for e in errs[:80]: self.say('LỖI: ' + e)
        self.say(f'Kiểm tra xong: {len(errs)} lỗi, {len(warns)} cảnh báo, đã dịch {done}/{len(self.rows)} dòng.')

    def job(self, install):
        self.reload()
        def work():
            try:
                B.run(self.q.put)
                if install: B.install(self.q.put); self.q.put('Mở game → Cài đặt → Ngôn ngữ để chọn bản Việt hoá.')
            except Exception as e:
                self.q.put('THẤT BẠI: ' + str(e))
                if not isinstance(e, RuntimeError): self.q.put(traceback.format_exc())
        threading.Thread(target=work, daemon=True).start()

    def uninstall(self):
        try: B.uninstall(self.say)
        except Exception as e: self.say('THẤT BẠI: ' + str(e))


if __name__ == '__main__':
    App().mainloop()
