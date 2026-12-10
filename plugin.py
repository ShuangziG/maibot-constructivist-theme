"""构成主义 WebUI 主题（CONSTRUCTIVIST）。

母题：埃尔·利西茨基《以红楔攻打白军》—— 米纸、炭黑、单一朱红、留白，
楔形对角切入，无圆角、无渐变、无阴影、无半透明。

注入方式与终末地主题同构（L2 注入式）：不改 dashboard 的 JS 构建产物、
不改资产文件名，只往 dist/index.html 注入一段受控样式块、一段脚本，
以及 <html> 上的三个分支属性。dashboard 升级后重新注入即可。

## 0.2.0：从「覆盖现代风格」改为「第四种可选风格」

0.1.x 用排除法门控（只要不是千禧/未来复古就套皮肤），现代风格下必然全量
覆盖，用户没得选。0.2.0 起改成白名单法：

- 全部样式挂在 `html[data-cv-theme='on']` 下，未选中时一条规则都不匹配；
- 注入的 `theme/cv-theme.js` 在「设置 → 外观 → 界面风格」卡片组里追加
  第四张卡（构成主义），选中态存 localStorage 键 `cv-theme.style-active`；
- 选中时把服务端 `webui_style` 切成 0（现代）当骨架，切走时自动让位。

宿主把界面风格硬编码成三档（RU={modern:0,"future-retro":1,millennium:2}），
没有给插件留注册接口，所以只能靠脚本 append 卡片 —— hyperos4-theme 同法。

五个外观开关在 WebUI 插件配置页调整，热更新即时重注入。
"""

import logging
import re
from pathlib import Path
from typing import Any, ClassVar

from maibot_sdk import MaiBotPlugin, PluginConfigBase
from maibot_sdk.types import CONFIG_RELOAD_SCOPE_SELF

try:
    from .et_config import SUPPORTED_CONFIG_VERSION, ConstructivistThemeConfig
    from .et_stylegate import gate_css, gate_preamble
    from .et_variants import build_preamble, resolve, variant_attrs
except ImportError:  # 平铺加载兜底（真机 Runner 是包式加载）
    from et_config import SUPPORTED_CONFIG_VERSION, ConstructivistThemeConfig
    from et_stylegate import gate_css, gate_preamble
    from et_variants import build_preamble, resolve, variant_attrs

# 配置版本锚点：与 et_config.SUPPORTED_CONFIG_VERSION / _manifest.json 同步。
# 运行时自检配置模型确实携带该字段（Runner 硬性要求）。
EXPECTED_CONFIG_VERSION = SUPPORTED_CONFIG_VERSION
_PLUGIN_DEFAULTS = ConstructivistThemeConfig().model_dump()["plugin"]
assert _PLUGIN_DEFAULTS["config_version"] == EXPECTED_CONFIG_VERSION, \
    "plugin.config_version 与插件版本不同步"

logger = logging.getLogger(__name__)

STYLE_ID = "constructivist-theme-style"
SCRIPT_ID = "constructivist-theme-script"
STYLE_RE = re.compile(rf"\n?<style id=\"{STYLE_ID}\"[^>]*>.*?</style>", re.S)
SCRIPT_RE = re.compile(rf"\n?<script id=\"{SCRIPT_ID}\"[^>]*>.*?</script>", re.S)
# <html> 上的分支属性，卸载/停用时逐个摘除。
# data-cv-theme 是 0.2.0 的选中标记，旧版可能残留 data-cv-wedge/motion，一并清理。
HTML_ATTR_RE = re.compile(r"\s+data-cv-(?:theme|wedge|motion)=\"[^\"]*\"")
HTML_TAG_RE = re.compile(r"<html\b[^>]*>", re.I)

ASSET_DIR = Path(__file__).parent / "theme"
CSS_PARTS_DIR = ASSET_DIR / "parts"
SCRIPT_FILE = ASSET_DIR / "cv-theme.js"


def load_theme_css() -> str:
    """按文件名顺序拼接 theme/parts/*.css。

    拆成 00-shell / 10-controls / 15-chamfer / 20-board / 30-type / 40-construct
    六节，拼接结果就是完整的主题样式表。
    """
    return "".join(p.read_text(encoding="utf-8") for p in sorted(CSS_PARTS_DIR.glob("*.css")))


def load_theme_js() -> str:
    """读取插卡脚本。缺失时返回空串，主题退化为「只能在配置页开关」。"""
    if not SCRIPT_FILE.is_file():
        logger.warning("[constructivist-theme] 找不到 %s，跳过脚本注入", SCRIPT_FILE)
        return ""
    return SCRIPT_FILE.read_text(encoding="utf-8")


