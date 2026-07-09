# MiMo Tray

一个 Windows 任务栏悬浮窗口，实时显示小米 MiMo API 的 Token 用量和费用信息。

## ⚠️ 免责声明

本工具仅供个人学习和使用，通过调用 MiMo 平台内部接口获取用户自己的用量数据。请遵守 MiMo 平台的服务条款。使用者需自行承担风险。

- 仅限个人使用，请勿分享给他人
- 请勿高频调用，避免对平台造成负担
- 请勿用于商业用途或公开服务
- 内部接口随时可能变更，不保证长期可用

## ✨ 功能

- 📊 实时显示累计消费、本月消费、Token 用量、缓存命中率
- 🖱️ 左键拖动移动窗口位置
- 🖱️ 左键点击显示详情弹窗
- 📋 右键菜单：刷新、缩放、退出
- 🔍 Ctrl + 滚轮调整大小（60% ~ 200%）
- 🔄 Cookie 自动缓存，下次打开无需重复输入
- 🪟 永远置顶、透明背景，融入桌面

## 📸 界面

```
● MiMo │ ¥62.41 │ 本月 29.57 │ 3.42亿 │ 缓存 96%
```

点击后显示详情：

```
┌─────────────────────────┐
│ MiMo 用量详情          ✕ │
├─────────────────────────┤
│ 套餐类型          按量计费 │
│ 累计消费           ¥62.41 │
│ 本月消费         ¥29.57/月│
│ 总 Token           3.42亿 │
│ 输入 Token         3.40亿 │
│ 输出 Token         185.0万│
│ 缓存 Token         3.25亿 │
│ 缓存命中率            96% │
└─────────────────────────┘
```

## 🚀 快速开始

### 方式一：直接运行 exe

1. 从 [Releases](../../releases) 下载 `MiMo Tray.exe`
2. 双击运行
3. 首次运行会弹出 Cookie 输入框，按提示操作即可

### 方式二：从源码运行

```bash
# 克隆仓库
git clone https://github.com/your-username/mimo-tray.git
cd mimo-tray

# 安装依赖
pip install requests

# 运行
python launcher.py
```

## 📋 Cookie 获取方法

程序需要你的 MiMo 平台 Cookie 才能调用内部 API。

1. 打开 Chrome，访问 https://platform.xiaomimimo.com 并登录
2. 按 **F12** 打开开发者工具
3. 点击顶部的 **Application**（应用程序）标签
4. 左侧 **Cookies** → 点击 `https://platform.xiaomimimo.com`
5. 找到以下 4 个 Cookie，**双击 Value 列复制值**：
   - `userId`
   - `api-platform_ph`
   - `api-platform_slh`
   - **`api-platform_serviceToken`**（最关键）
6. 在程序弹出的输入框中分别粘贴

## 🎮 操作说明

| 操作 | 功能 |
|------|------|
| 左键拖动 | 移动窗口位置 |
| 左键点击（不拖动） | 显示详情弹窗 |
| 右键 | 弹出菜单 |
| Ctrl + 滚轮 | 调整大小 |

## 🔧 技术原理

### 数据获取

MiMo 平台没有公开的用量查询 API，但网页控制台内部有接口。通过浏览器抓包发现：

- `/api/v1/usage` — 获取 Token 用量和费用数据
- `/api/v1/userProfile` — 获取用户信息
- `/api/v1/tokenPlan/usage` — 获取 Token Plan 用量（如有订阅）
- `/api/v1/tokenPlan/subscription/status` — 获取订阅状态

这些接口需要小米账号的 Session Cookie 认证。

### API 响应格式

```json
{
  "code": 0,
  "data": {
    "tokenUsage": {
      "inputToken": 324572910,
      "outputToken": 1789779,
      "cacheToken": 310166579,
      "totalToken": 326362689
    },
    "costUsage": {
      "totalCost": "60.49",
      "currentMonthCost": "27.65"
    }
  }
}
```

### Cookie 缓存

首次输入的 Cookie 会保存到 `.cookie_cache.json`（24 小时有效），下次打开自动加载。Cookie 过期时会提示重新输入。

## 📦 打包为 exe

```bash
pip install pyinstaller
pyinstaller mimo-tray.spec --clean
```

生成的 exe 在 `dist/MiMo Tray.exe`。

## 📁 项目结构

```
mimo-tray/
├── launcher.py              # 打包入口
├── main.py                  # 主程序
├── cookie_reader_manual.py  # Cookie 获取（GUI 输入）
├── mimo_api.py              # MiMo API 客户端
├── taskbar_widget.py        # 任务栏悬浮窗口 UI
├── mimo-tray.spec           # PyInstaller 打包配置
├── requirements.txt         # 依赖
├── .gitignore               # Git 忽略规则
└── README.md                # 说明文档
```

## ⚠️ 已知限制

- Cookie 有效期约 1-30 天，过期需重新输入
- 仅支持 Windows（依赖 tkinter 和 Windows 任务栏）
- 不支持 Token Plan 的余额查询（仅按量计费有完整数据）

## 📄 License

MIT
