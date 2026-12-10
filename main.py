import json
import os
import sys
import hashlib
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from urllib.request import urlretrieve
from pathlib import Path

APP_NAME = "MustiLauncher"
DATA_DIR = Path(os.getenv("APPDATA", Path.home())) / APP_NAME
DATA_DIR.mkdir(parents=True, exist_ok=True)
CATALOG_FILE = DATA_DIR / "catalog.json"
ADMIN_FILE = DATA_DIR / "admin.sha256"
DOWNLOAD_DIR = Path.home() / "Downloads" / "MustiLauncher"

BG = "#101014"
PANEL = "#1b1b22"
PANEL2 = "#25252e"
RED = "#e53945"
WHITE = "#f4f4f6"
MUTED = "#a7a7b2"

def load_catalog():
    if not CATALOG_FILE.exists():
        return []
    try:
        data = json.loads(CATALOG_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except Exception:
        return []

def save_catalog(items):
    CATALOG_FILE.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

class MustiLauncher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("MustiLauncher 1.0")
        self.geometry("1050x680")
        self.minsize(850, 560)
        self.configure(bg=BG)
        self.catalog = load_catalog()
        self.is_admin = False
        self.selected_game = None
        self._style()
        self._build()
        self.refresh_games()

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, foreground=WHITE,
                        fieldbackground=PANEL, rowheight=30, borderwidth=0)
        style.configure("Treeview.Heading", background=PANEL2, foreground=WHITE,
                        font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", RED)])

    def _button(self, parent, text, command, primary=False):
        return tk.Button(parent, text=text, command=command,
                         bg=RED if primary else PANEL2, fg=WHITE,
                         activebackground="#b92732", activeforeground=WHITE,
                         relief="flat", bd=0, padx=16, pady=9,
                         font=("Segoe UI", 10, "bold"), cursor="hand2")

    def _build(self):
        header = tk.Frame(self, bg=BG, padx=24, pady=18)
        header.pack(fill="x")
        tk.Label(header, text="MUSTI", fg=WHITE, bg=BG,
                 font=("Segoe UI", 24, "bold")).pack(side="left")
        tk.Label(header, text="LAUNCHER", fg=RED, bg=BG,
                 font=("Segoe UI", 24, "bold")).pack(side="left", padx=(7, 0))
        self.admin_status = tk.Label(header, text="MAĞAZA", fg=MUTED, bg=BG,
                                     font=("Segoe UI", 9, "bold"))
        self.admin_status.pack(side="right", padx=12)
        self._button(header, "Yönetici Girişi", self.admin_login).pack(side="right")

        hero = tk.Frame(self, bg=PANEL, padx=24, pady=20)
        hero.pack(fill="x", padx=24)
        tk.Label(hero, text="Oyun dünyana hoş geldin.", fg=WHITE, bg=PANEL,
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(hero, text="Musti Gaming oyunlarını keşfet, indir ve başlat.",
                 fg=MUTED, bg=PANEL, font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 0))

        body = tk.Frame(self, bg=BG, padx=24, pady=20)
        body.pack(fill="both", expand=True)
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", pady=(0, 10))
        tk.Label(top, text="MAĞAZA", fg=WHITE, bg=BG,
                 font=("Segoe UI", 14, "bold")).pack(side="left")
        self.count_label = tk.Label(top, text="0 oyun", fg=MUTED, bg=BG)
        self.count_label.pack(side="right")

        columns = ("title", "version", "description")
        self.tree = ttk.Treeview(body, columns=columns, show="headings")
        self.tree.heading("title", text="Oyun")
        self.tree.heading("version", text="Sürüm")
        self.tree.heading("description", text="Açıklama")
        self.tree.column("title", width=220)
        self.tree.column("version", width=100, anchor="center")
        self.tree.column("description", width=560)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        actions = tk.Frame(body, bg=BG, pady=12)
        actions.pack(fill="x")
        self._button(actions, "İndir", self.download_selected, True).pack(side="left")
        self._button(actions, "Oyna", self.play_selected).pack(side="left", padx=8)
        self._button(actions, "Yenile", self.refresh_games).pack(side="left")
        self.admin_actions = tk.Frame(actions, bg=BG)
        self.admin_actions.pack(side="right")
        self._button(self.admin_actions, "Oyun Ekle", self.add_game, True).pack(side="left")
        self._button(self.admin_actions, "Oyunu Kaldır", self.remove_game).pack(side="left", padx=8)
        self.admin_actions.pack_forget()

        footer = tk.Label(self, text="Musti Gaming  •  MustiLauncher 1.0  •  Windows 10 / 11",
                          fg="#777782", bg=BG, font=("Segoe UI", 8))
        footer.pack(pady=(0, 12))

    def refresh_games(self):
        self.catalog = load_catalog()
        for row in self.tree.get_children():
            self.tree.delete(row)
        for i, game in enumerate(self.catalog):
            self.tree.insert("", "end", iid=str(i), values=(
                game.get("title", "İsimsiz"),
                game.get("version", "-"),
                game.get("description", "")
            ))
        self.count_label.config(text=f"{len(self.catalog)} oyun")
        self.selected_game = None

    def on_select(self, _event=None):
        selected = self.tree.selection()
        self.selected_game = int(selected[0]) if selected else None

    def admin_login(self):
        if not ADMIN_FILE.exists():
            self.setup_admin()
            return
        win = tk.Toplevel(self)
        win.title("Yönetici Girişi")
        win.configure(bg=PANEL)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="Yönetici şifresi", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 12, "bold")).pack(padx=24, pady=(22, 8))
        entry = tk.Entry(win, show="*", width=30, bg=PANEL2, fg=WHITE,
                         insertbackground=WHITE, relief="flat")
        entry.pack(padx=24, pady=8, ipady=7)
        entry.focus_set()
        def check():
            saved = ADMIN_FILE.read_text(encoding="utf-8").strip()
            if hash_password(entry.get()) == saved:
                self.is_admin = True
                self.admin_status.config(text="YÖNETİCİ MODU", fg=RED)
                self.admin_actions.pack(side="right")
                win.destroy()
            else:
                messagebox.showerror("Hatalı şifre", "Şifre doğru değil.", parent=win)
        self._button(win, "Giriş Yap", check, True).pack(pady=(8, 22))
        entry.bind("<Return>", lambda _e: check())

    def setup_admin(self):
        win = tk.Toplevel(self)
        win.title("Yönetici Hesabı Oluştur")
        win.configure(bg=PANEL)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="İlk yönetici şifreni belirle", bg=PANEL, fg=WHITE,
                 font=("Segoe UI", 12, "bold")).pack(padx=24, pady=(22, 8))
        tk.Label(win, text="Bu prototipte şifre yalnızca bu Windows hesabında saklanır.",
                 bg=PANEL, fg=MUTED, wraplength=310).pack(padx=20)
        entry = tk.Entry(win, show="*", width=30, bg=PANEL2, fg=WHITE,
                         insertbackground=WHITE, relief="flat")
        entry.pack(padx=24, pady=12, ipady=7)
        def create():
            password = entry.get()
            if len(password) < 8:
                messagebox.showwarning("Şifre kısa", "En az 8 karakter kullan.", parent=win)
                return
            ADMIN_FILE.write_text(hash_password(password), encoding="utf-8")
            self.is_admin = True
            self.admin_status.config(text="YÖNETİCİ MODU", fg=RED)
            self.admin_actions.pack(side="right")
            win.destroy()
            messagebox.showinfo("Hazır", "Yönetici hesabı oluşturuldu.")
        self._button(win, "Hesap Oluştur", create, True).pack(pady=(0, 22))
        entry.bind("<Return>", lambda _e: create())

    def add_game(self):
        if not self.is_admin:
            return
        win = tk.Toplevel(self)
        win.title("Yeni Oyun Ekle")
        win.configure(bg=PANEL)
        win.geometry("500x470")
        win.transient(self)
        win.grab_set()
        fields = {}
        labels = [
            ("Oyun adı", "title"),
            ("Sürüm", "version"),
            ("Açıklama", "description"),
            ("İndirme bağlantısı (HTTPS)", "url"),
            ("Kapak görseli bağlantısı (isteğe bağlı)", "cover"),
            ("Çalıştırılabilir dosya yolu (isteğe bağlı)", "executable"),
        ]
        form = tk.Frame(win, bg=PANEL, padx=22, pady=18)
        form.pack(fill="both", expand=True)
        for label, key in labels:
            tk.Label(form, text=label, fg=WHITE, bg=PANEL,
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(7, 3))
            entry = tk.Entry(form, bg=PANEL2, fg=WHITE, insertbackground=WHITE,
                             relief="flat")
            entry.pack(fill="x", ipady=6)
            fields[key] = entry
        def save():
            game = {key: entry.get().strip() for key, entry in fields.items()}
            if not game["title"] or not game["url"].startswith("https://"):
                messagebox.showwarning("Eksik bilgi", "Oyun adı ve HTTPS indirme bağlantısı gerekli.", parent=win)
                return
            self.catalog.append(game)
            save_catalog(self.catalog)
            self.refresh_games()
            win.destroy()
        self._button(form, "Mağazada Yayınla", save, True).pack(anchor="e", pady=18)

    def remove_game(self):
        if not self.is_admin or self.selected_game is None:
            messagebox.showinfo("Oyun seç", "Önce kaldırmak istediğin oyunu seç.")
            return
        game = self.catalog[self.selected_game]
        if messagebox.askyesno("Oyunu kaldır", f"{game.get('title')} mağazadan kaldırılsın mı?"):
            self.catalog.pop(self.selected_game)
            save_catalog(self.catalog)
            self.refresh_games()

    def download_selected(self):
        if self.selected_game is None:
            messagebox.showinfo("Oyun seç", "Önce bir oyun seç.")
            return
        game = self.catalog[self.selected_game]
        url = game.get("url", "")
        if not url.startswith("https://"):
            messagebox.showerror("Bağlantı hatası", "Güvenli HTTPS bağlantısı bulunamadı.")
            return
        DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)
        filename = url.split("/")[-1].split("?")[0] or "game-download.zip"
        if "." not in filename:
            filename += ".zip"
        destination = filedialog.asksaveasfilename(
            initialdir=str(DOWNLOAD_DIR), initialfile=filename,
            title="İndirme konumunu seç")
        if not destination:
            return
        try:
            self.config(cursor="watch")
            self.update_idletasks()
            urlretrieve(url, destination)
            self.config(cursor="")
            messagebox.showinfo("İndirme tamamlandı", f"Dosya kaydedildi:\n{destination}")
        except Exception as exc:
            self.config(cursor="")
            messagebox.showerror("İndirme başarısız", str(exc))

    def play_selected(self):
        if self.selected_game is None:
            messagebox.showinfo("Oyun seç", "Önce bir oyun seç.")
            return
        game = self.catalog[self.selected_game]
        executable = game.get("executable", "").strip()
        if not executable:
            messagebox.showinfo("Oyun yolu gerekli",
                "Bu oyun için çalıştırılabilir dosya yolu henüz eklenmemiş.\n"
                "Yönetici panelinden oyunu düzenleme özelliği sonraki sürümde eklenecek.")
            return
        if not Path(executable).is_file():
            messagebox.showerror("Dosya bulunamadı", "Belirtilen oyun dosyası bulunamadı.")
            return
        try:
            os.startfile(executable)
        except Exception as exc:
            messagebox.showerror("Başlatılamadı", str(exc))

if __name__ == "__main__":
    app = MustiLauncher()
    app.mainloop()
