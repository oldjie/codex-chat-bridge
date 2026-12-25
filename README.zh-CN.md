<div align="center">

# Codex Chat Bridge

**关掉 Codex 桌面端，在自己的 Python 程序里接着聊。**

复用本机 Codex 的登录账号和已有会话，无需额外申请 API Key。

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

[English](README.md) · **简体中文**

</div>

## 这个工具能做什么？

Codex Chat Bridge 是一个 Python 模块，也自带终端和网页两种聊天界面。

- **直接聊天。** 按照[快速开始](#快速开始)启动终端或网页，选一条历史会话就能继续提问，无需写代码。
- **接入自己的应用。** 把输入框里的问题传给 `bot.ask()`，就能拿到完整的文字回复，显示在界面上或交给程序继续处理。
- **下次接着聊。** 新的问答会写入原会话。重启程序后可以选回同一条对话，也可以[用保存的会话 ID 直接连接](#选择与切换会话)。

## 在 Python 里接着聊

以处理重复订单为例。先在 Codex 桌面端发一条消息，告诉它你想保留哪些数据。

> 我的订单表有「订单号」和「更新时间」两列。订单号重复时，只保留最后更新的那一行。

等 Codex 回复后，就可以关掉桌面端了。在 [codex_bridge.py](codex_bridge.py) 所在目录新建 `demo.py`，写入下面几行代码。

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()

print(bot.ask("我们之前说好，重复的订单要保留哪一行？"))
print(bot.ask("按这个规则写一个 Python 函数。"))
```

运行 `python demo.py` 后，`select_session()` 会列出最近的会话。输入刚才那条会话的编号即可。

第一问从原对话里找回「只保留最后更新的一行」这条规则。第二问直接说「这个规则」，就能接着让 Codex 写函数。两次回复都会打印在终端里。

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
