# Codex Chat Bridge

**English** · [简体中文](README.zh-CN.md)

Continue an existing local Codex conversation from your own Python program. Select a thread once, call `ask()` for each follow-up, and get the final text back. You can close the desktop app between turns.

**Python 3.10+ · Standard library at runtime · Local Codex CLI required · Unofficial**

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()
print(bot.ask("Which of the two options we discussed is easier to test?"))
```

The question above assumes you selected a thread that already discusses two options. **Each question uses your signed-in account and is saved to the selected conversation.** Start with a non-sensitive test thread.

## Try it locally

1. Install a compatible [Codex CLI](https://developers.openai.com/codex/cli/) and sign in with ChatGPT. Create a test conversation and let it finish. No separate API key is required. Generating answers requires a network connection and uses your account allowance.
2. Clone the repository and run the connection check. It only displays the number of recent threads returned. It sends no prompt.

```sh
git clone https://github.com/oldjie/codex-chat-bridge.git
cd codex-chat-bridge
python -X utf8 -m codex_bridge --check
```

3. Choose one interface from the repository root.

| Command | What happens |
| --- | --- |
| `python -X utf8 -m codex_bridge` | Select a thread in the terminal. Type a question, or press Enter on an empty line to exit. |
| `python -X utf8 web_demo.py` | Select a thread in the terminal. Your browser opens a local chat. Ctrl+Enter sends and Ctrl+C in the terminal stops the server. |

The browser follows your browser language (Chinese or English). Refreshing clears the visible messages. Restarting the program lets you choose the same thread again. Open the demo via Python so the browser receives the temporary access key.

## Embed it in another application

Copy [codex_bridge.py](codex_bridge.py) next to your script, or run `python -m pip install .` from this checkout. Only the Python module is installed. The [web demo](web_demo.py) and [HTML](index.html) stay in the checkout.

For a GUI, use your own picker and pass the chosen ID explicitly. Run blocking calls on a worker thread.

```python
from codex_bridge import BridgeError, CodexBridge

def recent_choices():
    return [(s.id, s.title) for s in CodexBridge().list_sessions(limit=10)]

def reply(selected_id, question):
    bot = CodexBridge(thread_id=selected_id, timeout=180)
    try:
        return bot.ask(question)
    except BridgeError as error:
        return f"Check the conversation before retrying. {error}"
```

| API | Behavior |
| --- | --- |
| `list_sessions(limit=20)` | Returns recent `Session` objects with `id` and `title`. Limit is 1–100. Untitled threads omit message previews. |
| `select_session(thread_id=None)` | Prompts if omitted. A supplied ID is checked on resume. Returns the selected ID. |
| `thread_id` | Current ID or `None`. Store privately if you need it after restart. |
| `ask(question)` | Sends one non-empty string and returns the final text. The default turn wait is 300 seconds after submission. Each setup RPC has its own 60-second timeout. |

Invalid inputs raise `ValueError`. Connection, permission and turn failures raise `BridgeError`. A timeout can occur **after** submission. Check the thread before retrying to avoid duplicate messages.

## How continuation works

Each call starts a local [Codex App Server](https://developers.openai.com/codex/app-server/) and exchanges JSON messages over standard input and output. For a question, the bridge resumes the selected thread, checks its identity, sandbox and activity, then starts one turn. It matches the thread and turn IDs before returning the answer and closing the subprocess.

`excludeTurns=True` keeps old messages out of the resume response. Codex still uses the thread context. Long conversations may be compacted. The bridge keeps no separate chat database. It only supports existing conversations and final text replies.

## Privacy and limitations

- Use a trusted CLI and a clean working directory. The bridge requests read-only mode, disables several tools and rejects approval requests. Local files may still be readable. Review your Codex settings and connected services before using sensitive data.
- Keep the terminal, browser tab and launch URL private. The picker shows titles and ID suffixes. Someone who can use the active page could ask about earlier messages.
- The demo binds to `127.0.0.1` on a random port and checks the host, origin and a temporary token. Keep it on your computer. Do not forward the port or use it as a shared service.
- Use one client at a time per thread. The bridge guards against overlapping calls on one instance. Separate processes can still race.
- Do not include local logs, account files, session IDs or private prompts in issues.

## Troubleshooting and tests

If discovery fails, set `CODEX_EXE` to the absolute path of a trusted native Codex CLI. On Windows, point it at the CLI executable rather than a desktop launcher or a `.cmd` wrapper. On macOS or Linux a native executable or trusted executable script named `codex` can be found on PATH.

The App Server protocol and CLI flags can change. A successful `--check` verifies initialization, login and listing. It does not submit a turn. If resume fails, compare your CLI version and settings with the [App Server reference](https://developers.openai.com/codex/app-server/).

```sh
python -m unittest discover -s tests -v
```

The tests use a fake App Server and loopback HTTP. They require no login or online model. Checked on Windows with Python 3.10 and Codex CLI 0.180.0-alpha.5.1 for connection and listing. Follow-up and browser tests used simulated replies.
