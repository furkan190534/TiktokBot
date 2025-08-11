import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import asyncio
import aiohttp
import random
import threading
import json
import os
import sys
from datetime import datetime
from collections import deque

try:
    from win10toast import ToastNotifier
    notifier = ToastNotifier()
except ImportError:
    notifier = None

# Sabitler ve Ayarlar
CONFIG_FILE = "config.json"
LOG_FILE = "bot.log"
ERROR_LOG_FILE = "error.log"
MAX_CONCURRENT_REQUESTS = 10
PROXY_VERIFY_TIMEOUT = 5
RETRY_COUNT = 3
REQUEST_TIMEOUT = 10
MAX_HISTORY = 100

# Tema renk paletleri
THEMES = {
    "dark": {
        "bg": "#121212",
        "fg": "#e0e0e0",
        "accent": "#00ff88",
        "error": "#ff5555",
        "button_bg": "#1e1e1e",
        "button_active_bg": "#00cc6a",
        "entry_bg": "#1e1e1e",
        "entry_fg": "#e0e0e0",
        "log_bg": "#1e1e1e",
        "log_fg": "#e0e0e0",
    },
    "light": {
        "bg": "#f0f0f0",
        "fg": "#202020",
        "accent": "#006633",
        "error": "#cc3300",
        "button_bg": "#d0d0d0",
        "button_active_bg": "#009933",
        "entry_bg": "#ffffff",
        "entry_fg": "#202020",
        "log_bg": "#ffffff",
        "log_fg": "#202020",
    }
}

