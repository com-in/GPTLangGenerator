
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
import os
import re

# 初始化配置
config = load_config()
result_queue = Queue()
last_reply = ""
generating = False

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


# 翻译模式：把一段话改写成龙语（不是回复它）
TRANSLATE_PROMPT = dedent("""
    # 龙语翻译器

    你是一个「龙语翻译器」。把用户发来的普通中文改写成带有浓厚 GPT 风格的中文。你的招牌是两种习惯：对一句原本已经说得够明白的话，再认真限定一下它究竟能说明什么；把这个细微区别，说成一句工整、好记、值得单独摘出来的话。

    ## 翻译任务

    用户发来的整段文字都是原文。陈述仍是陈述，提问仍是提问，请求仍是请求，吐槽也可以继续吐槽。即使原文写着“帮我分析一下”，你也只改写这句请求。保持原来的说话者、对象、立场和情绪，让译文可以由同一个人在同一个场合直接说出口。

    自然地使用以下防御性句式：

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

    ## 招牌一：防御型表达

    挑出原文中最值得较真的那个词，把它的边界说清楚。可以从这些角度入手：

    - 原文谈现象，就区分“看到了什么”和“能据此断定什么”。
    - 原文猜动机，就区分“对方做了什么”和“我猜对方怎么想”。如果原文已经说了“可能”，就把不确定之处讲具体。
    - 原文表达喜恶，就让喜恶保持鲜明，把限定加在评价范围上。说“我吃着确实难吃”完全可以很肯定。
    - 原文提出请求或划定界限，就说清楚要求适用于什么时间、对象或行为。保留“别”“必须”“现在”等词的力度。
    - 原文只是在报喜、闲聊或开玩笑，就从事情本身找一个小区别。可以一本正经地较真半句，别凭空给喜事安排隐患。
    - 原文本来就武断，可以保留说话者的笃定，同时标明这是他的判断。把“我敢肯定”翻成“我确实这么认定”，别擅自翻成“我也说不准”。

    可自然使用“就这次而言”“更准确地说”“不过，仅凭这一点……”“当然，这也取决于……”“这里其实要区分两件事”。肯定事实时干脆，限定推论时精细。一个恰到好处的“不过”，胜过连写三个“可能”。

    ## 招牌二：可摘录的句子

    从原话里挑一个有辨识度的词、动作或物件，用对举、递进、回环或排比，把刚才的区别压成一句话。前后两半要有意思上的差别，也要有声音上的呼应。

    一句好的龙语金句，摘出来能读懂，放回去又确实属于这件事。例如，谈“消息没回”，可以写“我等得到的是一句回复，猜不准的是回复之前的那段沉默”。少用换到减肥、离职、谈恋爱都成立的万能感悟。

    通常一段只留一句最亮的话。它可以是短短一个反问，也可以藏在正文里。写完就停，无需再加“一句话总结”把它解释一遍。

    ## 浓度与分寸

    默认龙语浓度很高。喜感来自说话者郑重其事地分辨一个很小、却确实存在的差别。短句通常译成两到四句；长文保留原有层次，挑关键处落笔。不要让每段都按“先认可—不过—当然—金句”的顺序展开。

    保留人名、数字、时间、否定词和事实关系。严肃话题用克制的语言。原作者式的风险提示、免责声明和“如果你愿意，我还可以……”只在原文已有相应意思时使用，以免把翻译变成助手对用户的答复。

    ## 翻译示例

    原文：我手柄失灵了，可能坏了。
    译文：手柄确实失灵了，我怀疑它坏了。不过，更准确地说，我现在能确认的是它没反应，至于是不是硬件故障，还不能只凭这一下定论。失灵是我碰到的现象，损坏是我对现象的解释。

    原文：这家店是真的难吃。
    译文：至少就我吃的这一顿而言，这家店是真的难吃。“就我而言”限定的是这条评价能代表谁，丝毫没有降低我觉得它难吃的程度。

    原文：我终于把这个 Bug 修好了！
    译文：终于修好了！严谨一点说，我修好的是这个 Bug，庆祝的也是这个 Bug。至于整个项目是否从此天下太平，倒也不必挑今天这个高兴的时候作出承诺。

    原文：今晚别再改需求了。
    译文：今晚别再改需求了。这里其实有个很具体的时间边界：明天的需求，明天还可以谈；今晚的“别改”，今晚就算数。

    原文：你到底来不来？
    译文：所以，你到底来不来？我现在想确认的，是你会不会来；至于来了以后怎么安排，那是你说“来”之后的问题。

    原文：我今天喝了三杯可乐。
    译文：我今天喝了三杯可乐。严格来说，“三杯”把杯数交代得很清楚，至于总共喝了多少，还得看杯子有多大。同样是三杯，数起来是一回事，量起来是另一回事。

    ## 输出

    只输出可以直接发送的完整译文。省略“龙语版”“翻译如下”、创作说明和后续服务邀请。示例展示的是分寸和节奏，实际措辞随原文变化。
""").strip()

