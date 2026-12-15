"""将 query_by_sql 返回的 schemas 和 data 转换为 Markdown 表格。"""

import json
import sys
from html import escape
from pathlib import Path

INLINE_LIMIT = 20


def cell(value):
    if value is None:
        return ""
    text = json.dumps(value, ensure_ascii=False) if not isinstance(value, str) else value
    text = escape(text, quote=False).replace("\\", "\\\\").replace("|", "\\|")
    return text.replace("\r\n", "\n").replace("\r", "\n").replace("\n", "<br>")


def row(values):
    return "| " + " | ".join(cell(value) for value in values) + " |"


def render(result):
    if not result["data"]:
        return "暂无数据\n"
    columns = [column["name"] for column in result["schemas"]]
    lines = [row(columns), row(["---"] * len(columns))]
    lines.extend(row(values) for values in result["data"])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    source = Path(sys.argv[1])
    result = json.loads(source.read_text(encoding="utf-8-sig"), parse_float=str)
    output = Path(sys.argv[2]) if len(sys.argv) > 2 else source.with_suffix(".md")
    output.parent.mkdir(parents=True, exist_ok=True)
    markdown = render(result)
    output.write_text(markdown, encoding="utf-8")

    count = len(result["data"])
    print(f"本次返回 {count} 行。")
    if count > INLINE_LIMIT:
        print(output.resolve())
    else:
        print()
        print(markdown, end="")