# Metinler
TEXTS = {
    "tr": {
        "title": "TikTok Görüntülenme Botu - Made by Luke",
        "url_label": "TikTok Video URL'si:",
        "views_label": "Görüntülenme Sayısı:",
        "proxy_label": "Proxy Listesi (host:port, her satıra bir tane):",
        "load_proxy_btn": "Proxy Dosyası Yükle",
        "verify_proxy_btn": "Proxy Doğrula",
        "start_btn": "Botu Başlat",
        "stop_btn": "Botu Durdur",
        "status_idle": "Durum: Boşta",
        "status_running": "Durum: Çalışıyor",
        "status_stopped": "Durum: Durduruldu",
        "log_title": "Log Çıktısı:",
        "msg_bot_starting": "Bot başlatılıyor...",
        "msg_bot_stopped": "Bot durduruldu.",
        "msg_proxy_verifying": "Proxy doğrulaması başlatıldı...",
        "msg_proxy_verified": "Proxy doğrulama tamamlandı. {}/{} geçerli proxy bulundu.",
        "msg_proxy_empty": "Proxy listesi boş. Doğrulama iptal edildi.",
        "msg_invalid_url": "Lütfen geçerli bir TikTok video URL'si girin!",
        "msg_invalid_views": "Lütfen geçerli bir görüntülenme sayısı girin!",
        "msg_bot_running": "Bot zaten çalışıyor!",
        "msg_bot_not_running": "Bot çalışmıyor!",
        "msg_exit_confirm": "Bot çalışıyor. Çıkmak istediğinize emin misiniz?",
        "success_view_sent": "Görüntülenme gönderildi: {} (Proxy: {})",
        "error_request": "İstek hatası: {} (Proxy: {})",
        "error_status_code": "Görüntülenme gönderilemedi. Durum kodu: {} (Proxy: {})",
        "info_retrying": "İstek başarısız, tekrar deneniyor ({}/{})",
        "proxy_status_ok": "Proxy OK: {}",
        "proxy_status_fail": "Proxy FAIL: {}",
        "tooltip_url": "TikTok videosunun tam URL'sini girin.",
        "tooltip_views": "Göndermek istediğiniz toplam görüntülenme sayısı.",
        "tooltip_proxy": "Proxyleri her satıra host:port formatında girin.",
        "tooltip_load_proxy": "Bir proxy dosyası seçip yükleyin.",
        "tooltip_verify_proxy": "Proxylerin çalışıp çalışmadığını test edin.",
        "tooltip_start": "Botu başlatır.",
        "tooltip_stop": "Botu durdurur.",
        "tooltip_lang": "Dil seçimi.",
        "tooltip_theme": "Tema seçimi (Açık/Koyu).",
        "label_lang": "Dil:",
        "label_theme": "Tema:",
        "info_stats": "İstekler: Toplam {total}, Başarılı {success}, Hata {fail}",
        "notify_done": "Bot işlemi tamamlandı.",
    },
    "en": {
        "title": "TikTok View Bot - Made by Luke",
        "url_label": "TikTok Video URL:",
        "views_label": "Number of Views:",
        "proxy_label": "Proxy List (host:port, one per line):",
        "load_proxy_btn": "Load Proxy File",
        "verify_proxy_btn": "Verify Proxies",
        "start_btn": "Start Bot",
        "stop_btn": "Stop Bot",
        "status_idle": "Status: Idle",
        "status_running": "Status: Running",
        "status_stopped": "Status: Stopped",
        "log_title": "Log Output:",
        "msg_bot_starting": "Bot is starting...",
        "msg_bot_stopped": "Bot stopped.",
        "msg_proxy_verifying": "Proxy verification started...",
        "msg_proxy_verified": "Proxy verification completed. {}/{} valid proxies found.",
        "msg_proxy_empty": "Proxy list is empty. Verification cancelled.",
        "msg_invalid_url": "Please enter a valid TikTok video URL!",
        "msg_invalid_views": "Please enter a valid number of views!",
        "msg_bot_running": "Bot is already running!",
        "msg_bot_not_running": "Bot is not running!",
        "msg_exit_confirm": "Bot is running. Are you sure you want to exit?",
        "success_view_sent": "View sent: {} (Proxy: {})",
        "error_request": "Request error: {} (Proxy: {})",
        "error_status_code": "View not sent. Status code: {} (Proxy: {})",
        "info_retrying": "Request failed, retrying ({}/{})",
        "proxy_status_ok": "Proxy OK: {}",
        "proxy_status_fail": "Proxy FAIL: {}",
        "tooltip_url": "Enter the full TikTok video URL.",
        "tooltip_views": "Total number of views to send.",
        "tooltip_proxy": "Enter proxies in host:port format, one per line.",
        "tooltip_load_proxy": "Select and load a proxy file.",
        "tooltip_verify_proxy": "Test if proxies are working.",
        "tooltip_start": "Start the bot.",
        "tooltip_stop": "Stop the bot.",
        "tooltip_lang": "Select language.",
        "tooltip_theme": "Select theme (Light/Dark).",
        "label_lang": "Language:",
        "label_theme": "Theme:",
        "info_stats": "Requests: Total {total}, Success {success}, Fail {fail}",
        "notify_done": "Bot operation completed.",
    }
}

# Yardımcı Fonksiyonlar
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

