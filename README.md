<div align="center">

# Codex Chat Bridge

**Continue a Codex conversation in Python, even with the desktop app closed.**

Pick up an existing thread in your script, terminal or browser without copying the chat history.

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

**English** · [简体中文](README.zh-CN.md)

</div>

## Ask a follow-up

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()
print(bot.ask("Summarize our discussion in three points."))
print(bot.ask("Tell me more about the second point."))
```

Choose a thread by number in the terminal. Each `ask()` returns a string. The second call can refer to the first reply without passing it back in. After a restart, select the same thread to continue.

## Quick start

Install Python 3.10+ and sign in to the local [Codex CLI](https://developers.openai.com/codex/cli/) with ChatGPT. If this is your first time using Codex, start a conversation there first. No separate API key is required.

```sh
git clone https://github.com/oldjie/codex-chat-bridge.git
cd codex-chat-bridge
python -X utf8 -m codex_bridge --check
```

Once the check prints a session count, choose how to chat.

| Interface | Run from the repository root | Next step |
| :--- | :--- | :--- |
| Python | `python -m pip install .` | Use the example above in your script |
| Terminal | `python -X utf8 -m codex_bridge` | Pick a thread by number. Enter a blank line to exit. |
| Browser | `python -X utf8 web_demo.py` | Ctrl+Enter sends. Ctrl+C in the terminal stops the server. |

To skip installation, copy [codex_bridge.py](codex_bridge.py) next to your script.

## Choosing a thread in your app

| Task | Python |
| :--- | :--- |
| List 10 recent threads with `id` and `title` | `bot.list_sessions(limit=10)` |
| Get the selected ID | `saved_id = bot.thread_id` |
| Skip the picker using a saved ID | `bot = CodexBridge(thread_id=saved_id)` |
| Switch threads | `bot.select_session(other_id)` |

> **For personal use on your computer.** Questions go online, use your account allowance and are saved in the original thread. Keep the launch link private and avoid port forwarding. After a timeout, check the thread before retrying.
