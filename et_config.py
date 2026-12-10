"""构成主义主题配置模型。

五个外观开关：accent / paper / wedge / density / motion，全部是 Literal 枚举，
WebUI 配置页按枚举渲染下拉框。取值统一来自 et_variants（DEFAULTS 是默认值
唯一出处，与 resolve 的非法值回退共用一处）。

WebUI 中文化约定（对照 SDK config.py 与 dashboard plugin-config.tsx 核实）：
- 字段标签：json_schema_extra 的 "label"；
- 下拉选项显示名：json_schema_extra 的 "i18n"，键 "choice:<枚举值>"；
- 字段说明文字：前端只渲染 hint，不渲染 description，故说明放 "hint"。
"""

from typing import Literal

from maibot_sdk import Field, PluginConfigBase

try:
    from .et_variants import DEFAULTS
except ImportError:  # 平铺加载兜底（真机 Runner 是包式加载）
    from et_variants import DEFAULTS

SUPPORTED_CONFIG_VERSION = "0.1.0"  # 与 _manifest.json 的 version 保持同步


class PluginSectionConfig(PluginConfigBase):
    """插件启用状态与配置版本。"""

    __ui_label__ = "插件"
    __ui_icon__ = "package"
    __ui_order__ = 0
    __ui_i18n__ = {
        "zh-CN": {"title": "插件", "description": "插件启用状态与配置版本。"},
        "en-US": {"title": "Plugin", "description": "Plugin enable state and config version."},
    }

    enabled: bool = Field(
        default=True,
        description="是否启用主题（关闭后移除注入，恢复官方外观）",
        json_schema_extra={
            "label": "启用主题",
            "hint": "关闭后移除注入，恢复官方外观",
            "i18n": {
                "zh-CN": {"label": "启用主题", "hint": "关闭后移除注入，恢复官方外观"},
                "en-US": {
                    "label": "Enable theme",
                    "hint": "Removes the injection and restores the official look when off",
                },
            },
        },
    )
    config_version: str = Field(
        default=SUPPORTED_CONFIG_VERSION,
        description="配置版本（与插件版本同步）",
        json_schema_extra={"hidden": True, "disabled": True},
    )


class AppearanceConfig(PluginConfigBase):
    """外观：五个开关决定主题变体。

    官方界面风格选「千禧 / 未来复古」时主题整体让位（界面回到官方原样），
    切回「现代」自动恢复，无需重启。
    """

    __ui_label__ = "外观"
    __ui_icon__ = "palette"
    __ui_order__ = 1
    __ui_i18n__ = {
        "zh-CN": {
            "title": "外观",
            "description": "五个开关决定主题变体。官方风格选千禧/未来复古时主题让位。",
        },
        "en-US": {
            "title": "Appearance",
            "description": "Five switches select the variant. The theme yields under Millennium/Future-Retro styles.",
        },
    }

    accent: Literal["red", "deep", "rust"] = Field(
        default=DEFAULTS["accent"],
        description="楔红：red(标准朱红 #D12B1E) / deep(暗红 #A81E14) / rust(铁锈红 #B4461C)",
        json_schema_extra={
            "label": "楔红",
            "hint": "只做填充：按钮、当前导航、选中态、进度。红底上的字恒为白",
            "i18n": {
                "zh-CN": {
                    "label": "楔红",
                    "hint": "只做填充：按钮、当前导航、选中态、进度。红底上的字恒为白",
                    "choice:red": "标准朱红（#D12B1E）",
                    "choice:deep": "暗红（#A81E14）",
                    "choice:rust": "铁锈红（#B4461C）",
                },
                "en-US": {
                    "label": "Wedge red",
                    "hint": "Fill only: buttons, current nav, selection, progress. Text on red is always white",
                    "choice:red": "Standard red (#D12B1E)",
                    "choice:deep": "Deep red (#A81E14)",
                    "choice:rust": "Rust (#B4461C)",
                },
            },
        },
    )
    paper: Literal["bone", "grey", "white"] = Field(
        default=DEFAULTS["paper"],
        description="纸色：bone(米纸 #E8E1CF) / grey(灰纸 #DDD8CC) / white(白纸 #F4F1EA)",
        json_schema_extra={
            "label": "纸色",
            "hint": "只影响背景与面板；墨色跟着纸走以保证对比度",
            "i18n": {
                "zh-CN": {
                    "label": "纸色",
                    "hint": "只影响背景与面板；墨色跟着纸走以保证对比度",
                    "choice:bone": "米纸（#E8E1CF）",
                    "choice:grey": "灰纸（#DDD8CC）",
                    "choice:white": "白纸（#F4F1EA）",
                },
                "en-US": {
                    "label": "Paper",
                    "hint": "Backgrounds and panels only; ink follows paper to keep contrast",
                    "choice:bone": "Bone (#E8E1CF)",
                    "choice:grey": "Grey (#DDD8CC)",
                    "choice:white": "White (#F4F1EA)",
                },
            },
        },
    )
    wedge: Literal["on", "off"] = Field(
        default="on",
        description="红楔构图：on(右上红楔突入 + 左下墨块配重 + 半调网点) / off(只要底板皮肤)",
        json_schema_extra={
            "label": "红楔构图",
            "hint": "关掉后只保留配色与直角皮肤，页面留白处不再有构成元素",
            "i18n": {
                "zh-CN": {
                    "label": "红楔构图",
                    "hint": "关掉后只保留配色与直角皮肤，页面留白处不再有构成元素",
                    "choice:on": "开（红楔 + 墨块 + 网点）",
                    "choice:off": "关（只要底板）",
                },
                "en-US": {
                    "label": "Wedge composition",
                    "hint": "Off keeps colors and square skin only; no composition in page margins",
                    "choice:on": "On (wedge + ink block + halftone)",
                    "choice:off": "Off (base skin only)",
                },
            },
        },
    )
    density: Literal["compact", "normal"] = Field(
        default=DEFAULTS["density"],
        description="密度：compact(紧凑) / normal(标准)。同时缩放字号与间距",
        json_schema_extra={
            "label": "密度",
            "hint": "同时缩放字号与间距",
            "i18n": {
                "zh-CN": {
                    "label": "密度",
                    "hint": "同时缩放字号与间距",
                    "choice:compact": "紧凑",
                    "choice:normal": "标准",
                },
                "en-US": {
                    "label": "Density",
                    "hint": "Scales font sizes and spacing together",
                    "choice:compact": "Compact",
                    "choice:normal": "Normal",
                },
            },
        },
    )
    motion: Literal["full", "calm"] = Field(
        default="full",
        description="动效：full(全开) / calm(平静：全部动效关掉，只留硬切)",
        json_schema_extra={
            "label": "动效",
            "hint": "平静档关掉全部过渡与入场，只留硬切",
            "i18n": {
                "zh-CN": {
                    "label": "动效",
                    "hint": "平静档关掉全部过渡与入场，只留硬切",
                    "choice:full": "全开",
                    "choice:calm": "平静",
                },
                "en-US": {
                    "label": "Motion",
                    "hint": "Calm removes all transitions and entrances",
                    "choice:full": "Full",
                    "choice:calm": "Calm",
                },
            },
        },
    )


class ConstructivistThemeConfig(PluginConfigBase):
    plugin: PluginSectionConfig = Field(default_factory=PluginSectionConfig)
    appearance: AppearanceConfig = Field(default_factory=AppearanceConfig)
