<div align="center">

# Codex Chat Bridge

**在自己的程序或网页里，继续 Codex 桌面端的对话。**

使用本机已登录的 Codex 账号，无需额外申请 API Key。

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-2563eb?style=flat-square)
![Standard library](https://img.shields.io/badge/Runtime-stdlib_only-0f766e?style=flat-square)
![Codex CLI](https://img.shields.io/badge/Codex_CLI-required-475569?style=flat-square)

[English](README.md) · **简体中文**

</div>

## 核心特性

Codex Chat Bridge 自带终端和本地网页两种聊天界面。你也可以把这个 Python 模块嵌入现有应用，定制自己的 Codex 客户端。

- **沿用原会话**　关掉桌面端后仍能继续提问。新问答会写回同一条会话，回到桌面端也能接着聊。
- **上下文由 Codex 管理**　每次只需发送新问题，应用无需自行保存、拼接和重发聊天记录。
- **按项目续聊**　可以从最近的对话中选择，也可以让程序为每个项目保存会话 ID，下次打开项目时直接恢复。
- **自定义界面**　你可以自己设计会话列表和输入框，也可以把选中的文字一键发给 Codex，在原窗口显示回复。

## 应用场景

| 接入位置 | 使用示例 |
| :--- | :--- |
| 论文阅读器 | 把选中的段落发到论文会话，沿用前文确定的术语译法。 |
| 代码编辑器 | 把最新报错发到项目会话，结合已经试过的修复方法继续排查。 |
| 课程复习网页 | 把当前课件片段发到课程会话，沿用之前约定的符号和答题格式。 |
| 数据看板 | 发送本周的指标摘要，按上次约定的统计口径分析变化。 |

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
| Python | `python -m pip install .` | 在脚本中导入 `from codex_bridge import CodexBridge` |
| 终端 | `python -X utf8 -m codex_bridge` | 按编号选会话，输入空行退出 |
| 网页 | `python -X utf8 web_demo.py` | 网页按 Ctrl+Enter 发送，终端按 Ctrl+C 停止 |

也可以直接把 [codex_bridge.py](codex_bridge.py) 复制到脚本旁边，省去安装步骤。

## 常用接口

| 操作 | 写法 |
| :--- | :--- |
| 创建实例 | `bot = CodexBridge()` |
| 在终端按编号选择会话 | `bot.select_session()` |
| 发送问题，获取完整文字回复 | `reply = bot.ask(question)` |
| 列出最近 10 条会话，每条含 `id` 和 `title` | `bot.list_sessions(limit=10)` |
| 获取当前会话 ID | `saved_id = bot.thread_id` |
| 用已保存的 ID 启动，跳过手动选择 | `bot = CodexBridge(thread_id=saved_id)` |
| 切换到另一条会话 | `bot.select_session(other_id)` |

> **仅供个人本机使用。** 提问需要联网、消耗账号额度，并写入原会话。请勿分享启动链接或转发端口。若发送超时，先检查原会话再重试。
