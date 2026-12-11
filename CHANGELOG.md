# 更新日志

> 本文件面向使用者；实现细节与取舍见 [README](README.md)。
> 版本号遵循「只加不改」的兼容原则：1.0.0 没有改动任何配置项名称，
> `config.toml` 只需把 `config_version` 改成新版本号，其余字段原样可用。

## v1.0.0（2026-12-11）

> 一件事：**把「皮肤」补成「画面」**。0.2.0 解决的是「要不要生效」，
> 1.0.0 解决的是「生效之后像不像一张构成主义宣传画」。
> 配置项没增没删，`config_version` 升到 `1.0.0`。

### 这一版你能看到的变化

- **空态不再是「一行灰字」**：侧栏会话空、卡片库空、看板空三处都压上一枚楔形构图，
  那行字变成构图里的标语。
- **图表的柱是斜切的红黑交替**，配 4~6 条虚线网格和一条 8px 墨色基线。
- **看板有了版心骨架**：刊头线、分栏线、模块头、色调块。
- **侧栏底部是一整幅海报**：大黑三角、白圆、红楔、点阵灰块、细红箭头、红线组，
  以及 `КЛИНОМ · КРАСНЫМ · БЕЙ · БЕЛЫХ` 四处俄文。
- **品牌刊头**：红方块 + 墨白条 + 通风网格。
- 图标换成一张 292×292 的方形构成主义海报（`icon.png`），
  README 的截图换成了数据满载的实拍（1912×948）。

### 修掉的三处旧钩子

0.2.0 写下的选择器里有三个已经追不上宿主当前的 DOM：

| 位置 | 0.2.0 用的钩子 | 宿主现在用的 |
|---|---|---|
| 头像保留正圆 | `data-observation-avatar` / `data-dashboard-avatar` | `data-conversation-avatar` / `data-message-avatar` / `data-mobile-chat-avatar` / `data-observation-stack-avatar` |
| 状态灯保留正圆 | `data-observation-status-dot` | `data-observation-mode-lamp` |
| 分区标题眉标 | 直接套 `data-observation-section-title` | 同一钩子还挂在**翻页按钮**上，要 `:not(button)` 排除 |

第三处的症状最明显：宿主「设置」分组的翻页键（上一页 / 下一页）也带着
`data-observation-section-title`，眉标的宽字距把它撑宽、`::before` 的红方块长到箭头上，
压在品牌区的折叠键上。现在按钮保持紧凑排版、箭头干净，只有真正的标题文字用眉标。

### 改动

1. **新增 `theme/parts/50-plakat.css`（宣传画层，477 行）**
   四组：空态宣传画 / 图表构成化 / 看板版心骨架 / 品牌刊头。
   色值全部走 `var(--cv-*)`，换纸色与楔红时本层跟着走；全部挂在
   `html[data-cv-wedge='on']` 下，关掉「红楔构图」时整层让位。

2. **新增 `theme/parts/60-poster.css`（海报叠加层，368 行）**
   侧栏海报：14 个图形 + 4 处俄文。**不翻侧栏底色**，只往原来的墨柱上叠三角、圆、字。
   海报原稿是纸底墨字，搬到墨柱上必须换色 —— 黑三角改半透明纸色、黑条黑线改纸白、
   原稿的墨字改纸白 —— 否则整层看不见。

3. **`theme/cv-theme.js` 负责海报节点**
   一个元素只有 `::before` / `::after` 两个伪元素，装不下 14 个图形，所以海报是
   独立 DOM 节点，由脚本插入：已插不重复插；取消选中就摘干净
   （否则「红楔构图」关掉时俄文会以无样式纯文本露出来）；
   React 重建侧栏 DOM 之后由 `MutationObserver` 自己长回来。

4. **`theme/parts/40-construct.css` 侧栏构成装饰重做**
   按海报参考稿取用在 206px 宽度下仍能辨认的元素：白圆 + 红楔、点阵灰块、
   细红箭头、黑条 + 红下划、底部红线组、右下黑三角。
   红楔尖端的落点改成由白圆几何反推（`calc(100% - 4.2rem)`）——
   上一版的 `+1.4rem` 会让尖端穿出圆右侧。折叠态（图标轨）不画装饰。

5. **`theme/parts/00-shell.css` 与 `theme/parts/30-type.css`**
   换上新的钩子（见上表），并给「设置」分组的翻页控件组留出净空；
   品牌区的通风条不再整条藏掉（交给 50-plakat 画成印刷网点，只在折叠态隐藏）。

6. **`et_variants.py`：图表序列改成「红 / 墨两色交替」**
   概念图里的柱条本来就是黑红交替，两组序列（如输入 / 输出）必须一眼分得开。
   关键修正：浅色与深色都从 `ink` 取值，不再写死 `CHART_INK`（`#15120F`）——
   旧实现深色模式仍塞浅色墨阶，柱体压在深底上几乎看不见。

### 验证

| 检查项 | 结果 |
|---|---|
| 仓库清单校验 | 用 Runner 的 `PluginManifest` 校验器实跑，`version=1.0.0`、`display.icon.value=icon.png` 通过 |
| 图标文件 | `icon.png` 292×292 存在且被清单指向；旧 `icon.svg` 已移除 |
| README 截图 | `docs/images/webui-home.png` 1912×948，与指定实拍逐字节一致 |
| 逐文件比对 | 本地插件目录与远端仓库 18 个文件全部比对，改动为 5 改 + 2 新增 + 2 图 |

### 兼容性

- `config.toml` 只需要把 `config_version` 改成 `1.0.0`，五个外观开关的名称与取值都没变。
  Runner 在版本不一致时会以插件的最新默认配置为骨架做一次迁移，类型匹配的旧字段
  （含五个外观开关）照原样保留并写回文件。
- 新增的两层全部挂在 `html[data-cv-wedge='on']` 下：关掉「红楔构图」就只剩配色与直角皮肤。
- 0.2.0 的选中标记仍在 `localStorage`，升级后照旧。

### 已知取舍

- 海报层是 14 个独立 DOM 节点，靠 `MutationObserver` 维护。宿主大改版后这些节点
  可能落不到位 —— 后果只是侧栏少一层装饰，主题本体仍然可用。
- 空态宣传画只覆盖三个已知的空态钩子；宿主新增空态位置时不会自动跟着走。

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
