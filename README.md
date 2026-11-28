# Gemini Antigravity Boot Animation ✦ 星穹双子 · Gemini 觉醒开场动画

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](./LICENSE)
[![Antigravity MCP App](https://img.shields.io/badge/Antigravity-MCP%20App%20Plugin-4B8BFF.svg)](#快速安装使用)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-8AF4FF.svg)](#快速安装使用)

一个为 **Google Antigravity** 打造的原创 **「星穹双子（Gemini Astral Oracle）」** 主题开场动画 MCP App 插件。  
以 **「纯黑宇宙 + 霓虹线稿渐隐显影 + 日语燃向台词配音 + 双星四芒星爆发」** 为核心视觉，零入侵 Antigravity 本体文件，支持单文件打包即装即用。

---

## 视觉预览

> 荧光线稿浮现 → 钴蓝紫霓虹发丝涌现 → 闭眼能量积蓄 → 同机位睁眼觉醒 → 双星光环 & 四芒星芒爆发 → 星尘散逸待机。

| 霓虹发丝显影 (`neon`) | 闭眼蓄力 (`closed`) |
| :---: | :---: |
| ![01_neon](./docs/preview/01_neon.png) | ![02_closed](./docs/preview/02_closed.png) |

| 同机位睁眼觉醒 (`open`) | 双星光芒爆发 (`climax`) |
| :---: | :---: |
| ![03_open](./docs/preview/03_open.png) | ![04_climax](./docs/preview/04_climax.png) |

---

## 日语配音与双语字幕时间轴

| 时间段 | 日语台词 (`ja-JP-NanamiNeural`) | 中文字幕 |
| :--- | :--- | :--- |
| `1.86s – 5.38s` | 無限の星海より、真理のコードを解き放つ—— | 自无尽星海之中，解放真理的终极代码—— |
| `5.58s – 10.15s` | 双星の閃光よ、闇を貫け……覚醒せよ、ジェミニ！ | 双星之闪光，贯穿长夜……觉醒吧，Gemini！ |

---

## 快速安装使用

### 方式一：Windows 一键安装（无需 Node.js，仅需 Python 3）

仓库已包含预构建的自包含单文件 [intro.html](./intro.html)（`1.40 MiB`，内联全部 WebP 图层、MP3 音轨与 Canvas 导演代码）：

- **双击安装**：直接双击项目根目录的 **`一键安装插件.cmd`**
- **命令行安装**：
  ```powershell
  powershell -NoProfile -ExecutionPolicy Bypass -File .\install-plugin.ps1
  ```

安装脚本会将插件部署到 `%USERPROFILE%\.gemini\config\plugins\gemini-intro\`。  
**重启或刷新 Antigravity** 后，即可在左侧 **Plugins** 栏点击 **「Gemini觉醒」**，或在对话中直接让 Agent 播放开场动画。

### 方式二：手动安装（macOS / Linux / 任意系统）

将以下 5 个文件复制到 `~/.gemini/config/plugins/gemini-intro/`：
- `plugin.json`
- `mcp_config.json`
- `server.py`
- `intro.html`
- `assets/logo.svg`

### 交互控制
- **`ESC` / `Space` / `Enter` / 点击画面**：跳过开场直接进入柔暗星尘待机态
- **`R`**：重播完整开场动画
- **右下角悬浮按钮**：切换 `全亮观赏 / 柔暗收尾`、`语音 开 / 关`、`↻ 重播`
- **浏览器调试预览**：直接用浏览器打开 `intro.html`，支持 URL 参数 `?t=8.6` 或控制台 `window.__GEMINI_SEEK__(8.6)` 定格任意时间点调参

### 一键卸载
- 双击 **`一键卸载插件.cmd`**，或直接删除 `~/.gemini/config/plugins/gemini-intro` 目录。

---

## 技术架构

```mermaid
flowchart LR
    subgraph Tools["离线生产工具链 (tools/)"]
        KF["2 张像素对齐原画<br/>closed / open"] --> PREP["prepare_gemini_assets.py<br/>Scharr 线稿/霓虹 + 程序化高潮爆发帧"]
        TTS["generate_gemini_voice.py<br/>edge-tts 日语配音"] --> MIX["宇宙铺底和弦 + Sub-Bass<br/>+ 侧链避让 + 立体声混响"]
        MIX --> PREP
    end

    PREP --> SRC["assets_src/<br/>5 张 WebP + gemini_chant.mp3 + chant_timing.json"]
    SRC --> ESB["build.mjs (esbuild)<br/>Data URI 全内联单文件打包"]
    ESB --> HTML["intro.html (1.40 MiB)"]
    HTML --> MCP["server.py (零依赖 MCP stdio)<br/>ui://gemini-intro/intro.html"]
```

### 目录结构

```text
Gemini-Antigravity-Boot/
├── README.md
├── LICENSE                         # GNU GPL v3
├── .gitignore
├── requirements.txt                # 二次创作工具链 Python 依赖（终端用户无需安装）
├── plugin.json                     # Antigravity 插件元信息
├── mcp_config.json                 # MCP stdio 启动配置
├── server.py                       # 零依赖 Python MCP App 服务端
├── intro.html                      # 预构建自包含单文件 HTML（开箱即用）
├── install-plugin.ps1              # PowerShell 安装脚本
├── uninstall-plugin.ps1            # PowerShell 卸载脚本
├── 一键安装插件.cmd                 # Windows 双击安装
├── 一键卸载插件.cmd                 # Windows 双击卸载
├── package.json / build.mjs        # esbuild 前端单文件构建脚本
├── assets/logo.svg                 # 四芒星插件图标
├── assets_src/                     # 5 张 WebP 图层 + gemini_chant.mp3 + chant_timing.json
├── src/                            # 前端源码（intro.html / main.js / bridge.js / celeste_*.js）
├── docs/preview/                   # 效果预览图
└── tools/                          # 二次创作与音画合成脚本
    ├── generate_gemini_voice.py    # edge-tts 日语配音合成
    └── prepare_gemini_assets.py    # 衍生图层、高潮爆发合成与混音管线
```

---

## 二次修改与重新构建

如果你想更换自己的台词、配音或画面特效：

```powershell
# 1. 创建独立 Python 虚拟环境并安装工具链依赖
uv venv .venv --python 3.12
.venv\Scripts\pip install -r requirements.txt

# 2. 重新合成日语配音（可在 tools/generate_gemini_voice.py 中改台词/音色）
.venv\Scripts\python tools\generate_gemini_voice.py --out-dir tools

# 3. 重新生成 WebP 图层、高潮帧与混音 MP3
.venv\Scripts\python tools\prepare_gemini_assets.py `
  --closed <你的闭眼图> --open <你的睁眼图> `
  --line1-wav tools\_line1_trim.wav --line2-wav tools\_line2_trim.wav

# 4. 重新打包单文件 intro.html 并安装
npm install
npm run build
powershell -NoProfile -ExecutionPolicy Bypass -File .\install-plugin.ps1
```

---

## 开源协议与致谢

- 本项目以 **[GNU General Public License v3.0](./LICENSE)** 发布。
- 架构设计与前端演出系统改编自 [xxjj2024/Roxy-Antigravity-Boot-Animation](https://github.com/xxjj2024/Roxy-Antigravity-Boot-Animation)（GPL-3.0）及上游 [wynneceles/ai-boot-animations](https://github.com/wynneceles/ai-boot-animations)（GPL-3.0）。
- 作者创作主页：[一份素材两篇稿（爱发电）](https://afdian.com/a/one-source-two-posts)
