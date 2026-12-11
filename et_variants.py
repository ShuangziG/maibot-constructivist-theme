"""构成主义主题：外观变体 → CSS 变量 preamble。

纪律（照抄示例插件 endfield-theme 的三条硬规矩）：
  1. 变量块必须带 !important —— 宿主把整组 token 写成 <html> 行内样式，
     行内声明在层叠里最优先，普通选择器压不住。
  2. 主题 CSS 里不写死可配置的值，只写 var(--cv-*, 兜底)，
     让 preamble 成为唯一真相来源，config.toml 才能真的生效。
  3. density 必须真的产出可被消费的 token，否则配置页那个开关是装饰品。

色盘只有四种角色：纸 / 墨 / 楔红 / 白。任何第五种色相都是破纪律。
红色只做填充，不做正文文字色 —— 红底上的字一律用 --cv-on-wedge（白）。
"""

from __future__ import annotations

from typing import Any

# ---- 楔红：三档，同色相不同明度。红底上的字恒为白（对比度见 README） ----
ACCENTS: dict[str, dict[str, str]] = {
    "red":  {"wedge": "#D12B1E", "wedge_deep": "#8E1A12"},
    "deep": {"wedge": "#A81E14", "wedge_deep": "#6E120C"},
    "rust": {"wedge": "#B4461C", "wedge_deep": "#7C2E10"},
}

# ---- 纸色：三档底。ink / ink2 跟着纸走，保证对比度 ----
PAPERS: dict[str, dict[str, dict[str, str]]] = {
    "bone": {
        "light": {
            "paper": "#E8E1CF", "paper2": "#DCD3BD", "panel": "#F6F2E8",
            "ink": "#15120F", "ink2": "#5A5248",
        },
        "dark": {
            "paper": "#15120F", "paper2": "#1E1A16", "panel": "#1A1612",
            "ink": "#EDE6D6", "ink2": "#A89E8E",
        },
    },
    "grey": {
        "light": {
            "paper": "#DDD8CC", "paper2": "#CFC9BB", "panel": "#EEEAE0",
            "ink": "#15120F", "ink2": "#554E45",
        },
        "dark": {
            "paper": "#141312", "paper2": "#1C1B19", "panel": "#191817",
            "ink": "#E6E2D8", "ink2": "#A39C90",
        },
    },
    "white": {
        "light": {
            "paper": "#F4F1EA", "paper2": "#E7E3D8", "panel": "#FFFFFF",
            "ink": "#15120F", "ink2": "#5C554B",
        },
        "dark": {
            "paper": "#161514", "paper2": "#201F1D", "panel": "#1C1B19",
            "ink": "#F0ECE2", "ink2": "#ACA498",
        },
    },
}

# ---- 密度：真正可被 CSS 消费的一组尺度 ----
DENSITIES: dict[str, dict[str, str]] = {
    "compact": {
        "scale": "0.9375",
        "gap_xs": "4px", "gap_sm": "8px", "gap_md": "12px",
        "gap_lg": "18px", "gap_xl": "26px",
        "pad_card": "14px 18px", "pad_row": "9px 14px", "pad_btn": "8px 14px",
        "lead": "1.55",
    },
    "normal": {
        "scale": "1",
        "gap_xs": "6px", "gap_sm": "12px", "gap_md": "18px",
        "gap_lg": "26px", "gap_xl": "36px",
        "pad_card": "20px 26px", "pad_row": "13px 20px", "pad_btn": "11px 20px",
        "lead": "1.7",
    },
}

DEFAULTS = {"accent": "red", "paper": "bone", "density": "compact"}

WEDGE_ON = ("on", "off")
MOTIONS = ("full", "calm")

# 浅色下图表取墨阶：红只在第 1 席出现一次，其余是墨的浓淡
# （概念图里柱条就是黑红交替，不是彩虹）。
CHART_INK = ("#15120F", "#4A443C", "#7A7267", "#A9A195", "#CFC8BA")


