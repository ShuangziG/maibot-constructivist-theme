"""构成主义 WebUI 主题（CONSTRUCTIVIST）。

母题：埃尔·利西茨基《以红楔攻打白军》—— 米纸、炭黑、单一朱红、留白，
楔形对角切入，无圆角、无渐变、无阴影、无半透明。

注入方式与终末地主题同构（L2 注入式）：不改 dashboard 的 JS 构建产物、
不改资产文件名，只往 dist/index.html 注入一段受控样式块，
以及 <html> 上的两个分支属性。dashboard 升级后重新注入即可。

本主题刻意只注入两样东西（一个 <style> + 两个属性），不注入脚本、
不往 dist 里拷字体文件 —— 注入物越少，卸载时越不可能留垃圾。
字体用系统自带的超粗无衬线（见 et_variants._HEAVY）。

五个外观开关在 WebUI 插件配置页调整，热更新即时重注入。
官方风格让位：millennium / future-retro 下全部规则失效，切回现代即时恢复。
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
STYLE_RE = re.compile(rf"\n?<style id=\"{STYLE_ID}\"[^>]*>.*?</style>", re.S)
# <html> 上的分支属性，卸载/停用时逐个摘除
HTML_ATTR_RE = re.compile(r"\s+data-cv-(?:wedge|motion)=\"[^\"]*\"")
HTML_TAG_RE = re.compile(r"<html\b[^>]*>", re.I)

ASSET_DIR = Path(__file__).parent / "theme"
CSS_PARTS_DIR = ASSET_DIR / "parts"


def load_theme_css() -> str:
    """按文件名顺序拼接 theme/parts/*.css。

    拆成 00-shell / 10-controls / 20-board / 30-type 四节，
    拼接结果就是完整的主题样式表。
    """
    return "".join(p.read_text(encoding="utf-8") for p in sorted(CSS_PARTS_DIR.glob("*.css")))


class ConstructivistThemePlugin(MaiBotPlugin):
    """管理 index.html 里的构成主义样式块与分支属性。"""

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
        """样式块 = 变量 preamble + 主题样式表，全部经官方风格让位门控。"""
        css = load_theme_css()
        if wedge == "off":
            # 关掉红楔构图：把 00-shell 里那三片构成元素压平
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
        """摘掉本插件的全部注入：style 块 + html 分支属性。"""
        html = STYLE_RE.sub("", html)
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
        updated = html_without.replace("</head>", f"{style_tag}</head>", 1)
        updated = self._set_html_attrs(updated, variant_attrs(ap.wedge, ap.motion))

        if updated == html:
            self.ctx.logger.info("[constructivist-theme] 注入内容已是最新")
            return
        index.write_text(updated, encoding="utf-8")
        self.ctx.logger.info(
            "[constructivist-theme] 主题已注入（accent=%s paper=%s wedge=%s density=%s motion=%s）",
            variant["accent"], variant["paper"], ap.wedge, variant["density"], ap.motion,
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
