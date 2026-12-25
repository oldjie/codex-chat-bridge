<div align="center">

# Codex Chat Bridge

**Continue a Codex desktop conversation in your own app or web page.**

Use your existing Codex sign-in. No separate API key required.

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

**English** · [简体中文](README.zh-CN.md)

</div>

## Features

Codex Chat Bridge comes with a terminal chat and a local web interface. You can also import the Python module into your app and build a Codex client with just the features you need.

- **One thread across interfaces.** Close the desktop app and keep chatting. New messages and replies go into the same thread, so you can pick it up again on desktop.
- **Codex manages context.** Send just the next question. Your app can skip storing, assembling and resending the chat history.
- **A thread for each project.** Pick a recent conversation or have your app save a thread ID for each project and resume it when the project opens.
- **Your own interface.** Build a conversation picker and chat box, or add a button that sends selected text to Codex and displays the reply in the same window.

## Use cases

| Integration | Example |
| :--- | :--- |
| Paper reader | Send a selected paragraph to the paper's thread and reuse the terminology agreed on in earlier translations. |
| Code editor | Send the latest error to the project thread so Codex can take previous fixes into account. |
| Study site | Send a slide excerpt to the course thread and keep the notation and answer format you chose earlier. |
| Analytics dashboard | Send this week's summary and interpret changes using the metric definitions from your previous discussion. |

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
| Python | `python -m pip install .` | Add `from codex_bridge import CodexBridge` to your script. |
| Terminal | `python -X utf8 -m codex_bridge` | Pick a thread by number. Enter a blank line to exit. |
| Browser | `python -X utf8 web_demo.py` | Ctrl+Enter sends. Ctrl+C in the terminal stops the server. |

To skip installation, copy [codex_bridge.py](codex_bridge.py) next to your script.

## Python API

| Task | Python |
| :--- | :--- |
| Create a bridge | `bot = CodexBridge()` |
| Pick a thread by number in the terminal | `bot.select_session()` |
| Send a question and get the full reply as a string | `reply = bot.ask(question)` |
| List 10 recent threads with `id` and `title` | `bot.list_sessions(limit=10)` |
| Get the selected ID | `saved_id = bot.thread_id` |
| Skip the picker using a saved ID | `bot = CodexBridge(thread_id=saved_id)` |
| Switch threads | `bot.select_session(other_id)` |

> **For personal use on your computer.** Questions go online, use your account allowance and are saved in the original thread. Keep the launch link private and avoid port forwarding. After a timeout, check the thread before retrying.