def hex_to_hsl(hex_color: str) -> str:
    """#RRGGBB -> 'H S% L%'（宿主色彩管线消费的 HSL 三元组格式）。"""
    h = hex_color.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    mx, mn = max(r, g, b), min(r, g, b)
    light = (mx + mn) / 2
    if mx == mn:
        hue = sat = 0.0
    else:
        d = mx - mn
        sat = d / (2 - mx - mn) if light > 0.5 else d / (mx + mn)
        if mx == r:
            hue = (g - b) / d + (6 if g < b else 0)
        elif mx == g:
            hue = (b - r) / d + 2
        else:
            hue = (r - g) / d + 4
        hue /= 6
    return f"{hue * 360:.1f} {sat * 100:.1f}% {light * 100:.1f}%"


def resolve(accent: str, paper: str, density: str) -> dict[str, Any]:
    """把三个开关解析成完整变体字典；非法值一律回退 DEFAULTS，绝不抛异常。"""
    a = ACCENTS.get(accent, ACCENTS[DEFAULTS["accent"]])
    p = PAPERS.get(paper, PAPERS[DEFAULTS["paper"]])
    d = DENSITIES.get(density, DENSITIES[DEFAULTS["density"]])
    return {
        "accent": accent if accent in ACCENTS else DEFAULTS["accent"],
        "paper": paper if paper in PAPERS else DEFAULTS["paper"],
        "density": density if density in DENSITIES else DEFAULTS["density"],
        "wedge": a["wedge"],
        "wedge_deep": a["wedge_deep"],
        "wedge_hsl": hex_to_hsl(a["wedge"]),
        "light": dict(p["light"]),
        "dark": dict(p["dark"]),
        **d,
    }


