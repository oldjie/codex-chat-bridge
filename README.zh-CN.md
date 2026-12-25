<div align="center">

# Codex Chat Bridge

**关掉 Codex 桌面端，在自己的 Python 程序里接着聊。**

在 Python 脚本、终端或本地网页中继续已有会话，无需重新粘贴上下文。

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

[English](README.md) · **简体中文**

</div>

## 连续追问

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()
print(bot.ask("把刚才的讨论整理成三条要点。"))
print(bot.ask("展开讲讲第二条。"))
```

在终端按编号选一次会话。第一次 `ask()` 返回三条要点，第二次就能直接追问「第二条」。重启程序后，选回同一条会话即可继续。

## 快速开始

安装 Python 3.10+，用 ChatGPT 账号登录本机 [Codex CLI](https://developers.openai.com/codex/cli/)。如果还没有会话，先在 Codex 里聊几句。无需另填 API Key。

```sh
git clone https://github.com/oldjie/codex-chat-bridge.git
cd codex-chat-bridge
python -X utf8 -m codex_bridge --check
```

看到会话数量后，任选一种方式开始。

| 使用方式 | 在仓库根目录运行 | 操作 |
| :--- | :--- | :--- |
| Python | `python -m pip install .` | 在自己的脚本里运行上面的示例 |
| 终端 | `python -X utf8 -m codex_bridge` | 按编号选会话，输入空行退出 |
| 网页 | `python -X utf8 web_demo.py` | 网页按 Ctrl+Enter 发送，终端按 Ctrl+C 停止 |

也可以直接把 [codex_bridge.py](codex_bridge.py) 复制到脚本旁边，省去安装步骤。

## 选择与切换会话

| 想做什么 | 写法 |
| :--- | :--- |
| 列出最近 10 条会话，每条含 `id` 和 `title` | `bot.list_sessions(limit=10)` |
| 获取当前会话 ID | `saved_id = bot.thread_id` |
| 用已保存的 ID 启动，跳过手动选择 | `bot = CodexBridge(thread_id=saved_id)` |
| 切换到另一条会话 | `bot.select_session(other_id)` |

> **仅供个人本机使用。** 提问需要联网、消耗账号额度，并写入原会话。请勿分享启动链接或转发端口。若发送超时，先检查原会话再重试。
