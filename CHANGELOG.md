# 更新日志

> 本文件面向使用者；实现细节与取舍见 [README](README.md)。
> 版本号遵循「只加不改」的兼容原则：0.2.0 没有改动任何配置项名称，
> `config.toml` 只需把 `config_version` 从 `0.1.3` 改成 `0.2.0`，其余字段原样可用。

## v0.2.0（2026-12-11）

> 一件事：**主题从「强制覆盖现代风格」改成「界面风格的第四张卡片」**。
> 用户终于可以不选它 —— 不选就是官方原样，选了才生效。
> 配置项没增没删；`config_version` 需同步到 0.2.0（Runner 硬性校验）。

### 这一版你能看到的变化

- **设置 → 外观 → 界面风格里多了一张「构成主义」卡片**，和「现代 / 未来复古 / 千禧」并排。
  图标是一块被红楔对角切开的方块，选中时随主色变成红底白勾。
- **不选它，界面和官方一模一样**。这不是「主题失效」，而是它本来就没生效 ——
  一条规则都不匹配。
- **选它，主题立刻套上**，同时服务端界面风格被切成「现代」当骨架（避免直角硬投影
  跟千禧的圆角纹理叠在一起两边都难看）。
- **切回其他三张卡，主题自动让位**，不用卸载插件、不用重启。

### 背景一：0.1.x 的「让位」其实让不了位

0.1.x 的门控是排除法：

```css
html:not([data-dashboard-style='millennium']):not([data-dashboard-style='future-retro'])
```

读作「只要不是千禧、也不是未来复古，就套我的皮肤」。问题在于**现代风格落在这条规则的
正中间** —— 它是默认风格，也是绝大多数人用的那个。于是「不选主题」这件事根本不存在：
你要么选千禧、要么选未来复古、要么被构成主义覆盖。三选一，没有「官方现代」这一项。

这正是「覆盖第一个主题」的由来。

### 背景二：宿主没有给插件留注册口子

查过宿主构建产物才敢动手：

```js
RU = { modern: 0, "future-retro": 1, millennium: 2 }
function MU(t) { const n = Number(t); return n === 2 ? "millennium" : n === 1 ? "future-retro" : "modern" }
```

界面风格**硬编码三档**，没有任何插件注册接口。卡片本身是
`<button data-dashboard-option-card="true">`，内部有
`data-option-part="icon"` 与 `data-option-part="indicator"` 两个槽。

所以第四张卡只能「长出来」：找到卡片组的容器，append 一个结构相同的按钮。
这条路是同生态的 hyperos4-theme 走通的，本版照同样的机制实现。

### 改动

1. **门控反转成白名单**（`et_stylegate.py`）
   `GATE` 从两段 `:not()` 换成 `[data-cv-theme='on']`。202 条规则逐条改写，
   0 条漏门控，旧门控零残留。变量 preamble 同样门控 —— 未选中时连 `--cv-*`
   这些自定义属性都不存在，不会漏给宿主任何值。

2. **新增运行时脚本 `theme/cv-theme.js`**
   - 在 `[data-dashboard-option-card]` 的容器里 append 第四张卡，
     完全复用宿主那套 Tailwind 类名，视觉上与原生三张一致；
   - 选中态存 `localStorage['cv-theme.style-active']`，**默认未选中**；
   - 首帧同步写 `<html data-cv-theme="on|off">`，避免先闪一下官方样式；
   - `MutationObserver`（180ms 防抖）守着，React 路由切换重建 DOM 后卡片自己长回来；
   - 捕获阶段监听原生三张卡的点击，被点就清标记让位；
   - 选中时 `PATCH /api/host/settings/appearance` 把 `webui_style` 切成 0（现代）并 reload；
     开机时若发现风格不是现代，说明主题不该叠上去，自动停用并交还界面。

3. **注入从两段变三段**（`plugin.py`）
   新增 `<script id="constructivist-theme-script">`；卸载或停用时 style / script /
   html 属性一并摘净。属性正则兼容 0.1.x 可能残留的 `data-cv-wedge` / `data-cv-motion`。

4. **版本号三处同步 0.2.0**
   `_manifest.json` 的 version、`et_config.py` 的 `SUPPORTED_CONFIG_VERSION`、
   `config.toml` 的 `config_version`。

### 验证

| 检查项 | 结果 |
|---|---|
| 门控覆盖 | 202 条规则，`selectors_without_gate = 0` |
| 旧门控残留 | 零（`data-dashboard-style='millennium'` 不再出现） |
| 括号配平 | 202 / 202 |
| 摘除后还原 | 真实 `index.html` 摘净后 `<html lang="zh-CN" translate="no">` 零残留 |
| 幂等 | 注入 → 摘除 → 与摘除前逐字节一致 |
| 注入位置 | style 与 script 均在 `</head>` 之前 |
| 插卡行为（DOM 桩） | 初始 4 张卡 + `off`；点原生卡不变；点构成主义 → `on` 且 `localStorage=1`；点千禧 → 让位回 `off`；再选中 → `on` |
| 五个外观开关 | accent / paper / density / wedge / motion 每种取值都产出不同样式（哈希各不相同），门控仍在 |
| 语法 | `node --check` 与 `py_compile` 全通过 |

### 兼容性

- `config.toml` **只改 `config_version` 一个字段**，五个外观开关的名称与取值都没变。
  不改的话 Runner 会因为版本不匹配拒绝加载。
- 0.1.x 注入的 style 块会被新实例先摘掉再重写，不需要手动清理。
- 宿主若改版 `[data-dashboard-option-card]` 或那套 Tailwind 类名，卡片会掉样式 ——
  主题本身仍可用（配置页开关照常），只是那张卡看起来朴素。

### 已知取舍

- **选中状态存在浏览器本地**（`localStorage`），不是服务端配置。换浏览器、换设备、
  清缓存后都要重选一次。这是「不写服务端、不动别人配置」的代价。
- **选中会改服务端的 `webui_style`**。这是刻意的：构成主义的直角与硬投影跟千禧 /
  未来复古的圆角与纹理互相打架，叠在一起只会两边都难看。切走时不会改回去
  （那是用户自己的选择，插件不替用户做主）。
- 卡片是「长」出来的，不是宿主渲染的。所以它在宿主的下一次大改版里是脆的，
  但这比改 `dist` 的 JS 产物安全得多。

## v0.1.3（2026-12-10）

> 按插件市场自动验证的两条要求修仓库：仓库根目录不得含 `config.toml`（改由 Runner
> 生成，已加进 `.gitignore`）、`host_application.max_version` 从 `1.99.99` 改为 `1.4.99`。

## v0.1.2（2026-12-10）

> 插件 id 改为生态惯例的 `github.ShuangziG.constructivist-theme`，版本号随之升到 0.1.2。

## v0.1.1（2026-12-10）

> 补文档截图（`docs/images/webui-home.png`），README 增加「长什么样」一节。

## v0.1.0（2026-12-10）

> 首个发布版本：米纸、炭黑、单一朱红的构成主义皮肤，含斜切柱条、圆盘仪表、
> 看板 № 编号等构成层，以及两处俄文眉标。
