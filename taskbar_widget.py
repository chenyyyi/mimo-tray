# -*- coding: utf-8 -*-
"""
MiMo 用量监控 - 任务栏悬浮窗口
全透明背景，左键拖动，右键菜单，Ctrl+滚轮缩放
"""
import tkinter as tk
import threading
from datetime import datetime


# 透明色（Windows 会把这个颜色变透明）
TRANSPARENT = "#010101"

COLORS = {
    "text": "#ffffff",
    "text_dim": "#aaaaaa",
    "accent": "#60cdff",
    "green": "#4ade80",
    "yellow": "#fbbf24",
    "red": "#f87171",
    "sep": "#666666",
}

FONTS = {
    "primary": ("Segoe UI", 11, "bold"),
    "secondary": ("Segoe UI", 10),
    "small": ("Segoe UI", 9),
}

DEFAULT_SCALE = 1.0
MIN_SCALE = 0.6
MAX_SCALE = 2.0


class TaskbarWidget:
    def __init__(self, on_click=None, on_refresh=None):
        self.on_click = on_click
        self.on_refresh = on_refresh
        self.root = None
        self.is_visible = False
        self.scale = DEFAULT_SCALE
        self._drag = {"x": 0, "y": 0, "moved": False}
        self.display_data = {}
        self._create_window()
    
    def _s(self, v):
        return int(v * self.scale)
    
    def _create_window(self):
        self.root = tk.Tk()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", TRANSPARENT)
        self.root.configure(bg=TRANSPARENT)
        
        self.base_width = 420
        self.base_height = 30
        self._update_geometry()
        
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+10+{sh - 75}")
        
        self._build_ui()
        
        # 事件绑定到 root
        self.root.bind("<Button-1>", self._press)
        self.root.bind("<B1-Motion>", self._motion)
        self.root.bind("<ButtonRelease-1>", self._release)
        self.root.bind("<Button-3>", self._menu)
        self.root.bind("<Control-MouseWheel>", self._scroll)
        
        self.is_visible = True
    
    def _update_geometry(self):
        self.root.geometry(f"{self._s(self.base_width)}x{self._s(self.base_height)}")
    
    def _build_ui(self):
        # 内容容器 - 背景也是透明色
        self.content = tk.Frame(self.root, bg=TRANSPARENT)
        self.content.pack(fill=tk.BOTH, expand=True, padx=self._s(10), pady=self._s(4))
        
        # 状态点
        ds = self._s(7)
        self.dot = tk.Canvas(self.content, width=ds, height=ds,
                             bg=TRANSPARENT, highlightthickness=0)
        self.dot.pack(side=tk.LEFT, padx=(0, self._s(5)))
        self.dot_id = self.dot.create_oval(1, 1, ds-1, ds-1, fill=COLORS["green"])
        
        # MiMo
        self.lbl_mimo = tk.Label(self.content, text="MiMo",
                                 font=self._font("primary"),
                                 fg=COLORS["accent"], bg=TRANSPARENT)
        self.lbl_mimo.pack(side=tk.LEFT)
        
        self._sep()
        
        self.lbl_total = tk.Label(self.content, text="¥--",
                                  font=self._font("primary"),
                                  fg=COLORS["text"], bg=TRANSPARENT)
        self.lbl_total.pack(side=tk.LEFT)
        
        self._sep()
        
        self.lbl_month = tk.Label(self.content, text="本月 --",
                                  font=self._font("secondary"),
                                  fg=COLORS["text_dim"], bg=TRANSPARENT)
        self.lbl_month.pack(side=tk.LEFT)
        
        self._sep()
        
        self.lbl_tokens = tk.Label(self.content, text="--",
                                   font=self._font("secondary"),
                                   fg=COLORS["text_dim"], bg=TRANSPARENT)
        self.lbl_tokens.pack(side=tk.LEFT)
        
        self._sep()
        
        self.lbl_cache = tk.Label(self.content, text="缓存 --",
                                  font=self._font("secondary"),
                                  fg=COLORS["text_dim"], bg=TRANSPARENT)
        self.lbl_cache.pack(side=tk.LEFT)
    
    def _sep(self):
        tk.Label(self.content, text="│", font=self._font("small"),
                 fg=COLORS["sep"], bg=TRANSPARENT).pack(side=tk.LEFT, padx=self._s(6))
    
    def _font(self, name):
        b = FONTS[name]
        sz = self._s(b[1])
        return (b[0], sz, b[2]) if len(b) > 2 else (b[0], sz)
    
    def _press(self, e):
        self._drag = {"x": e.x_root, "y": e.y_root, "moved": False}
    
    def _motion(self, e):
        dx = e.x_root - self._drag["x"]
        dy = e.y_root - self._drag["y"]
        if abs(dx) > 2 or abs(dy) > 2:
            self._drag["moved"] = True
        if self._drag["moved"]:
            self.root.geometry(f"+{self.root.winfo_x()+dx}+{self.root.winfo_y()+dy}")
            self._drag["x"] = e.x_root
            self._drag["y"] = e.y_root
    
    def _release(self, e):
        if not self._drag["moved"] and self.on_click:
            self.on_click()
    
    def _menu(self, e):
        m = tk.Menu(self.root, tearoff=0)
        m.add_command(label=f"缩放 {int(self.scale*100)}%", state="disabled")
        m.add_separator()
        m.add_command(label="刷新", command=self._do_refresh)
        m.add_command(label="重置缩放", command=self._do_reset)
        m.add_command(label="重新定位", command=self._do_repos)
        m.add_separator()
        m.add_command(label="退出", command=self._do_quit)
        m.post(e.x_root, e.y_root)
    
    def _scroll(self, e):
        self.scale = min(MAX_SCALE, max(MIN_SCALE,
                        self.scale + (0.1 if e.delta > 0 else -0.1)))
        self._rebuild()
    
    def _rebuild(self):
        for w in self.root.winfo_children():
            w.destroy()
        self._update_geometry()
        self._build_ui()
        self._apply_data()
    
    def _do_refresh(self):
        if self.on_refresh:
            threading.Thread(target=self.on_refresh, daemon=True).start()
    
    def _do_reset(self):
        self.scale = DEFAULT_SCALE
        self._rebuild()
    
    def _do_repos(self):
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"+10+{sh-75}")
    
    def _do_quit(self):
        self.is_visible = False
        self.root.quit()
        self.root.destroy()
    
    def update_display(self, data):
        self.display_data.update(data)
        self.root.after(0, self._apply_data)
    
    def _apply_data(self):
        d = self.display_data
        self.lbl_total.configure(text=d.get("total_consumed", "¥--"))
        
        m = d.get("consumed_today", "--")
        if m and m != "N/A":
            self.lbl_month.configure(text=f"本月 {m.replace('/月','')}")
        
        t = d.get("total_tokens", "--")
        if t and t != "N/A":
            self.lbl_tokens.configure(text=t)
        
        c = d.get("cache_rate", "--")
        if c and c != "N/A":
            self.lbl_cache.configure(text=f"缓存 {c}")
        
        self.dot.itemconfig(self.dot_id, fill=d.get("status_color", COLORS["green"]))
    
    def show(self):
        self.root.deiconify()
        self.is_visible = True
    
    def hide(self):
        self.root.withdraw()
        self.is_visible = False
    
    def run(self):
        self.root.mainloop()


