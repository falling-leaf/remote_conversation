#!/usr/bin/env python3
"""将 data/ 目录下的对话 JSON 生成 MkDocs 页面（docs/index.md）。

数据格式约定：data/ 下每个 *.json 文件为一段会话，结构如下：

{
  "title": "会话标题",                       # 可选，缺省用文件名（去扩展名）
  "created_at": "2026-11-27 13:00",          # 可选，缺省取第一条消息的时间
  "messages": [                              # 必填
    {
      "speaker": "user",                     # "user" 右侧气泡，其余值均渲染为左侧
      "name": "张三",                         # 可选，显示名，缺省 "用户"/"助手"
      "text": "语句内容",                     # 必填，支持多行（\n 换行）
      "time": "2026-11-27 13:00:05"          # 可选，消息时间戳
    }
  ]
}

运行：python generate.py
"""

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
INDEX = DOCS_DIR / "index.md"

SLUG_RE = re.compile(r"[^0-9A-Za-z\u4e00-\u9fff]+")


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fmt_text(s) -> str:
    """转义 HTML 并把换行转为 <br>。"""
    return esc(s).replace("\r\n", "\n").replace("\n", "<br>")


def slugify(s: str) -> str:
    return SLUG_RE.sub("-", str(s)).strip("-") or "conv"


def load_conversations() -> list:
    convs = []
    for path in sorted(DATA_DIR.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            print(f"[warn] 跳过无法解析的数据文件: {path.name} ({exc})", file=sys.stderr)
            continue
        messages = data.get("messages") or []
        if not messages:
            print(f"[warn] 跳过没有消息的数据文件: {path.name}", file=sys.stderr)
            continue
        title = str(data.get("title") or path.stem)
        created_at = (
            data.get("created_at")
            or messages[0].get("time")
            or ""
        )
        convs.append(
            {
                "anchor": "conv-" + slugify(path.stem),
                "title": title,
                "created_at": str(created_at),
                "messages": messages,
                "last_time": str(messages[-1].get("time") or ""),
            }
        )
    # 按会话开始时间倒序（时间字符串为 ISO 风格，可直接字典序比较；空值排最后）
    convs.sort(key=lambda c: c["created_at"], reverse=True)
    return convs


def render_card(c: dict) -> str:
    last_msg = c["messages"][-1]
    preview = str(last_msg.get("text") or "").replace("\n", " ").strip()
    if len(preview) > 60:
        preview = preview[:60] + "…"
    n = len(c["messages"])
    meta = " · ".join(x for x in (c["created_at"], f"{n} 条消息") if x)
    return (
        f'<a class="conv-card" href="#{c["anchor"]}">'
        f'<span class="conv-card-title">{esc(c["title"])}</span>'
        f'<span class="conv-card-meta">{esc(meta)}</span>'
        f'<span class="conv-card-preview">{esc(preview)}</span>'
        f"</a>"
    )


def render_message(m: dict) -> str:
    side = "user" if str(m.get("speaker", "")).lower() == "user" else "assistant"
    name = m.get("name") or ("用户" if side == "user" else "助手")
    text = fmt_text(m.get("text", ""))
    time_html = (
        f'<span class="chat-time">{esc(m.get("time", ""))}</span>'
        if m.get("time")
        else ""
    )
    return (
        f'<div class="chat-msg {side}">'
        f'<div class="chat-avatar" title="{esc(name)}">{esc(str(name)[:1])}</div>'
        f'<div class="chat-body">'
        f'<div class="chat-name">{esc(name)}</div>'
        f'<div class="chat-bubble">{text}</div>'
        f"{time_html}"
        f"</div>"
        f"</div>"
    )


def render_conversation(c: dict) -> str:
    meta_bits = []
    if c["created_at"]:
        meta_bits.append(f'<span class="conv-meta-item">{esc(c["created_at"])}</span>')
    if c["last_time"]:
        meta_bits.append(f'<span class="conv-meta-item">至 {esc(c["last_time"])}</span>')
    meta_bits.append(f'<span class="conv-meta-item">{len(c["messages"])} 条消息</span>')
    messages = "".join(render_message(m) for m in c["messages"])
    # attr_list 语法给标题挂锚点，供首页卡片跳转；注意 HTML 块内不能出现空行
    return (
        f'## {esc(c["title"])} {{: #{c["anchor"]} }}\n'
        f'<div class="conv-meta">{"".join(meta_bits)}</div>\n'
        f'<div class="chat-container">{messages}</div>\n'
    )


def main() -> int:
    if not DATA_DIR.is_dir():
        print(f"[error] 数据目录不存在: {DATA_DIR}", file=sys.stderr)
        return 1
    convs = load_conversations()

    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    parts = ["# 对话记录\n"]
    if convs:
        cards = "".join(render_card(c) for c in convs)
        parts.append(f'共 {len(convs)} 段会话。\n')
        parts.append(f'<div class="conv-list">{cards}</div>\n')
        parts.append("---\n")
        parts.extend(render_conversation(c) for c in convs)
    else:
        parts.append("暂无会话记录。将对话 JSON 文件放入 `data/` 目录后重新生成。\n")
    INDEX.write_text("\n".join(parts), encoding="utf-8")
    print(f"[ok] 已生成 {INDEX}（{len(convs)} 段会话）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
