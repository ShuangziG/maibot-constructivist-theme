# 构成主义主题（CONSTRUCTIVIST）

> MaiBot的构成主义风格WebUI界面

MaiBot Dashboard 的**注入式 WebUI 主题**。视觉母题取自埃尔·利西茨基
《以红楔攻打白军》（Клином красным бей белых，1919/1920）。

## 长什么样

主题跑在服务器上的 WebUI 首页：左侧墨柱、右上红楔切角、看板模块的 `№ 01` 编号、
状态词后的俄文副标 `В РАБОТЕ`、页栏右侧的 `СИСТЕМА · КОНТРОЛЬ`。

<a href="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-home.png"><img src="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-home.png" width="880" alt="构成主义主题下的 MaiBot WebUI 首页"></a>

## 生效条件（先看这条）

本主题遵守「官方风格让位」：**只在官方界面风格为「现代」时生效**。
若切到「千禧」或「未来复古」，主题整体失效、界面回到官方原样（这是刻意的，
不劫持用户对官方风格的选择）。看到界面没变化，先去设置里确认风格是「现代」。

## 它做了什么

整套主题只有四种颜色角色，任何第五种色相都不允许出现：

| 角色 | 变量 | 默认色值 | 用在哪 |
|---|---|---|---|
| 纸 | `--cv-paper` | `#E8E1CF` | 页面底、次级底 `--cv-paper-2` `#DCD3BD` |
| 白 | `--cv-panel` | `#F6F2E8` | 卡片、面板、输入框 |
| 墨 | `--cv-ink` | `#15120F` | 侧栏墨柱、2px 边框、正文、配重墨块 |
| 楔红 | `--cv-wedge` | `#D12B1E` | 主按钮、当前导航、选中态、进度、红楔 |

**红色只做填充，不做正文文字色。** 红底上的字恒为白（`--cv-on-wedge` `#F6F2E8`）。
`--color-primary` 恒取墨色 —— 宿主大量用 `text-primary` 渲染文字与图标，
红压纸只有 3.3:1，取墨才读得出来。

结构上的四条硬规矩：

1. **圆角恒为 0** —— token、Tailwind 工具类、宿主硬编码三层一起压平；
   只有图片头像与状态灯保留正圆（圆是构成主义的第二个母题）
2. **阴影恒为 none** —— 唯一的"投影"是按钮/卡片悬停时向右下偏移的硬投影
   （像一枚印刷块被抬起）
3. **分隔只用 2px / 3px 实线** —— 没有渐变、没有半透明、没有毛玻璃
4. **文字超粗 + 大写 + 宽字距**，数字等宽对齐

构图（`wedge = on` 时）：左侧一根实心墨柱压住全页，主区对角线上右上红楔突入、
左下墨块托底，中间用半调网点过渡。这是那幅海报的对角线，不是装饰。

构成层（`40-construct.css`，同样只在 `wedge = on` 时出现）：侧栏叠上斜切柱条、
底部配重块与一只圆盘仪表（红楔作扇形指针）；看板模块标题带 `№ 01` 编号；
侧栏分组标题前置红方块；两处俄文眉标——运行状态后面跟
`В РАБОТЕ` / `ОСТАНОВЛЕН` / `НЕТ ДАННЫХ`，页栏与首页头部右侧贴
`СИСТЕМА · КОНТРОЛЬ`（视口窄于 900px 时隐藏）。

## 注入方式

与终末地主题同构的 L2 注入，刻意只注入两样东西：

- 往 `dist/index.html` 注入一个 `<style id="constructivist-theme-style">`
- 以及 `<html>` 上的两个分支属性 `data-cv-wedge` / `data-cv-motion`

不注入脚本、不往 `dist` 里拷字体文件。注入物越少，卸载时越不可能留垃圾。

**官方风格让位**：所有规则都被
`:not([data-dashboard-style='millennium']):not([data-dashboard-style='future-retro'])`
门控。切到「千禧」/「未来复古」时主题整体失效，切回「现代」即时恢复，
不需要重启、不需要卸载。