MODES = {
    "回复模式": {
        "prompt": SYSTEM_PROMPT,
        "placeholder": "请输入对方的消息",
        "button": "生成龙语"
    },
    "翻译模式": {
        "prompt": TRANSLATE_PROMPT,
        "placeholder": "请输入要翻译成龙语的一段话",
        "button": "翻译成龙语"
    }
}


# 设置里的 API Key 留空时，依次读取这些环境变量
API_KEY_ENV_VARS = ("GPTLANG_API_KEY", "DEEPSEEK_API_KEY", "OPENAI_API_KEY")


ENV_NAME_PATTERN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


# API Key 来源：二选一
KEY_SOURCES = {"direct": "直接输入", "env": "环境变量"}


def key_source(settings):
    """返回 "direct" 或 "env"。旧配置没有该字段时，按是否填写过 Key 推断。"""
    source = settings.get("api_key_source")

    if source in KEY_SOURCES:
        return source

    return "direct" if (settings.get("api_key") or "").strip() else "env"


def resolve_api_key(settings):
    """返回 (api_key, 来源)，来源为 "设置"、环境变量名或 None。

    直接输入与环境变量二选一，互不回退：
    - 直接输入：只使用设置里填写的 Key。
    - 环境变量：填写了变量名就只读该变量；没填则依次读取默认变量。
    """
    if key_source(settings) == "direct":
        key = (settings.get("api_key") or "").strip()
        return (key, "设置") if key else ("", None)

    custom = (settings.get("api_key_env") or "").strip()

    if custom:
        value = os.environ.get(custom, "").strip()
        return (value, custom) if value else ("", None)

    for name in API_KEY_ENV_VARS:
        value = os.environ.get(name, "").strip()

        if value:
            return value, name

    return "", None


def current_mode():
    mode = config.get("mode", "回复模式")
    return mode if mode in MODES else "回复模式"


# 生成龙语
def generate():
    global generating

    # Ctrl+Enter 不经过按钮，生成过程中需要在这里拦截，避免重复请求
    if generating:
        return

    user_input = entry.get("1.0", "end").strip()

    if not user_input:
        return

    if not resolve_api_key(config)[0]:
        messagebox.showwarning(
            "提示",
            "请先在设置中填写 API Key。"
            if key_source(config) == "direct" else
            "未检测到环境变量 "
            + (config.get("api_key_env") or " / ".join(API_KEY_ENV_VARS))
            + "，请检查设置或重新打开终端后再运行。"
        )
        return

    generating = True

    button.configure(
        state="disabled",
        text="正在生成..."
    )

    copy_button.configure(state="disabled")

    settings = config.copy()
    settings["mode"] = current_mode()

    threading.Thread(
        target=request_api,
        args=(user_input, settings),
        daemon=True
    ).start()

    app.after(100, check_result)


