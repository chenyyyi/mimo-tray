# -*- coding: utf-8 -*-
"""
MiMo 用量监控 - 任务栏插件
"""
import sys
import os
import json
import threading
import time
import tkinter as tk
from tkinter import messagebox
from datetime import datetime

# 确定基础目录（打包后用 exe 所在目录，开发时用脚本所在目录）
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

from cookie_reader_manual import get_cookies, find_valid_cookies
from mimo_api import MiMoClient, parse_summary
from taskbar_widget import TaskbarWidget, DetailPopup, COLORS

COOKIE_CACHE_FILE = os.path.join(BASE_DIR, ".cookie_cache.json")


def show_error(title, message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showerror(title, message)
    root.destroy()


def show_warning(title, message):
    root = tk.Tk()
    root.withdraw()
    messagebox.showwarning(title, message)
    root.destroy()


class MiMoTrayApp:
    def __init__(self):
        self.client = None
        self.widget = None
        self.detail_popup = None
        self.cookies_dict = None
        self.last_summary = None
        self.running = True
    
    def _load_cached_cookies(self):
        """加载缓存的 Cookie（24小时内有效）"""
        if not os.path.exists(COOKIE_CACHE_FILE):
            return None
        try:
            with open(COOKIE_CACHE_FILE, "r", encoding="utf-8") as f:
                cached = json.load(f)
            cache_time = datetime.fromisoformat(cached.get("timestamp", "2000-01-01"))
            if (datetime.now() - cache_time).total_seconds() < 86400:
                cookies = cached.get("cookies")
                if cookies and len(cookies) >= 3:
                    return cookies
        except:
            pass
        return None
    
    def _save_cookies_cache(self, cookies):
        """保存 Cookie 到缓存"""
        try:
            with open(COOKIE_CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump({"timestamp": datetime.now().isoformat(), "cookies": cookies}, f)
        except:
            pass
    
    def _clear_cache(self):
        """清除缓存"""
        try:
            if os.path.exists(COOKIE_CACHE_FILE):
                os.remove(COOKIE_CACHE_FILE)
        except:
            pass
    
    def _init_cookies(self):
        """初始化 Cookie：先尝试缓存，失败再手动输入"""
        # 1. 尝试从缓存加载
        self.cookies_dict = self._load_cached_cookies()
        if self.cookies_dict:
            return True
        
        # 2. 没有缓存，手动输入
        cookies, browser, data = find_valid_cookies()
        if cookies:
            self.cookies_dict = cookies
            self._save_cookies_cache(cookies)
            return True
        
        return False
    
    def _init_client(self):
        if not self.cookies_dict:
            return False
        self.client = MiMoClient(self.cookies_dict)
        return True
    
    def _fetch_data(self):
        """获取数据，如果 401 则清除缓存"""
        if not self.client:
            return None
        try:
            data = self.client.get_all_info()
            # 检查是否 401
            if data.get("error") and "401" in str(data.get("error", "")):
                self._clear_cache()
                return {"error": "cookie_expired"}
            return parse_summary(data)
        except Exception as e:
            return {"error": str(e)}
    
    def _re_auth(self):
        """重新认证：清除缓存，提示用户重新输入"""
        self._clear_cache()
        self.cookies_dict = None
        self.client = None
        
        # 提示用户
        show_warning("MiMo 用量监控", "Cookie 已过期，请重新输入。")
        
        # 重新输入
        if not self._init_cookies():
            show_error("MiMo 用量监控", "未获取到 Cookie，程序将退出。")
            self.running = False
            return False
        
        if not self._init_client():
            show_error("MiMo 用量监控", "创建客户端失败。")
            self.running = False
            return False
        
        return True
    
    def _update_loop(self):
        """数据更新循环"""
        while self.running:
            try:
                summary = self._fetch_data()
                
                if summary and summary.get("error") == "cookie_expired":
                    # Cookie 过期，重新认证
                    if not self._re_auth():
                        break
                    # 重新获取数据
                    summary = self._fetch_data()
                
                if summary and not summary.get("error"):
                    self.last_summary = summary
                    update_data = {
                        "total_consumed": summary.get("total_consumed", "N/A"),
                        "consumed_today": summary.get("consumed_today", "N/A"),
                        "cache_rate": summary.get("cache_hit_rate", "N/A"),
                        "total_tokens": summary.get("total_tokens", "N/A"),
                        "last_update": datetime.now().strftime("%H:%M"),
                        "status_color": COLORS["green"],
                    }
                    if self.widget:
                        self.widget.update_display(update_data)
            except:
                pass
            
            for _ in range(300):
                if not self.running:
                    break
                time.sleep(1)
    
    def _on_widget_click(self):
        if self.last_summary:
            if not self.detail_popup:
                self.detail_popup = DetailPopup(self.widget.root)
            x = self.widget.root.winfo_x()
            y = self.widget.root.winfo_y() - 230
            self.detail_popup.show(self.last_summary, x, y)
    
    def _on_refresh(self):
        summary = self._fetch_data()
        if summary and summary.get("error") == "cookie_expired":
            if not self._re_auth():
                return
            summary = self._fetch_data()
        if summary and not summary.get("error"):
            self.last_summary = summary
            update_data = {
                "total_consumed": summary.get("total_consumed", "N/A"),
                "consumed_today": summary.get("consumed_today", "N/A"),
                "cache_rate": summary.get("cache_hit_rate", "N/A"),
                "total_tokens": summary.get("total_tokens", "N/A"),
                "last_update": datetime.now().strftime("%H:%M"),
                "status_color": COLORS["green"],
            }
            if self.widget:
                self.widget.update_display(update_data)
    
    def run(self):
        # 初始化 Cookie（自动缓存 or 手动输入）
        if not self._init_cookies():
            return
        
        if not self._init_client():
            show_error("MiMo 用量监控", "创建 API 客户端失败")
            return
        
        self.widget = TaskbarWidget(
            on_click=self._on_widget_click,
            on_refresh=self._on_refresh
        )
        
        threading.Thread(target=self._update_loop, daemon=True).start()
        threading.Thread(target=self._on_refresh, daemon=True).start()
        self.widget.run()
        self.running = False


def main():
    app = MiMoTrayApp()
    app.run()


if __name__ == "__main__":
    main()
