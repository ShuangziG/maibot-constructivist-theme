"""官方风格让位层：把主题 CSS 包进「现代风格专属」选择器。

dashboard 的界面风格写在 html[data-dashboard-style]（取值 modern /
future-retro / millennium）。用户选千禧 / 未来复古时，本主题整体让位 ——
所有规则失效，界面 100% 官方原样；切回现代即时恢复，无需重启
（纯 CSS 选择器门控，不摘注入）。

实现：逐条规则给选择器加前缀
html:not([data-dashboard-style='millennium']):not([data-dashboard-style='future-retro'])。
- html / :root 开头的选择器：把门控拼在 html 复合选择器上；
- 其他选择器：前置门控 + 空格（后代关系）；
- @media / @supports 等条件块：递归处理内部规则，条件本身不动；
- @keyframes / @font-face：整体跳过。

边界与 endfield-theme 的实现一致（正则解析 CSS 是刻意选择，不引第三方解析器）。
"""

from __future__ import annotations

import re

GATE = ":not([data-dashboard-style='millennium']):not([data-dashboard-style='future-retro'])"

_CONDITIONAL = re.compile(r"^@(media|supports|container|layer)\b", re.I)
_SKIP = re.compile(r"^@(keyframes|-webkit-keyframes|font-face|property|charset|import)\b", re.I)
_LEADING_COMMENT = re.compile(r"^(?:\s*/\*.*?\*/\s*)+", re.S)


def _gate_selector(sel: str) -> str:
    """给单个选择器加门控。html/:root 开头拼在根复合选择器上，其余前置。"""
    sel = sel.strip()
    if not sel:
        return sel
    m = re.match(r"^(html|:root)((?:\.[\w-]+|\[[^\]]*\]|:[\w-]+(?:\([^)]*\))?)*)", sel)
    if m:
        root, tail = m.group(1), m.group(2)
        rest = sel[m.end():]
        return f"{root}{tail}{GATE}{rest}"
    return f"html{GATE} {sel}"


def _gate_selector_list(sel_list: str) -> str:
    """逗号分隔的选择器列表逐条门控。"""
    return ",\n".join(_gate_selector(s) for s in sel_list.split(","))


def gate_css(css: str) -> str:
    """把整份 CSS 的每条规则门控到「非千禧 / 非未来复古」。"""
    out: list[str] = []
    i, n = 0, len(css)
    while i < n:
        if css.startswith("/*", i):
            end = css.find("*/", i + 2)
            end = n if end < 0 else end + 2
            out.append(css[i:end])
            i = end
            continue
        brace = css.find("{", i)
        if brace < 0:
            out.append(css[i:])
            break
        head = css[i:brace]
        head_code = _LEADING_COMMENT.sub("", head).strip()
        depth, j = 1, brace + 1
        while j < n and depth:
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
            j += 1
        body = css[brace + 1:j - 1]
        if _SKIP.match(head_code):
            out.append(head + "{" + body + "}")
        elif _CONDITIONAL.match(head_code):
            out.append(head + "{" + gate_css(body) + "}")
        elif head_code.startswith("@"):
            out.append(head + "{" + body + "}")
        else:
            m = re.search(r"([^{}]*)$", head)
            sel_part = m.group(1) if m else head
            prefix = head[:len(head) - len(sel_part)]
            cm = None
            for cm in re.finditer(r"/\*.*?\*/", sel_part, re.S):
                pass
            if cm:
                sel = sel_part[cm.end():]
                out.append(prefix + sel_part[:cm.end()] + _gate_selector_list(sel) + "{" + body + "}")
            else:
                out.append(prefix + _gate_selector_list(sel_part) + "{" + body + "}")
        i = j
    return "".join(out)


def gate_preamble(preamble: str) -> str:
    """preamble 只有 html{...} 与 html.dark{...} 两块，逐块门控。"""
    return gate_css(preamble)