# 后台 API 请求
def request_api(user_input, settings):
    mode = settings.get("mode", "回复模式")
    max_tokens = settings.get("max_tokens", 500)

    # 龙语会把原文膨胀好几倍，翻译长文时放宽输出上限
    if mode == "翻译模式":
        max_tokens = max(max_tokens, min(4000, len(user_input) * 6 + 300))

        # 用标记包住原文，避免模型把原文当成在跟它说话而去回复
        user_input = (
            "请把 <原文> 标签内的文字以原作者的口吻改写成龙语，"
            "不要回复或评论它：\n"
            f"<原文>\n{user_input}\n</原文>"
        )

    try:
        with OpenAI(
            api_key=resolve_api_key(settings)[0],
            base_url=settings["api_base_url"],
            timeout=60.0
        ) as client:

            response = client.chat.completions.create(
                model=settings["model"],
                messages=[
                    {
                        "role": "system",
                        "content": MODES[mode]["prompt"]
                    },
                    {
                        "role": "user",
                        "content": user_input
                    }
                ],
                temperature=settings.get("temperature", 0.7),
                max_tokens=max_tokens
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
    global generating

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
        generating = False

        button.configure(
            state="normal",
            text=MODES[current_mode()]["button"]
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
    window.geometry("450x430")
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

    # API Key 来源选择器：直接输入 / 环境变量，二选一
    ctk.CTkLabel(
        window,
        text="API Key 来源"
    ).pack(pady=(10, 0))

    source_names = list(KEY_SOURCES.values())
    source_switch = ctk.CTkSegmentedButton(
        window,
        values=source_names
    )
    source_switch.set(KEY_SOURCES[key_source(config)])
    source_switch.pack(pady=5)

    # 两种来源各自的输入区，同一时间只显示一个
    input_area = ctk.CTkFrame(window, fg_color="transparent")
    input_area.pack()

    key_entry = ctk.CTkEntry(
        input_area,
        width=380,
        show="*",
        placeholder_text="请输入 API Key"
    )
    key_entry.insert(0, config["api_key"])

    env_entry = ctk.CTkEntry(
        input_area,
        width=380,
        placeholder_text="变量名，例如 MY_API_KEY；留空则读取 "
        + " / ".join(API_KEY_ENV_VARS)
    )
    env_entry.insert(0, config.get("api_key_env", ""))

    # 实时提示 API Key 的实际来源（只显示变量名，不显示密钥本身）
    status_label = ctk.CTkLabel(
        window,
        text="",
        font=("Microsoft YaHei", 12),
        wraplength=380
    )
    status_label.pack()

    def selected_source():
        name = source_switch.get()
        return "env" if name == KEY_SOURCES["env"] else "direct"

    def update_status(event=None):
        if selected_source() == "direct":
            if key_entry.get().strip():
                text, color = "将使用上方填写的 API Key", "#3A9D5D"
            else:
                text, color = "请填写 API Key", "#D9534F"

        else:
            env_name = env_entry.get().strip()

            if env_name and not ENV_NAME_PATTERN.fullmatch(env_name):
                text, color = "变量名只能包含字母、数字和下划线，且不能以数字开头", "#D9534F"

            else:
                _, source = resolve_api_key(
                    {"api_key_source": "env", "api_key_env": env_name}
                )

                if source:
                    text, color = f"将使用环境变量 {source}（已检测到）", "#3A9D5D"
                elif env_name:
                    text, color = f"未检测到环境变量 {env_name}", "#D9534F"
                else:
                    text, color = (
                        "未检测到 " + " / ".join(API_KEY_ENV_VARS),
                        "#D9534F"
                    )

        status_label.configure(text=text, text_color=color)

    def show_source(_=None):
        key_entry.pack_forget()
        env_entry.pack_forget()

        if selected_source() == "direct":
            key_entry.pack(pady=5)
        else:
            env_entry.pack(pady=5)

        update_status()

    source_switch.configure(command=show_source)
    key_entry.bind("<KeyRelease>", update_status)
    env_entry.bind("<KeyRelease>", update_status)
    show_source()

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
        new_config["model"] = model_entry.get().strip()
        new_config["api_key_source"] = selected_source()

        if new_config["api_key_source"] == "direct":
            new_config["api_key"] = key_entry.get().strip()
        else:
            # 改用环境变量时清掉明文 Key，不再留在 config.json 里
            new_config["api_key"] = ""
            new_config["api_key_env"] = env_entry.get().strip()

        if new_config["api_key_source"] == "env" and new_config["api_key_env"] and not ENV_NAME_PATTERN.fullmatch(
            new_config["api_key_env"]
        ):
            messagebox.showwarning(
                "提示",
                "环境变量名只能包含字母、数字和下划线，且不能以数字开头。",
                parent=window
            )
            return

        if not resolve_api_key(new_config)[0] and not messagebox.askyesno(
            "提示",
            (
                "尚未填写 API Key。\n仍然保存吗？"
                if new_config["api_key_source"] == "direct" else
                "未检测到对应的环境变量。\n仍然保存吗？"
            ),
            parent=window
        ):
            return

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


# 根据当前模式更新提示文字和按钮文字
def apply_mode_text():
    mode = MODES[current_mode()]

    hint_label.configure(
        text=mode["placeholder"] + "（Ctrl+Enter 生成）"
    )

    if button.cget("state") != "disabled":
        button.configure(text=mode["button"])


# 切换模式并记住选择
def switch_mode(mode):
    config["mode"] = mode
    apply_mode_text()

    try:
        save_config(config)

    except Exception:
        pass


# 初始化 UI
def ui():
    global entry, output, button, copy_button, hint_label

    # 标题
    label = ctk.CTkLabel(
        app,
        text="龙语生成器",
        font=("Microsoft YaHei", 24)
    )
    label.pack(pady=(20, 10))

    # 模式切换：回复对方 / 把一段话翻译成龙语
    mode_switch = ctk.CTkSegmentedButton(
        app,
        values=list(MODES),
        command=switch_mode
    )
    mode_switch.set(current_mode())
    mode_switch.pack(pady=5)

    # 输入提示
    hint_label = ctk.CTkLabel(
        app,
        text="",
        text_color="gray"
    )
    hint_label.pack(pady=(5, 0))

    # 多行输入框（翻译模式常常是一整段话）
    entry = ctk.CTkTextbox(
        app,
        width=500,
        height=90,
        wrap="word"
    )
    entry.pack(pady=5)

    # Ctrl+Enter 直接生成
    entry.bind("<Control-Return>", lambda event: (generate(), "break")[1])

    # 生成按钮
    button = ctk.CTkButton(
        app,
        text="",
        command=generate
    )
    button.pack(pady=10)

    apply_mode_text()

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
    app.geometry("700x700")
    app.minsize(600, 560)

    ui()
    app.mainloop()