class ConstructivistThemePlugin(MaiBotPlugin):
    """管理 index.html 里的构成主义样式块、脚本与分支属性。"""

    config_model: ClassVar[type[PluginConfigBase] | None] = ConstructivistThemeConfig

    async def on_load(self) -> None:
        self._apply()

    async def on_unload(self) -> None:
        removed = self._remove()
        self.ctx.logger.info("[constructivist-theme] 卸载完成，移除注入=%s；请刷新 WebUI", removed)

    async def on_config_update(self, scope: str, config_data: dict[str, Any], version: str) -> None:
        del config_data, version
        if scope == CONFIG_RELOAD_SCOPE_SELF:
            self._apply()

    # ------------------------------------------------------------------ 内部

    def _dist_index(self) -> Path:
        from maibot_dashboard import get_dist_path

        return Path(get_dist_path()).resolve() / "index.html"

    def _variant(self) -> dict:
        ap = self.config.appearance
        return resolve(ap.accent, ap.paper, ap.density)

    def _build_style(self, variant: dict, wedge: str, motion: str) -> str:
        """样式块 = 变量 preamble + 主题样式表，全部经「已选中」门控。"""
        css = load_theme_css()
        if wedge == "off":
            # 关掉红楔构图：把构成元素压平
            css += (
                "\nhtml[data-cv-wedge='off'] [data-observation-shell='true']::before,"
                "html[data-cv-wedge='off'] [data-observation-shell='true']::after{"
                "display:none!important}\n"
            )
        if motion == "calm":
            css += (
                "\nhtml[data-cv-motion='calm'] *,"
                "html[data-cv-motion='calm'] *::before,"
                "html[data-cv-motion='calm'] *::after{"
                "transition:none!important;animation:none!important}\n"
            )
        return gate_preamble(build_preamble(variant)) + "\n" + gate_css(css)

    @staticmethod
    def _strip_injections(html: str) -> str:
        """摘掉本插件的全部注入：style 块 + script 块 + html 分支属性。"""
        html = STYLE_RE.sub("", html)
        html = SCRIPT_RE.sub("", html)
        m = HTML_TAG_RE.search(html)
        if m:
            tag = HTML_ATTR_RE.sub("", m.group(0))
            html = html[:m.start()] + tag + html[m.end():]
        return html

    @staticmethod
    def _set_html_attrs(html: str, attrs: str) -> str:
        """把分支属性写进 <html> 标签（先摘旧值再写新值）。"""
        m = HTML_TAG_RE.search(html)
        if not m:
            return html
        tag = HTML_ATTR_RE.sub("", m.group(0))
        tag = tag[:-1] + attrs + ">"
        return html[:m.start()] + tag + html[m.end():]

    def _apply(self) -> None:
        try:
            index = self._dist_index()
        except Exception as exc:
            self.ctx.logger.warning("[constructivist-theme] 无法定位 dashboard dist：%s", exc)
            return
        if not index.is_file():
            self.ctx.logger.warning("[constructivist-theme] 找不到 dashboard 的 index.html：%s", index)
            return

        html = index.read_text(encoding="utf-8")
        html_without = self._strip_injections(html)

        if not self.config.plugin.enabled:
            if html_without != html:
                index.write_text(html_without, encoding="utf-8")
                self.ctx.logger.info("[constructivist-theme] 插件已停用，注入内容已移除")
            return

        if "</head>" not in html_without:
            self.ctx.logger.warning("[constructivist-theme] index.html 缺少 </head>，跳过注入")
            return

        ap = self.config.appearance
        variant = self._variant()
        style_tag = (
            f'\n<style id="{STYLE_ID}" data-plugin="github.ShuangziG.constructivist-theme">\n'
            f"{self._build_style(variant, ap.wedge, ap.motion)}</style>"
        )
        script_src = load_theme_js()
        script_tag = (
            f'\n<script id="{SCRIPT_ID}" data-plugin="github.ShuangziG.constructivist-theme">\n'
            f"{script_src}</script>"
            if script_src
            else ""
        )
        updated = html_without.replace("</head>", f"{style_tag}{script_tag}</head>", 1)
        updated = self._set_html_attrs(updated, variant_attrs(ap.wedge, ap.motion))

        if updated == html:
            self.ctx.logger.info("[constructivist-theme] 注入内容已是最新")
            return
        index.write_text(updated, encoding="utf-8")
        self.ctx.logger.info(
            "[constructivist-theme] 主题已注入（accent=%s paper=%s wedge=%s density=%s motion=%s，脚本=%s）",
            variant["accent"], variant["paper"], ap.wedge, variant["density"], ap.motion,
            "已注入" if script_src else "缺失",
        )

    def _remove(self) -> bool:
        try:
            index = self._dist_index()
        except Exception:
            return False
        if not index.is_file():
            return False
        html = index.read_text(encoding="utf-8")
        cleaned = self._strip_injections(html)
        if cleaned == html:
            return False
        index.write_text(cleaned, encoding="utf-8")
        return True


def create_plugin() -> ConstructivistThemePlugin:
    """Runner 加载入口。"""
    return ConstructivistThemePlugin()