class DetailPopup:
    def __init__(self, parent):
        self.parent = parent
        self.popup = None
    
    def show(self, data, x=None, y=None):
        if self.popup:
            self.popup.destroy()
        
        self.popup = tk.Toplevel(self.parent)
        self.popup.overrideredirect(True)
        self.popup.attributes("-topmost", True)
        self.popup.attributes("-transparentcolor", TRANSPARENT)
        self.popup.configure(bg=TRANSPARENT)
        
        w, h = 280, 240
        if x is None:
            x = self.parent.winfo_x()
        if y is None:
            y = self.parent.winfo_y() - h - 10
        self.popup.geometry(f"{w}x{h}+{x}+{y}")
        
        # 弹窗背景用深色
        BG = "#1e1e1e"
        frame = tk.Frame(self.popup, bg=BG)
        frame.pack(fill=tk.BOTH, expand=True)
        
        bar = tk.Frame(frame, bg=BG)
        bar.pack(fill=tk.X, padx=12, pady=(10, 5))
        tk.Label(bar, text="MiMo 用量详情", font=("Segoe UI", 11, "bold"),
                 fg=COLORS["accent"], bg=BG).pack(side=tk.LEFT)
        tk.Button(bar, text="✕", font=("Segoe UI", 9),
                  fg="#888", bg=BG, bd=0, activebackground=BG,
                  command=self.hide, cursor="hand2").pack(side=tk.RIGHT)
        
        content = tk.Frame(frame, bg=BG)
        content.pack(fill=tk.BOTH, expand=True, padx=12, pady=5)
        
        for label, value in [
            ("套餐类型", data.get("plan_type", "按量计费")),
            ("累计消费", data.get("total_consumed", "N/A")),
            ("本月消费", data.get("consumed_today", "N/A")),
            ("总 Token", data.get("total_tokens", "N/A")),
            ("输入 Token", data.get("input_tokens", "N/A")),
            ("输出 Token", data.get("output_tokens", "N/A")),
            ("缓存 Token", data.get("cache_tokens", "N/A")),
            ("缓存命中率", data.get("cache_hit_rate", "N/A")),
        ]:
            row = tk.Frame(content, bg=BG)
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=label, font=("Segoe UI", 10),
                     fg="#999", bg=BG).pack(side=tk.LEFT)
            tk.Label(row, text=str(value), font=("Consolas", 10),
                     fg="#fff", bg=BG).pack(side=tk.RIGHT)
        
        self.popup.bind("<FocusOut>", lambda e: self.hide())
        self.popup.focus_set()
    
    def hide(self):
        if self.popup:
            self.popup.destroy()
            self.popup = None
