# -*- coding: utf-8 -*-
"""
从浏览器读取小米账号 Cookie
支持 GUI 多输入框方式
"""
import json
import os
import sys
import requests
import tkinter as tk
from tkinter import simpledialog, messagebox

API_BASE = "https://platform.xiaomimimo.com/api/v1"

# 需要的 Cookie 列表
REQUIRED_COOKIES = [
    ("userId", "用户ID"),
    ("api-platform_ph", "平台认证 (ph)"),
    ("api-platform_slh", "平台认证 (slh)"),
    ("api-platform_serviceToken", "服务令牌 (serviceToken)"),
]


class CookieInputDialog:
    """Cookie 输入对话框"""
    
    def __init__(self):
        self.result = None
        self.root = tk.Tk()
        self.root.title("MiMo 用量监控 - 输入 Cookie")
        self.root.geometry("500x380")
        self.root.resizable(False, False)
        
        # 居中
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 500) // 2
        y = (self.root.winfo_screenheight() - 380) // 2
        self.root.geometry(f"+{x}+{y}")
        
        self._create_widgets()
    
    def _create_widgets(self):
        tk.Label(self.root, text="请从 DevTools → Application → Cookies 中复制对应值",
                 font=("Segoe UI", 10), fg="#333").pack(pady=(15, 5))
        
        tk.Label(self.root, text="Chrome 按 F12 → Application → Cookies → platform.xiaomimimo.com",
                 font=("Segoe UI", 9), fg="#666").pack(pady=(0, 15))
        
        input_frame = tk.Frame(self.root, padx=20)
        input_frame.pack(fill=tk.X)
        
        self.entries = {}
        
        for name, desc in REQUIRED_COOKIES:
            row = tk.Frame(input_frame)
            row.pack(fill=tk.X, pady=5)
            
            tk.Label(row, text=f"{desc}:", font=("Segoe UI", 9),
                     width=20, anchor="e").pack(side=tk.LEFT, padx=(0, 10))
            
            entry = tk.Entry(row, font=("Consolas", 9), width=45)
            entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
            self.entries[name] = entry
        
        tk.Label(input_frame, text="↑ serviceToken 最重要",
                 font=("Segoe UI", 8), fg="#e74c3c").pack(anchor="e", pady=(0, 5))
        
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=20)
        
        tk.Button(btn_frame, text="确定", font=("Segoe UI", 10),
                  width=10, command=self._on_ok).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="取消", font=("Segoe UI", 10),
                  width=10, command=self._on_cancel).pack(side=tk.LEFT, padx=10)
        
        self.root.bind("<Return>", lambda e: self._on_ok())
        self.entries[REQUIRED_COOKIES[0][0]].focus_set()
    
    def _on_ok(self):
        cookies = {}
        missing = []
        
        for name, desc in REQUIRED_COOKIES:
            value = self.entries[name].get().strip().strip('"').strip("'")
            if value:
                cookies[name] = value
            else:
                missing.append(desc)
        
        if missing:
            messagebox.showwarning("提示", f"以下字段未填写:\n{', '.join(missing)}")
            return
        
        self.result = cookies
        self.root.destroy()
    
    def _on_cancel(self):
        self.root.destroy()
    
    def show(self):
        self.root.mainloop()
        return self.result


def get_cookies_via_gui():
    """通过 GUI 输入 Cookie"""
    dialog = CookieInputDialog()
    return dialog.show()


def get_cookies(browser="chrome", domain="xiaomimimo.com"):
    """获取 Cookie"""
    # 检测是否有控制台
    try:
        has_console = sys.stdin is not None and sys.stdin.isatty()
    except:
        has_console = False
    
    if has_console:
        return get_cookies_via_console()
    else:
        return get_cookies_via_gui()


def get_cookies_via_console():
    """控制台方式获取 Cookie"""
    print("\n请从 DevTools → Application → Cookies 中复制以下值:")
    cookies = {}
    for name, desc in REQUIRED_COOKIES:
        value = input(f"{desc} ({name}): ").strip()
        if value:
            cookies[name] = value
    return cookies if cookies else None


def find_valid_cookies(domain="xiaomimimo.com"):
    """获取并验证 Cookie"""
    cookies = get_cookies(domain=domain)
    
    if not cookies:
        return None, None, None
    
    # 验证
    try:
        resp = requests.get(f"{API_BASE}/usage", cookies=cookies, timeout=10)
        data = resp.json()
        
        if data.get("code") != 401:
            return cookies, "manual", data
        else:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror("MiMo 用量监控",
                                 "Cookie 验证失败（返回 401）\n\n"
                                 "请检查 Cookie 值是否完整。")
            root.destroy()
            return None, None, None
    except Exception as e:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("MiMo 用量监控", f"验证失败: {e}")
        root.destroy()
        return None, None, None


if __name__ == "__main__":
    print("=" * 50)
    print("MiMo Cookie 获取工具")
    print("=" * 50)
    
    cookies, browser, data = find_valid_cookies()
    
    if cookies:
        print(f"\n✅ 成功! Cookie 数量: {len(cookies)}")
    else:
        print("\n❌ 未获取到有效 Cookie")
