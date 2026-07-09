# -*- coding: utf-8 -*-
"""
MiMo 用量监控 - 任务栏插件
打包后的启动入口
"""
import sys
import os
import time
import traceback

# 设置工作目录为 exe 所在目录
if getattr(sys, 'frozen', False):
    os.chdir(os.path.dirname(sys.executable))
else:
    os.chdir(os.path.dirname(os.path.abspath(__file__)))

sys.path.insert(0, os.getcwd())

try:
    from main import main
    main()
except Exception as e:
    # 获取完整错误堆栈
    error_detail = traceback.format_exc()
    
    # 写日志文件
    log_path = os.path.join(os.getcwd(), "error.log")
    try:
        with open(log_path, "w", encoding="utf-8") as f:
            f.write(f"错误: {e}\n\n{error_detail}")
    except:
        pass
    
    # 用 tkinter 弹窗显示详细错误
    try:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("MiMo 用量监控", 
                             f"启动失败:\n{e}\n\n"
                             f"详细信息已保存到:\n{log_path}")
        root.destroy()
    except:
        pass