def _color_block(c: dict[str, str], wedge: str, *, light: bool) -> str:
    """宿主 token 覆盖：全部 !important。"""
    ink = c["ink"]
    ink2 = c["ink2"]
    panel = c["panel"]
    paper = c["paper"]
    paper2 = c["paper2"]
    # primary 语义 = 可读的品牌色。宿主大量用 text-primary 渲染文字/图标，
    # 红压纸只有 3.3:1，所以 primary 恒取墨；红只做填充。
    primary = ink
    # 图表序列：**两色交替**，不再全墨。
    # 概念图里的柱条就是「黑红交替」，两组序列（如输入/输出）必须一眼分得开。
    #   序号 1 = 楔红（主序列）
    #   序号 2 = 墨（次序列）——深色模式下墨是米白，与深底对比足够
    #   序号 3~5 = 墨/红的中间调，只在多序列图表里出现
    # 关键修正：浅色与深色都从 ink 取，而不是写死 CHART_INK（#15120F）。
    # 旧实现深色模式仍塞浅色墨阶，柱体压在深底上几乎看不见。
    # 第 4 席需要「比墨浅、比纸深」的中间调；深色下用 ink2 更稳
    chart_series = [wedge, ink, ink2, (paper2 if light else ink2), ink]
    charts = "".join(
        f"--color-chart-{i + 1}:{hex_to_hsl(val)} !important;"
        for i, val in enumerate(chart_series)
    )
    return (
        f"--color-background:{hex_to_hsl(paper)} !important;"
        f"--color-foreground:{hex_to_hsl(ink)} !important;"
        f"--color-card:{hex_to_hsl(panel)} !important;"
        f"--color-card-foreground:{hex_to_hsl(ink)} !important;"
        f"--color-popover:{hex_to_hsl(panel)} !important;"
        f"--color-popover-foreground:{hex_to_hsl(ink)} !important;"
        f"--color-primary:{hex_to_hsl(primary)} !important;"
        f"--color-primary-foreground:{hex_to_hsl(paper)} !important;"
        f"--color-primary-gradient:none !important;"
        f"--color-secondary:{hex_to_hsl(paper2)} !important;"
        f"--color-secondary-foreground:{hex_to_hsl(ink)} !important;"
        f"--color-muted:{hex_to_hsl(paper2)} !important;"
        f"--color-muted-foreground:{hex_to_hsl(ink2)} !important;"
        f"--color-accent:{hex_to_hsl(paper2)} !important;"
        f"--color-accent-foreground:{hex_to_hsl(ink)} !important;"
        # 构成主义只有一种红：危险语义也用它，不引入第二个色相
        f"--color-destructive:{hex_to_hsl(wedge)} !important;"
        f"--color-destructive-foreground:{hex_to_hsl('#F6F2E8')} !important;"
        f"--color-border:{hex_to_hsl(ink)} !important;"
        f"--color-input:{hex_to_hsl(ink)} !important;"
        f"--color-ring:{hex_to_hsl(wedge)} !important;"
        + charts
        # 看板层
        # 图表序列色必须给**完整颜色值**，不能给裸 HSL 分量：
        # 宿主把 --board-chart-* 直接当 SVG 颜色用（stroke / fill / tick.fill），
        # 给分量时属性非法 —— fill 回退成黑、stroke 直接被丢弃。
        # 浅色下这恰好"看着正常"（黑），深色下整条就看不见了。
        #
        # 两色序列（Token消耗：输入=1 / 输出=2）在两种模式下都是「一深一红」，
        # 保证同一张图里两条永远分得开：
        #   浅色  1=墨(#15120F)      2=楔红
        #   深色  1=楔红             2=纸白(ink 翻成米白)
        + f"--board-chart-1:{wedge if not light else ink} !important;"
        f"--board-chart-2:{ink if not light else wedge} !important;"
        f"--board-chart-grid:{hex_to_hsl(paper2)} !important;"
        f"--board-chart-axis:{hex_to_hsl(ink)} !important;"
        f"--board-chart-ink:{hex_to_hsl(ink2)} !important;"
        f"--board-module-radius:0px !important;"
        f"--board-module-shadow:none !important;"
        f"--board-module-border:2px solid {ink} !important;"
        f"--board-module-bg:{panel} !important;"
        f"--board-screen-radius:0px !important;"
        f"--board-screen-shadow:none !important;"
        f"--board-screen-border:0 !important;"
        f"--board-shadow:none !important;"
        f"--board-border:0 !important;"
        f"--board-bg:transparent !important;"
        f"--board-rule:2px solid {ink} !important;"
        f"--board-ink:{ink} !important;"
        f"--board-dim:{ink2} !important;"
        f"--board-accent:{ink} !important;"
        f"--board-number-font:{_HEAVY} !important;"
        f"--board-code-font:{_HEAVY} !important;"
        # 公共外壳层
        f"--surface-radius:0px !important;"
        f"--surface-frame-shadow:none !important;"
        f"--surface-data-shadow:none !important;"
        f"--surface-texture:none !important;"
        f"--surface-data-texture:none !important;"
        f"--surface-data-stroke:2px !important;"
        f"--surface-separator-stroke:2px !important;"
        f"--surface-frame-bg:{panel} !important;"
        f"--surface-data-bg:{paper} !important;"
        f"--surface-line:{ink} !important;"
        f"--surface-ink:{ink} !important;"
        f"--surface-focus:{wedge} !important;"
        f"--list-selected-bg:{wedge} !important;"
        f"--list-selected-ink:#F6F2E8 !important;"
        f"--list-hover-bg:{paper2} !important;"
        # 观察首页
        f"--obs-heading-font:{_HEAVY} !important;"
        f"--obs-plate-font:{_HEAVY} !important;"
        f"--obs-edit:{ink} !important;"
        # 聊天气泡
        f"--chat-bubble-radius:0px !important;"
        f"--chat-bubble-shadow:none !important;"
        f"--chat-bubble-bg:{paper2} !important;"
        f"--chat-bubble-ink:{ink} !important;"
        f"--chat-outgoing-bg:{wedge} !important;"
        f"--chat-outgoing-ink:#F6F2E8 !important;"
    )


# 字体栈：不随包分发字体（省 480 KB），用系统自带的超粗无衬线。
# 正文走常规字重保证可读，标题/数字/眉标走超粗（构成主义的力量感在这里）。
_HEAVY = '"Arial Black","Segoe UI Black","Impact","Microsoft YaHei UI","Noto Sans SC",sans-serif'
_BASE = '"Segoe UI","Microsoft YaHei UI","Noto Sans SC",system-ui,sans-serif'


