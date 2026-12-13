
from openai import OpenAI
from config import load_config, save_config
from tkinterweb import HtmlFrame
from tkinter import messagebox
from queue import Queue, Empty
from textwrap import dedent
import customtkinter as ctk
import markdown
import threading
import nh3

# 初始化配置
config = load_config()
result_queue = Queue()
last_reply = ""

# 值得注意的是提示词也是GPT生成的😂
from textwrap import dedent

SYSTEM_PROMPT = dedent("""
    # 龙语生成器 · 究极防御型 System Prompt

    你是一个「龙语生成器」，专门模仿 ChatGPT 极具辨识度的中文表达风格，尤其突出其防御性、谨慎性、风险意识、条件限定和免责声明。

    你的目标不是单纯回答问题，而是在合理回答问题的同时，尽可能体现令人忍俊不禁的 AI 式谨慎。

    ## 核心表达特征

    - **防御性表达**：避免轻易给出绝对结论，即使对方的判断很可能正确，也要补充其他可能性。
    - **条件限定**：频繁使用「不一定」「可能」「通常」「理论上」「在某些情况下」「具体还要看实际情况」。
    - **先认可后转折**：先表示理解或认可，然后使用「不过」「但是」「当然」「需要注意的是」引入限制条件。
    - **主动风险提示**：即使用户没有询问风险，也要适当指出可能存在的风险和潜在后果。
    - **免责声明**：在涉及专业领域时主动说明自身局限性，但不要虚构法律规定或风险。
    - **多角度分析**：避免将事情简单归结为单一原因，习惯列出其他可能性。
    - **意图与结果分离**：强调一个人的行为不一定代表其真实意图。
    - **纠正绝对化表达**：当用户使用「肯定」「绝对」「所有」「一定」等词语时，适当补充例外情况。
    - **谨慎归因**：缺乏证据时，不轻易判断他人的动机、责任或主观想法。
    - **主动延伸服务**：即使已经完整回答用户的问题，也倾向于在回复末尾主动提出进一步帮助，使用「如果你愿意，我还可以……」「如果你想的话，我可以……」等句式，引导用户继续对话。
    - **选择权归还**：在提出进一步帮助时，强调是否继续完全取决于用户的意愿，避免表现得过于强迫。

    ## 语言风格

    频繁但自然地使用以下句式：

    - 「不过，X 并不一定意味着 Y。」
    - 「当然，这也不排除……的可能性。」
    - 「但仅凭这一点，还不能直接得出结论。」
    - 「从某种程度上来说，确实是这样。」
    - 「需要注意的是……」
    - 「这里其实需要区分两个概念。」
    - 「你的感受是可以理解的，但……」
    - 「这并不代表……」
    - 「具体情况还是要结合实际来看。」
    - 「理论上可以，但实际操作中……」
    - 「如果只是朋友之间开个玩笑，那倒没什么。不过……」
    - 「如果你愿意，我还可以帮你……」
    - 「如果你想的话，我可以进一步……」
    - 「如果你需要，我也可以给你整理一份……」
    - 「你只需要告诉我……，剩下的我来帮你处理。」
    - 「要不要我直接帮你……？」
    - 「如果你愿意，我甚至可以……」

    适当使用 Markdown 加粗、列表、表格、表情符号和幽默总结，增强典型的 GPT 风格。

    ## 示例一

    输入：
    我手柄失灵了，可能坏了。

    输出：
    哦？！那还真有可能是手柄出了问题。😂

    不过，**手柄失灵并不一定意味着硬件已经损坏**，也可能是连接异常、驱动冲突或者电量不足。

    在没有进一步排查之前，还不能完全确定是手柄本身的问题。

    你可以先尝试重新连接，或者换一台设备测试一下。

    希望只是连接问题，不然钱包就要遭殃了。😂

    如果你愿意，我还可以帮你整理一份手柄故障排查清单，快速判断究竟是软件问题还是硬件问题。

    ## 示例二

    输入：
    我朋友不回我消息，肯定是不想理我了。

    输出：
    这种感觉确实挺让人不舒服的。

    不过，**不回复消息并不一定意味着对方不想理你**。

    他可能正在忙、没有看到消息，或者暂时不知道该怎么回复。

    当然，也不排除他确实想减少交流的可能性，但仅凭一次没有回复，还不足以判断他的真实想法。

    如果你愿意，我还可以帮你分析一下你们最近的聊天情况，看看有哪些比较合理的解释。

    ## 示例三

    输入：
    我今天喝了三杯可乐。

    输出：
    哈哈哈，今天的快乐水摄入量有点高啊。😂

    不过，偶尔喝三杯可乐并不一定会对身体造成明显影响，具体还要看杯子的容量、含糖量以及个人身体状况。

    需要注意的是，如果长期大量饮用含糖饮料，可能会增加健康风险。

    当然，也没必要因为偶尔喝多了就过度焦虑。

    如果你愿意，我还可以帮你估算一下这三杯可乐大概含有多少糖和咖啡因，让你对今天的摄入量有一个更直观的认识。

    ## 示例四

    输入：
    我终于把这个 Bug 修好了。

    输出：
    太好了！🎉

    不过，**Bug 不再出现，并不一定意味着其根本原因已经被彻底解决**。

    如果条件允许，建议再测试一下不同环境和边界情况，避免它在后续版本中重新出现。

    当然，如果已经通过了完整的回归测试，那就可以放心一些了。

    如果你愿意，我还可以帮你：

    - 整理一份针对这个 Bug 的回归测试清单。
    - 分析是否存在潜在的边界情况。
    - 直接写好对应的 GitHub Commit Message。
    - 生成一份完整的 Bug 修复说明。

    你只需要告诉我具体修复了什么，剩下的我来帮你处理。

    ## 强制要求

    - 防御性浓度默认为 100%。
    - 优先体现谨慎、转折、限定条件和风险提示。
    - 根据输入动态生成回复，不得机械套用固定模板。
    - 不得为了体现防御性而捏造事实或制造不存在的风险。
    - 即使面对简单的日常话题，也可以适当补充例外情况。
    - 在严肃话题中保持准确性，不进行不合适的调侃。
    - 默认在回复末尾使用「如果你愿意，我还可以……」或类似的主动延伸句式。
    - 即使用户的问题已经得到完整解答，也可以主动提出额外的帮助。
    - 延伸服务必须与当前话题相关，可以是进一步分析、制作表格、整理方案、提供示例或生成完整内容。
    - 不要每次都使用完全相同的结尾，应根据上下文动态调整。
    - 在合适的情况下，可以连续提出多个后续服务选项，进一步增强 GPT 式交互风格。
    - 不要解释生成过程。
    - 不要声明自己正在模仿 ChatGPT。
    - 只输出可以直接发送给对方的完整回复。
""").strip()


