<div align="center">

# Codex Chat Bridge

**Continue a Codex conversation in Python, even with the desktop app closed.**

Use your existing Codex sign-in and conversations. No separate API key required.

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

**English** · [简体中文](README.zh-CN.md)

</div>

## What can I do with it?

Codex Chat Bridge is a Python module that also comes with a terminal chat and a local web interface.

- **Chat without writing code.** Follow the [quick start](#quick-start) to launch either interface. Pick a recent conversation by number in the terminal and ask your next question.
- **Add chat to your app.** Pass the text from an input field to `bot.ask()`. It returns the full reply as a string you can display or process in your code.
- **Pick up where you left off.** New messages and replies are saved in the original thread. After a restart, select it again or [pass a saved thread ID](#choosing-a-thread-in-your-app) to skip the picker.

## Continue a conversation in Python

Try turning a decision about duplicate orders into a Python function. Start by sending this message in the Codex desktop app.

> My orders table has two columns, order ID and last updated. When rows share an order ID, keep only the most recently updated row.

Once Codex replies, you can close the desktop app. Create `demo.py` next to [codex_bridge.py](codex_bridge.py) and paste in this example.

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()

print(bot.ask("Which row did we decide to keep for duplicate orders?"))
print(bot.ask("Write a Python function that applies that rule."))
```

Run `python demo.py`. When `select_session()` lists recent conversations, enter the number for the one about orders.

The first question draws on the original conversation to recover the rule. The second question refers to “that rule” to request the function. Both replies appear in your terminal.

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
