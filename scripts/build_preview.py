#!/usr/bin/env python3
"""Render README.md into a GitHub-accurate local preview HTML (Light & Dark toggle, 896px GitHub width)."""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
PREVIEW_HTML = ROOT / "preview.html"


def md_to_html(md: str) -> str:
    # Minimal faithful converter tailored for this README (preserves raw HTML blocks + headings + tables + links)
    lines = md.splitlines()
    out = []
    in_table = False
    table_rows = []

    def flush_table():
        nonlocal in_table, table_rows
        if not in_table:
            return
        html = ["<table><thead>"]
        for idx, row in enumerate(table_rows):
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if idx == 1 and all(set(c) <= set("-: ") for c in cells):
                continue
            tag = "th" if idx == 0 else "td"
            if idx == 2:
                html.append("</thead><tbody>")
            rendered = [inline_md(c) for c in cells]
            html.append("<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in rendered) + "</tr>")
        html.append("</tbody></table>")
        out.append("\n".join(html))
        in_table = False
        table_rows = []

    def inline_md(s: str) -> str:
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
        return s

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            in_table = True
            table_rows.append(stripped)
            continue
        else:
            flush_table()

        if not stripped:
            out.append("")
        elif stripped.startswith("## "):
            out.append(f"<h2>{inline_md(stripped[3:])}</h2>")
        elif stripped.startswith(("<table", "</table", "<tr", "</tr", "<td", "</td", "<details", "</details", "<summary", "</summary")):
            out.append(inline_md(line))
        elif stripped.startswith(("<a id=", "<br")):
            out.append(inline_md(line))
        else:
            out.append(f"<p>{inline_md(line)}</p>")
    flush_table()
    return "\n".join(out)


def main() -> None:
    body = md_to_html(README.read_text(encoding="utf-8"))
    html = f"""<!doctype html>
<html lang="zh-CN" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>dawsondx / README.md — GitHub Profile Preview</title>
  <style>
    :root {{
      --bg: #ffffff;
      --canvas: #ffffff;
      --border: #d1d9e0;
      --fg: #1f2328;
      --muted: #59636e;
      --link: #0969da;
      --code-bg: rgba(175, 184, 193, 0.2);
      --th-bg: #f6f8fa;
    }}
    [data-theme="dark"] {{
      --bg: #0d1117;
      --canvas: #0d1117;
      --border: #30363d;
      --fg: #e6edf3;
      --muted: #8b949e;
      --link: #4493f8;
      --code-bg: rgba(110, 118, 129, 0.4);
      --th-bg: #161b22;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 28px 20px 80px;
      background: var(--bg);
      color: var(--fg);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", "PingFang SC", "Microsoft YaHei", sans-serif;
      font-size: 14px;
      line-height: 1.65;
    }}
    .toolbar {{
      max-width: 896px;
      margin: 0 auto 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 12px;
      color: var(--muted);
    }}
    .toolbar button {{
      padding: 6px 12px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--th-bg);
      color: var(--fg);
      cursor: pointer;
      font-size: 12px;
      font-weight: 600;
    }}
    .gh-card {{
      max-width: 896px;
      margin: 0 auto;
      background: var(--canvas);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 24px 28px 32px;
    }}
    .gh-crumb {{
      font-size: 12px;
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      color: var(--muted);
      margin-bottom: 14px;
    }}
    h2 {{
      font-size: 20px;
      font-weight: 600;
      padding-bottom: 6px;
      margin: 18px 0 14px;
      border-bottom: 1px solid var(--border);
    }}
    p {{ margin: 12px 0; }}
    img {{ max-width: 100%; height: auto; vertical-align: middle; }}
    a {{ color: var(--link); text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
    code {{
      padding: 2px 5px;
      border-radius: 4px;
      background: var(--code-bg);
      font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
      font-size: 12.5px;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 14px 0;
    }}
    th, td {{
      border: 1px solid var(--border);
      padding: 10px 14px;
    }}
    th {{ background: var(--th-bg); text-align: left; }}
    details {{
      margin: 16px 0;
      padding: 10px 14px;
      border: 1px solid var(--border);
      border-radius: 6px;
    }}
    summary {{ cursor: pointer; }}
    sub {{ color: var(--muted); font-size: 12px; }}
  </style>
</head>
<body>
  <div class="toolbar">
    <span>GitHub Profile Content Width Preview (896px)</span>
    <div>
      <button onclick="document.documentElement.dataset.theme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'">Toggle Light / Dark</button>
    </div>
  </div>
  <div class="gh-card">
    <div class="gh-crumb">dawsondx / README.md</div>
    <article class="markdown-body">
{body}
    </article>
  </div>
</body>
</html>
"""
    PREVIEW_HTML.write_text(html, encoding="utf-8")
    print("Wrote", PREVIEW_HTML)


if __name__ == "__main__":
    main()
