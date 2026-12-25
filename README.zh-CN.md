# Codex Chat Bridge

[English](README.md) · **简体中文**

用自己的 Python 程序接着聊已有的 Codex 对话。选好会话后，每次调用 `ask()` 都会得到这轮的最终文字回复。关闭 Codex 桌面端后，也可以继续提问。

**Python 3.10+ · 运行时仅依赖标准库 · 需要本机 Codex CLI · 非官方项目**

```python
from codex_bridge import CodexBridge

bot = CodexBridge()
bot.select_session()
print(bot.ask("刚才讨论的两种方案，哪一种更容易测试？"))
```

这段代码适合用在一条已经讨论过两种方案的对话里。**每次提问都会使用你的账号额度，并写入选中的原会话。** 初次使用建议先建一条没有敏感内容的测试对话。

## 快速开始

1. 安装支持 App Server 的 [Codex CLI](https://developers.openai.com/codex/cli/)，通过 ChatGPT 账号登录。创建一条测试会话，等上一轮结束。无需额外填写 API Key，生成回答需要联网。
2. 下载仓库并检查连接。检查只显示返回的近期会话数量，不发送问题。

```sh
git clone https://github.com/oldjie/codex-chat-bridge.git
cd codex-chat-bridge
python -X utf8 -m codex_bridge --check
```

3. 在仓库根目录选择一种方式运行。

| 命令 | 使用方式 |
| --- | --- |
| `python -X utf8 -m codex_bridge` | 在终端按编号选会话，输入问题并回车。输入空行退出。 |
| `python -X utf8 web_demo.py` | 在终端选会话，浏览器会自动打开。按 Ctrl+Enter 发送，在终端按 Ctrl+C 停止服务。 |

页面跟随浏览器语言显示中文或英文。刷新会清空页面上显示的消息，原会话仍保留。重启程序后选回同一条对话即可继续。请用 Python 启动网页，以便浏览器获取临时访问令牌。

## 接入自己的程序

把 [codex_bridge.py](codex_bridge.py) 复制到自己的脚本旁边即可。也可以在仓库根目录运行 `python -m pip install .` 安装模块。[网页示例](web_demo.py)和 [HTML 页面](index.html)保留在仓库中，安装模块时不会一起安装。

如果你在写桌面应用，可以让用户在自己的界面上选择会话，把选中的 ID 传给模块。查询列表和等待回答都会阻塞当前线程，建议放到后台线程执行。

```python
from codex_bridge import BridgeError, CodexBridge

def recent_choices():
    return [(s.id, s.title) for s in CodexBridge().list_sessions(limit=10)]

def reply(selected_id, question):
    bot = CodexBridge(thread_id=selected_id, timeout=180)
    try:
        return bot.ask(question)
    except BridgeError as error:
        return f"请先核对原会话再重试。{error}"
```

| 接口 | 用法 |
| --- | --- |
| `list_sessions(limit=20)` | 返回近期会话列表，每项包含 `id` 和 `title`。可请求 1～100 条，未命名会话不展示原消息预览。 |
| `select_session(thread_id=None)` | 省略参数时在终端选择。直接传入 ID 时，恢复会话时才检查访问权限。返回所选 ID。 |
| `thread_id` | 当前会话 ID，未选择时为 `None`。如需跨进程保存，请妥善保管。 |
| `ask(question)` | 提交一条非空问题，返回最终文字。提交成功后默认等待 300 秒，前面的每次协议请求各有 60 秒超时。 |

参数不合法会抛出 `ValueError`，连接、权限及问答异常会抛出 `BridgeError`。超时也可能发生在问题已经提交之后，请先回原会话确认，避免重复发送。

## 为什么进程结束后还能续聊

每次调用时，模块启动本机 [Codex App Server](https://developers.openai.com/codex/app-server/)，通过标准输入输出交换 JSON 消息。提问时先恢复选中的会话，核对会话 ID、只读权限和运行状态，再提交一轮问题。收到的事件必须同时匹配会话和轮次，模块才会返回对应答案并关闭子进程。

`excludeTurns=True` 让恢复请求的返回结果省略历史消息，Codex 仍可使用原会话上下文。长对话可能被压缩。模块不另建聊天数据库，目前只支持续接已有会话和返回最终文字。

## 隐私与使用边界

- 使用可信的 CLI 和干净的工作目录。模块请求只读模式、关闭部分工具并拒绝审批请求。只读模式下仍可能读取文件，处理敏感信息前请检查本机配置和已接入的服务。
- 终端会显示会话标题和 ID 末六位。请勿公开截图、分享启动链接或把已打开的页面交给他人使用。获得页面操作权的人可能通过追问了解之前的内容。
- 网页只监听 `127.0.0.1` 的随机端口，并校验主机、来源和临时令牌。仅供个人本机使用，请勿转发端口或部署为多人服务。
- 同一会话尽量只用一个客户端发送。模块会阻止同一实例并发提问，多个独立进程仍有可能同时提交。
- 提交问题反馈时，请勿附上真实会话 ID、登录文件、私人提问或未脱敏日志。

## 常见问题与测试

找不到 Codex 时，请将环境变量 `CODEX_EXE` 设置为可信 CLI 的绝对路径。Windows 下请选择原生 CLI 可执行文件，避免选中桌面启动器或 `.cmd` 包装脚本。macOS 和 Linux 下可通过 PATH 查找名为 `codex` 的可信可执行程序或脚本。

App Server 协议与 CLI 参数可能随版本变化。`--check` 仅检查初始化、登录和会话列表，未发送真实问题。若恢复失败，请对照 [App Server 文档](https://developers.openai.com/codex/app-server/)核对版本和配置。

```sh
python -m unittest discover -s tests -v
```

自动化测试使用模拟 App Server 和本机 HTTP，无需登录或调用在线模型。已在 Windows、Python 3.10、Codex CLI 0.180.0-alpha.5.1 环境验证连接和列表读取。连续提问及网页测试使用模拟回复。