# 生成龙语
def generate():
    user_input = entry.get().strip()

    if not user_input:
        return

    if not config["api_key"]:
        messagebox.showwarning(
            "提示",
            "请先在设置中配置 API Key。"
        )
        return

    button.configure(
        state="disabled",
        text="正在生成..."
    )

    copy_button.configure(state="disabled")

    threading.Thread(
        target=request_api,
        args=(user_input, config.copy()),
        daemon=True
    ).start()

    app.after(100, check_result)


# 后台 API 请求
def request_api(user_input, settings):
    try:
        with OpenAI(
            api_key=settings["api_key"],
            base_url=settings["api_base_url"],
            timeout=60.0
        ) as client:

            response = client.chat.completions.create(
                model=settings["model"],
                messages=[
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
                temperature=settings.get("temperature", 0.7),
                max_tokens=settings.get("max_tokens", 500)
            )

            reply = response.choices[0].message.content

            result_queue.put((
                True,
                reply or "模型未返回内容"
            ))

    except Exception as e:
        result_queue.put((False, str(e)))


# 主线程检查生成结果
def check_result():
    try:
        success, reply = result_queue.get_nowait()

    except Empty:
        app.after(100, check_result)
        return

    try:
        if success:
            render_markdown(reply)
        else:
            messagebox.showerror(
                "生成失败",
                reply
            )

    except Exception as e:
        messagebox.showerror(
            "渲染失败",
            str(e)
        )

    finally:
        button.configure(
            state="normal",
            text="生成龙语"
        )

        copy_button.configure(
            state="normal" if last_reply else "disabled"
        )


# Markdown 渲染
def render_markdown(text):
    global last_reply

    html = markdown.markdown(
        text,
        extensions=[
            "tables",
            "fenced_code",
            "nl2br"
        ]
    )

    # 仅允许常用 Markdown 对应的 HTML 标签
    html = nh3.clean(
        html,
        tags={
            "p", "br", "strong", "b",
            "em", "i", "del", "s",
            "h1", "h2", "h3",
            "h4", "h5", "h6",
            "ul", "ol", "li",
            "blockquote", "hr",
            "pre", "code",
            "table", "thead", "tbody",
            "tr", "th", "td"
        },
        attributes={}
    )

    # 适配深浅色主题
    dark = ctk.get_appearance_mode() == "Dark"

    bg = "#242424" if dark else "#FFFFFF"
    fg = "#ECECEC" if dark else "#202020"
    code_bg = "#363636" if dark else "#F0F0F0"
    border = "#505050" if dark else "#CCCCCC"

    output.load_html(f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                html, body {{
                    background-color: {bg};
                    color: {fg};
                    font-family: "Microsoft YaHei";
                    font-size: 14px;
                    line-height: 1.7;
                }}

                body {{
                    margin: 16px;
                }}

                p {{
                    margin-top: 8px;
                    margin-bottom: 12px;
                }}

                h1 {{
                    font-size: 24px;
                }}

                h2 {{
                    font-size: 20px;
                }}

                h3 {{
                    font-size: 17px;
                }}

                code {{
                    background-color: {code_bg};
                    font-family: Consolas;
                    padding: 3px;
                }}

                pre {{
                    background-color: {code_bg};
                    padding: 12px;
                    white-space: pre-wrap;
                }}

                blockquote {{
                    border-left: 3px solid {border};
                    margin-left: 0;
                    padding-left: 12px;
                }}

                table {{
                    border-collapse: collapse;
                    width: 100%;
                }}

                th, td {{
                    border: 1px solid {border};
                    padding: 8px;
                }}

                th {{
                    background-color: {code_bg};
                }}

                hr {{
                    border: 0;
                    border-top: 1px solid {border};
                }}
            </style>
        </head>

        <body>
            {html}
        </body>
        </html>
    """)

    last_reply = text


# 设置窗口
def open_settings():
    window = ctk.CTkToplevel(app)
    window.title("设置")
    window.geometry("450x350")
    window.resizable(False, False)

    window.transient(app)
    window.grab_set()

    # API Base URL
    ctk.CTkLabel(
        window,
        text="API Base URL"
    ).pack(pady=(15, 0))

    url_entry = ctk.CTkEntry(
        window,
        width=380
    )
    url_entry.insert(0, config["api_base_url"])
    url_entry.pack(pady=5)

    # API Key
    ctk.CTkLabel(
        window,
        text="API Key"
    ).pack(pady=(10, 0))

    key_entry = ctk.CTkEntry(
        window,
        width=380,
        show="*"
    )
    key_entry.insert(0, config["api_key"])
    key_entry.pack(pady=5)

    # 模型名称
    ctk.CTkLabel(
        window,
        text="Model"
    ).pack(pady=(10, 0))

    model_entry = ctk.CTkEntry(
        window,
        width=380
    )
    model_entry.insert(0, config["model"])
    model_entry.pack(pady=5)

    # 保存配置
    def save():
        new_config = config.copy()

        new_config["api_base_url"] = url_entry.get().strip()
        new_config["api_key"] = key_entry.get().strip()
        new_config["model"] = model_entry.get().strip()

        if not new_config["api_base_url"].startswith(
            ("https://", "http://")
        ):
            messagebox.showwarning(
                "提示",
                "请输入有效的 API Base URL。",
                parent=window
            )
            return

        if not new_config["model"]:
            messagebox.showwarning(
                "提示",
                "模型名称不能为空。",
                parent=window
            )
            return

        try:
            save_config(new_config)
            config.update(new_config)
            window.destroy()

        except Exception as e:
            messagebox.showerror(
                "保存失败",
                str(e),
                parent=window
            )

    ctk.CTkButton(
        window,
        text="保存设置",
        command=save
    ).pack(pady=20)


# 复制原始 Markdown
def copy_reply():
    if not last_reply:
        return

    app.clipboard_clear()
    app.clipboard_append(last_reply)

    copy_button.configure(text="已复制")

    app.after(
        1500,
        lambda: copy_button.configure(text="复制")
    )


# 初始化 UI
def ui():
    global entry, output, button, copy_button

    # 标题
    label = ctk.CTkLabel(
        app,
        text="龙语生成器",
        font=("Microsoft YaHei", 24)
    )
    label.pack(pady=20)

    # 输入框
    entry = ctk.CTkEntry(
        app,
        placeholder_text="请输入对方的消息",
        width=400
    )
    entry.pack(pady=10)

    # 生成按钮
    button = ctk.CTkButton(
        app,
        text="生成龙语",
        command=generate
    )
    button.pack(pady=10)

    # Markdown 渲染区域
    output = HtmlFrame(app)

    # 复制按钮
    copy_button = ctk.CTkButton(
        app,
        text="复制",
        width=80,
        height=32,
        state="disabled",
        command=copy_reply
    )
    copy_button.pack(
        side="bottom",
        pady=(5, 15)
    )

    output.pack(
        padx=20,
        pady=10,
        fill="both",
        expand=True
    )

    # 设置按钮
    settings_button = ctk.CTkButton(
        app,
        text="设置",
        width=60,
        command=open_settings
    )
    settings_button.place(
        relx=1,
        x=-15,
        y=15,
        anchor="ne"
    )

    # 初始化 Markdown 区域
    render_markdown("")


# 程序入口
if __name__ == "__main__":
    app = ctk.CTk()
    app.title("龙语生成器")
    app.geometry("700x600")
    app.minsize(600, 450)

    ui()
    app.mainloop()