def log_to_file(filename, message):
    try:
        with open(filename, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")
    except Exception as e:
        print(f"Log yazılırken hata: {e}")

def notify(title, message):
    if notifier:
        try:
            notifier.show_toast(title, message, threaded=True, duration=5)
        except Exception:
            pass

# Ana Uygulama Sınıfı
class TikTokViewBotApp:
    def __init__(self, root):
        self.root = root
        self.root.title("TikTok View Bot")
        self.root.geometry("800x600")
        self.root.minsize(700, 500)

        self.config = self.load_config()
        self.lang = self.config.get("language", "tr")
        self.theme_name = self.config.get("theme", "dark")
        self.theme = THEMES[self.theme_name]

        self.is_running = False
        self.user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 12_4) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/15.1 Safari/605.1.15",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_4 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.0 Mobile/15E148 Safari/604.1",
        ]

        self.valid_proxies = []
        self.proxy_statuses = {}
        self.request_stats = {"total":0, "success":0, "fail":0}
        self.request_history = deque(maxlen=MAX_HISTORY)

        # Async loop
        self.loop = asyncio.new_event_loop()
        threading.Thread(target=self.loop.run_forever, daemon=True).start()

        self.create_widgets()
        self.apply_theme()
        self.update_texts()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    # Config
    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                pass
        return {}

    def save_config(self):
        try:
            self.config["language"] = self.lang
            self.config["theme"] = self.theme_name
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            self.log(f"Config kaydedilirken hata: {e}", error=True)

    # Tema
    def apply_theme(self):
        t = self.theme
        self.root.configure(bg=t["bg"])
        for widget in self.root.winfo_children():
            self._recursive_theme(widget)

    def _recursive_theme(self, widget):
        t = self.theme
        try:
            if isinstance(widget, (tk.Label, ttk.Label)):
                widget.configure(background=t["bg"], foreground=t["fg"])
            elif isinstance(widget, (tk.Button, ttk.Button)):
                widget.configure(background=t["button_bg"], foreground=t["fg"], activebackground=t["button_active_bg"])
            elif isinstance(widget, (tk.Entry, ttk.Entry, tk.Text)):
                widget.configure(background=t["entry_bg"], foreground=t["entry_fg"], insertbackground=t["entry_fg"])
            elif isinstance(widget, tk.Frame):
                widget.configure(background=t["bg"])
        except Exception:
            pass
        for child in widget.winfo_children():
            self._recursive_theme(child)

    # Dil
    def update_texts(self):
        t = TEXTS[self.lang]
        self.root.title(t["title"])
        self.lbl_url.config(text=t["url_label"])
        self.lbl_views.config(text=t["views_label"])
        self.lbl_proxy.config(text=t["proxy_label"])
        self.btn_load_proxy.config(text=t["load_proxy_btn"])
        self.btn_verify_proxy.config(text=t["verify_proxy_btn"])
        self.btn_start.config(text=t["start_btn"])
        self.btn_stop.config(text=t["stop_btn"])
        self.status_label.config(text=t["status_idle"])
        self.lbl_log.config(text=t["log_title"])
        self.lang_label.config(text=t["label_lang"])
        self.theme_label.config(text=t["label_theme"])
        self.tooltip_url.text = t["tooltip_url"]
        self.tooltip_views.text = t["tooltip_views"]
        self.tooltip_proxy.text = t["tooltip_proxy"]
        self.tooltip_load_proxy.text = t["tooltip_load_proxy"]
        self.tooltip_verify_proxy.text = t["tooltip_verify_proxy"]
        self.tooltip_start.text = t["tooltip_start"]
        self.tooltip_stop.text = t["tooltip_stop"]
        self.tooltip_lang.text = t["tooltip_lang"]
        self.tooltip_theme.text = t["tooltip_theme"]

    # Widgetler
    def create_widgets(self):
        t = self.theme
        # URL Frame
        frame_url = tk.Frame(self.root, bg=t["bg"])
        frame_url.pack(padx=15, pady=(15, 5), fill="x")
        self.lbl_url = tk.Label(frame_url, text="", anchor="w", font=("Segoe UI", 12), bg=t["bg"], fg=t["fg"])
        self.lbl_url.pack(side="left")
        self.entry_url = tk.Text(frame_url, height=3, bg=t["entry_bg"], fg=t["entry_fg"], insertbackground=t["entry_fg"], font=("Segoe UI", 11))
        self.entry_url.pack(side="left", fill="x", expand=True, padx=(10,0))

        # Views Frame
        frame_views = tk.Frame(self.root, bg=t["bg"])
        frame_views.pack(padx=15, pady=5, fill="x")
        self.lbl_views = tk.Label(frame_views, text="", anchor="w", font=("Segoe UI", 12), bg=t["bg"], fg=t["fg"])
        self.lbl_views.pack(side="left")
        self.entry_views = tk.Spinbox(frame_views, from_=1, to=1000000, font=("Segoe UI", 11), width=12)
        self.entry_views.pack(side="left", padx=(10,0))

        # Proxy Frame
        frame_proxy = tk.Frame(self.root, bg=t["bg"])
        frame_proxy.pack(padx=15, pady=5, fill="both", expand=True)
        self.lbl_proxy = tk.Label(frame_proxy, text="", anchor="nw", font=("Segoe UI", 12), bg=t["bg"], fg=t["fg"])
        self.lbl_proxy.pack(anchor="nw")
        self.text_proxy = tk.Text(frame_proxy, height=8, bg=t["entry_bg"], fg=t["entry_fg"], insertbackground=t["entry_fg"], font=("Segoe UI", 11))
        self.text_proxy.pack(fill="both", expand=True, pady=(5,0))

        # Proxy Buttons Frame
        proxy_btn_frame = tk.Frame(frame_proxy, bg=t["bg"])
        proxy_btn_frame.pack(fill="x", pady=5)
        self.btn_load_proxy = ttk.Button(proxy_btn_frame, text="", command=self.load_proxy_file)
        self.btn_load_proxy.pack(side="left", padx=(0,10))
        self.btn_verify_proxy = ttk.Button(proxy_btn_frame, text="", command=lambda: threading.Thread(target=self.verify_proxies_async_wrapper, daemon=True).start())
        self.btn_verify_proxy.pack(side="left")

        # Buttons Frame
        btn_frame = tk.Frame(self.root, bg=t["bg"])
        btn_frame.pack(pady=10)
        self.btn_start = ttk.Button(btn_frame, text="", command=self.start_bot)
        self.btn_start.pack(side="left", padx=10)
        self.btn_stop = ttk.Button(btn_frame, text="", command=self.stop_bot, state="disabled")
        self.btn_stop.pack(side="left", padx=10)

        # Status Label
        self.status_label = tk.Label(self.root, text="", font=("Segoe UI", 12), bg=t["bg"], fg=t["accent"])
        self.status_label.pack(pady=(5,0))

        # Log Label and Text
        self.lbl_log = tk.Label(self.root, text="", anchor="w", font=("Segoe UI", 12), bg=t["bg"], fg=t["fg"])
        self.lbl_log.pack(padx=15, pady=(15, 0), fill="x")
        self.text_log = tk.Text(self.root, height=10, bg=t["log_bg"], fg=t["log_fg"], font=("Segoe UI", 10), state="disabled")
        self.text_log.pack(padx=15, pady=5, fill="both", expand=True)

        # Stats Label
        self.stats_label = tk.Label(self.root, text="", font=("Segoe UI", 12), bg=t["bg"], fg=t["accent"])
        self.stats_label.pack(pady=(0,10))

        # Language and Theme Frame
        bottom_frame = tk.Frame(self.root, bg=t["bg"])
        bottom_frame.pack(fill="x", side="bottom", padx=15, pady=10)
        self.lang_label = tk.Label(bottom_frame, text="", bg=t["bg"], fg=t["fg"])
        self.lang_label.pack(side="left")
        self.lang_var = tk.StringVar(value=self.lang)
        self.lang_combo = ttk.Combobox(bottom_frame, values=["tr", "en"], width=6, state="readonly", textvariable=self.lang_var)
        self.lang_combo.pack(side="left", padx=5)
        self.lang_combo.bind("<<ComboboxSelected>>", self.on_lang_change)

        self.theme_label = tk.Label(bottom_frame, text="", bg=t["bg"], fg=t["fg"])
        self.theme_label.pack(side="left", padx=(20, 0))
        self.theme_var = tk.StringVar(value=self.theme_name)
        self.theme_combo = ttk.Combobox(bottom_frame, values=["dark", "light"], width=6, state="readonly", textvariable=self.theme_var)
        self.theme_combo.pack(side="left", padx=5)
        self.theme_combo.bind("<<ComboboxSelected>>", self.on_theme_change)

        # Tooltiplar
        self.tooltip_url = CreateToolTip(self.entry_url, "")
        self.tooltip_views = CreateToolTip(self.entry_views, "")
        self.tooltip_proxy = CreateToolTip(self.text_proxy, "")
        self.tooltip_load_proxy = CreateToolTip(self.btn_load_proxy, "")
        self.tooltip_verify_proxy = CreateToolTip(self.btn_verify_proxy, "")
        self.tooltip_start = CreateToolTip(self.btn_start, "")
        self.tooltip_stop = CreateToolTip(self.btn_stop, "")
        self.tooltip_lang = CreateToolTip(self.lang_combo, "")
        self.tooltip_theme = CreateToolTip(self.theme_combo, "")

    # Proxy Dosyası Yükleme
    def load_proxy_file(self):
        file_path = filedialog.askopenfilename(title="Proxy Dosyası Seç", filetypes=[("Text files", "*.txt"), ("All files", "*.*")])
        if file_path:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    proxies = f.read().strip().splitlines()
                proxies = [p.strip() for p in proxies if p.strip()]
                self.text_proxy.delete("1.0", tk.END)
                self.text_proxy.insert(tk.END, "\n".join(proxies))
                self.log(f"Proxy dosyası yüklendi: {len(proxies)} adet proxy.")
            except Exception as e:
                self.log(f"Proxy dosyası yüklenirken hata: {e}", error=True)

    # Proxy Doğrulama (Async)
    async def verify_proxies(self):
        text = TEXTS[self.lang]
        self.log(text["msg_proxy_verifying"])
        proxies = self.text_proxy.get("1.0", tk.END).strip().splitlines()
        proxies = [p.strip() for p in proxies if p.strip()]
        if not proxies:
            self.log(text["msg_proxy_empty"], error=True)
            return
        self.proxy_statuses.clear()
        self.valid_proxies.clear()

        semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)

        async def check_proxy(proxy):
            async with semaphore:
                try:
                    timeout = aiohttp.ClientTimeout(total=PROXY_VERIFY_TIMEOUT)
                    async with aiohttp.ClientSession(timeout=timeout) as session:
                        test_url = "https://httpbin.org/ip"
                        proxy_url = f"http://{proxy}"
                        async with session.get(test_url, proxy=proxy_url) as resp:
                            if resp.status == 200:
                                self.proxy_statuses[proxy] = True
                                self.valid_proxies.append(proxy)
                                self.log(text["proxy_status_ok"].format(proxy))
                            else:
                                self.proxy_statuses[proxy] = False
                                self.log(text["proxy_status_fail"].format(proxy), error=True)
                except Exception:
                    self.proxy_statuses[proxy] = False
                    self.log(text["proxy_status_fail"].format(proxy), error=True)

        tasks = [check_proxy(proxy) for proxy in proxies]
        await asyncio.gather(*tasks)
        self.log(text["msg_proxy_verified"].format(len(self.valid_proxies), len(proxies)))

    def verify_proxies_async_wrapper(self):
        asyncio.run(self.verify_proxies())

    # Bot Başlatma
    def start_bot(self):
        text = TEXTS[self.lang]
        if self.is_running:
            messagebox.showwarning(text["title"], text["msg_bot_running"])
            return

        url = self.entry_url.get("1.0", tk.END).strip()
        views = self.entry_views.get().strip()

        if not self.validate_url(url):
            messagebox.showerror(text["title"], text["msg_invalid_url"])
            return

        if not views.isdigit() or int(views) < 1:
            messagebox.showerror(text["title"], text["msg_invalid_views"])
            return

        self.target_url = url
        self.total_views = int(views)
        self.sent_views = 0
        self.is_running = True
        self.request_stats = {"total":0, "success":0, "fail":0}
        self.request_history.clear()

        self.btn_start.config(state="disabled")
        self.btn_stop.config(state="normal")
        self.status_label.config(text=text["status_running"])

        # Proxyleri liste olarak al
        proxy_list = self.text_proxy.get("1.0", tk.END).strip().splitlines()
        proxy_list = [p.strip() for p in proxy_list if p.strip()]
        if not proxy_list:
            self.log(text["msg_proxy_empty"], error=True)
            self.is_running = False
            self.btn_start.config(state="normal")
            self.btn_stop.config(state="disabled")
            self.status_label.config(text=text["status_idle"])
            return
        self.proxies = proxy_list

        threading.Thread(target=self.run_bot_thread, daemon=True).start()

    def stop_bot(self):
        text = TEXTS[self.lang]
        if not self.is_running:
            messagebox.showwarning(text["title"], text["msg_bot_not_running"])
            return
        self.is_running = False
        self.status_label.config(text=text["status_stopped"])
        self.btn_start.config(state="normal")
        self.btn_stop.config(state="disabled")
        self.log(text["msg_bot_stopped"])
        notify(text["title"], text["notify_done"])

    def run_bot_thread(self):
        asyncio.run(self.bot_loop())

    async def bot_loop(self):
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
        text = TEXTS[self.lang]

        async def send_view(session, proxy):
            headers = {
                "User-Agent": random.choice(self.user_agents),
                "Accept-Language": "en-US,en;q=0.9",
            }
            for attempt in range(1, RETRY_COUNT + 1):
                if not self.is_running:
                    return
                try:
                    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
                    proxy_url = f"http://{proxy}" if proxy else None
                    async with semaphore:
                        async with session.get(self.target_url, proxy=proxy_url, headers=headers, timeout=timeout) as resp:
                            self.request_stats["total"] += 1
                            if resp.status == 200:
                                self.request_stats["success"] += 1
                                self.sent_views += 1
                                self.log(text["success_view_sent"].format(self.sent_views, proxy))
                                self.update_stats()
                                return
                            else:
                                self.log(text["error_status_code"].format(resp.status, proxy), error=True)
                    # başarısızsa retry
                except Exception as e:
                    self.log(text["error_request"].format(e, proxy), error=True)
                    if attempt < RETRY_COUNT:
                        self.log(text["info_retrying"].format(attempt, RETRY_COUNT))
                    else:
                        self.request_stats["fail"] += 1
                        self.update_stats()
                await asyncio.sleep(1)  # küçük bekleme

        async with aiohttp.ClientSession() as session:
            while self.is_running and self.sent_views < self.total_views:
                proxy = random.choice(self.proxies) if self.proxies else None
                await send_view(session, proxy)
            self.is_running = False
            self.status_label.config(text=text["status_stopped"])
            self.btn_start.config(state="normal")
            self.btn_stop.config(state="disabled")
            notify(text["title"], text["notify_done"])

    # URL Validasyonu
    def validate_url(self, url):
        if url.startswith("http://") or url.startswith("https://"):
            if "tiktok.com" in url:
                return True
        return False

    # Log
    def log(self, message, error=False):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.text_log.config(state="normal")
        self.text_log.insert(tk.END, f"[{timestamp}] {'HATA: ' if error else ''}{message}\n")
        self.text_log.see(tk.END)
        self.text_log.config(state="disabled")
        log_to_file(LOG_FILE, message)
        if error:
            log_to_file(ERROR_LOG_FILE, message)

    # İstatistik Güncelle
    def update_stats(self):
        text = TEXTS[self.lang]
        s = self.request_stats
        self.stats_label.config(text=text["info_stats"].format(total=s["total"], success=s["success"], fail=s["fail"]))

    # Dil değişikliği
    def on_lang_change(self, event):
        self.lang = self.lang_var.get()
        self.config["language"] = self.lang
        self.save_config()
        self.update_texts()

    # Tema değişikliği
    def on_theme_change(self, event):
        self.theme_name = self.theme_var.get()
        self.config["theme"] = self.theme_name
        self.theme = THEMES[self.theme_name]
        self.save_config()
        self.apply_theme()
        self.update_texts()

    # Kapatma işlemi
    def on_close(self):
        text = TEXTS[self.lang]
        if self.is_running:
            if not messagebox.askyesno(text["title"], text["msg_exit_confirm"]):
                return
        self.save_config()
        self.root.destroy()

# Basit Tooltip sınıfı
class CreateToolTip(object):
    def __init__(self, widget, text='widget info'):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.id = None
        self.x = self.y = 0
        widget.bind('<Enter>', self.enter)
        widget.bind('<Leave>', self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(500, self.showtip)

    def unschedule(self):
        id_ = self.id
        self.id = None
        if id_:
            self.widget.after_cancel(id_)

    def showtip(self, event=None):
        if self.tipwindow or not self.text:
            return
        try:
            x, y, cx, cy = self.widget.bbox("insert")
        except Exception:
            x = y = 0
        x = x + self.widget.winfo_rootx() + 25
        y = y + self.widget.winfo_rooty() + 25
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(tw, text=self.text, justify='left',
                         background="#ffffe0", relief='solid', borderwidth=1,
                         font=("Segoe UI", "9", "normal"))
        label.pack(ipadx=1)

    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()

# Ana fonksiyon
def main():
    root = tk.Tk()
    app = TikTokViewBotApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