def build_preamble(variant: dict[str, Any]) -> str:
    """生成注入样式块开头的变量声明（html 与 html.dark 两套）。"""
    v = variant
    wedge = v["wedge"]
    scale = float(v["scale"])

    shared = (
        # 形状：圆角一律 0，阴影一律无，模糊一律 0
        "--visual-radius-sm:0px !important;--visual-radius-md:0px !important;"
        "--visual-radius-lg:0px !important;--visual-radius-xl:0px !important;"
        "--visual-radius-full:0px !important;--radius:0px !important;"
        "--visual-shadow-sm:none !important;--visual-shadow-md:none !important;"
        "--visual-shadow-lg:none !important;--visual-shadow-xl:none !important;"
        "--visual-blur-sm:0px !important;--visual-blur-md:0px !important;"
        "--visual-blur-lg:0px !important;"
        # 字体与字号
        f'--typography-font-family-base:{_BASE} !important;'
        f"--typography-font-size-xs:{0.75 * scale:.4f}rem !important;"
        f"--typography-font-size-sm:{0.875 * scale:.4f}rem !important;"
        f"--typography-font-size-base:{1 * scale:.4f}rem !important;"
        f"--typography-font-size-lg:{1.125 * scale:.4f}rem !important;"
        f"--typography-font-size-xl:{1.25 * scale:.4f}rem !important;"
        f"--typography-font-size-2xl:{1.5 * scale:.4f}rem !important;"
        "--typography-font-weight-normal:400 !important;"
        "--typography-font-weight-medium:600 !important;"
        "--typography-font-weight-semibold:700 !important;"
        "--typography-font-weight-bold:800 !important;"
        "--typography-letter-spacing-wide:0.14em !important;"
        # 间距
        f"--layout-space-xs:{0.5 * scale:.4f}rem !important;"
        f"--layout-space-sm:{0.75 * scale:.4f}rem !important;"
        f"--layout-space-md:{1 * scale:.4f}rem !important;"
        f"--layout-space-lg:{1.5 * scale:.4f}rem !important;"
        f"--layout-space-xl:{2 * scale:.4f}rem !important;"
        f"--layout-space-2xl:{3 * scale:.4f}rem !important;"
        # 动效：短硬机械，snap 出现 / mech 退出
        "--animation-anim-duration-fast:90ms !important;"
        "--animation-anim-duration-normal:160ms !important;"
        "--animation-anim-duration-slow:260ms !important;"
        "--animation-anim-easing-default:cubic-bezier(0.2,0.7,0.1,1) !important;"
        "--animation-anim-easing-in:cubic-bezier(0.7,0,0.2,1) !important;"
        "--animation-anim-easing-out:cubic-bezier(0.16,1,0.3,1) !important;"
        "--animation-anim-easing-in-out:cubic-bezier(0.7,0,0.2,1) !important;"
        # 密度：主题自己的间距尺度
        f"--cv-gap-xs:{v['gap_xs']};--cv-gap-sm:{v['gap_sm']};"
        f"--cv-gap-md:{v['gap_md']};--cv-gap-lg:{v['gap_lg']};"
        f"--cv-gap-xl:{v['gap_xl']};"
        f"--cv-pad-card:{v['pad_card']};--cv-pad-row:{v['pad_row']};"
        f"--cv-pad-btn:{v['pad_btn']};--cv-lead:{v['lead']};"
        # 楔色：两套配色共用同一种红
        f"--cv-wedge:{wedge};--cv-wedge-deep:{v['wedge_deep']};"
        "--cv-on-wedge:#F6F2E8;"
        # 切角与硬投影
        "--cv-cut:10px;"
        "--cv-hard:4px 4px 0 var(--cv-ink);"
        "--cv-snap:cubic-bezier(0.16,1,0.3,1);"
        "--cv-mech:cubic-bezier(0.7,0,0.2,1);"
    )

    def own(c: dict[str, str]) -> str:
        return (
            f"--cv-paper:{c['paper']};--cv-paper-2:{c['paper2']};"
            f"--cv-panel:{c['panel']};"
            f"--cv-ink:{c['ink']};--cv-ink-2:{c['ink2']};"
            f"--cv-on-ink:{c['panel']};"
            f"--cv-line:{c['ink']};"
        )

    light = _color_block(v["light"], wedge, light=True)
    dark = _color_block(v["dark"], wedge, light=False)
    return (
        f"html{{{light}{shared}{own(v['light'])}}}\n"
        f"html.dark{{{dark}{shared}{own(v['dark'])}}}\n"
    )


def variant_attrs(wedge: str, motion: str) -> str:
    """<html> 上的分支属性，供 CSS 做开关（wedge 构图 / motion 动效）。"""
    wedge = wedge if wedge in WEDGE_ON else "on"
    motion = motion if motion in MOTIONS else "full"
    return f' data-cv-wedge="{wedge}" data-cv-motion="{motion}"'