## 配置

`config.toml` 由宿主的 Runner 首次加载时按 `et_config.py` 的模型自动生成，**不进仓库**
（`.gitignore` 已忽略 `/config.toml`）。改完保存即热重注入。

```toml
[plugin]
enabled = true
config_version = "0.1.3"      # 与插件版本同步，Runner 硬性校验

[appearance]
accent  = "red"               # red 标准朱红 / deep 暗红 / rust 铁锈红
paper   = "bone"              # bone 米纸 / grey 灰纸 / white 白纸
wedge   = "on"                # on 红楔构图 / off 只要底板皮肤
density = "compact"           # compact / normal
motion  = "full"              # full / calm（关掉全部过渡与入场）
```

刷新 WebUI 生效。

## 结构

```
constructivist-theme/
├─ _manifest.json          清单（id=github.ShuangziG.constructivist-theme, version=0.1.3）
├─ LICENSE                 MIT
├─ README.md               本文档
├─ plugin.py               注入逻辑（on_load / on_unload / on_config_update）
├─ et_config.py            配置模型（pydantic）
├─ et_variants.py          外观变体 → CSS 变量 preamble
├─ et_stylegate.py         官方风格让位门控（选择器扫描器）
├─ icon.svg                插件图标
└─ theme/parts/            样式分节，按文件名顺序拼接
   ├─ 00-shell.css         基底 + 墨柱侧栏 + 对角红楔/墨块 + 半调网点 + 页标题 + 字体栈
   ├─ 10-controls.css      按钮 / 卡片 / 列表 / 输入 / 徽章 / 弹层
   ├─ 15-chamfer.css       斜切角与棱边处理
   ├─ 20-board.css         看板模块 / 数字 / 拨杆 / 图表
   ├─ 30-type.css          滚动条 / 表格 / 链接 / 聊天气泡 / 细节兜底
   └─ 40-construct.css     构成层：侧栏柱条/配重块/圆盘仪表、看板 № 编号、分组前导方块
```

## 安装

把整个目录放到 MaiBot 的插件目录下即可（bot 私有：`bots/<bot_id>/plugins/`，
或共享：`modules/MaiBot/plugins/`），宿主会自动加载：

```
git clone https://github.com/ShuangziG/maibot-constructivist-theme
```

> 注意：本插件只负责把样式注入 `maibot_dashboard` 的 `dist/index.html`。
> 宿主的插件热重载只监视 `.py` 与 `_manifest.json`，**改 CSS 后不会自动重注入**，
> 需要重载该插件或重启宿主调用一次 `on_load`。

## 对比度实测

| 组合 | 比值 | 用途 |
|---|---|---|
| 墨 `#15120F` / 纸 `#E8E1CF` | 15.6:1 | 正文 |
| 次墨 `#5A5248` / 纸 `#E8E1CF` | 5.9:1 | 次要文字、占位符 |
| 白 `#F6F2E8` / 楔红 `#D12B1E` | 4.6:1 | 红底上的字（达正文线） |
| 白 `#F6F2E8` / 暗红 `#A81E14` | 6.6:1 | 楔红 deep 档 |
| 白 `#F6F2E8` / 铁锈 `#B4461C` | 4.9:1 | 楔红 rust 档 |

## 已知取舍

- 字体用系统自带的超粗无衬线（Arial Black / Segoe UI Black / Impact），
  不随包分发字体文件，避免把 480 KB 塞进插件；代价是不同机器上字重略有差异。
- 深色模式做的是"纸墨反转"，楔红不变 —— 构成主义只有一种红。
  侧栏在两套配色下恒为墨柱。
- 半透明一律关掉，所以宿主的毛玻璃面板会变成实心色块。这是有意的。
- 图形装饰（红楔/墨块/网点）只铺在主区背景层、只在留白处露出，
  卡片与面板不透明会自然盖住它们。
