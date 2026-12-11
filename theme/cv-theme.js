/* 构成主义主题运行时
 *
 * 只做三件事，全部围绕「让主题成为可选项」：
 *
 * 1. 在「设置 → 外观 → 界面风格」的卡片组里追加第四张卡（构成主义）；
 * 2. 把选中状态存进 localStorage，并写到 <html data-cv-theme="on|off">；
 * 3. 选中时把服务端 webui_style 切成 0（现代）当骨架，切走时自动让位。
 *
 * 为什么用脚本插卡：宿主把界面风格硬编码成三档
 * （RU={modern:0,"future-retro":1,millennium:2}），没有给插件留注册接口。
 * 卡片组本身是 [data-dashboard-option-card] 按钮的集合，所以直接 append
 * 一张结构相同的卡即可，视觉上与原生三张一致。
 *
 * 与 hyperos4-theme 的关键差异：那个插件选中时强制切现代；这里照抄同样的
 * 行为（用户选择「先照抄，我看看效果」），但把强制切换做成显式、可日志追溯。
 */

(function () {
  'use strict'

  var CARD_ID = 'cv-theme-style-card'
  var ACTIVE_KEY = 'cv-theme.style-active'
  var TARGET_STYLE = 0 /* 现代 */

  /* 卡片样式：完全复用宿主 [data-dashboard-option-card] 的那套 Tailwind 类，
   * 保证插进去的卡与原生三张长得一样。 */
  var CARD_IDLE_CLASS =
    'bg-card hover:border-primary/70 hover:bg-accent/40 flex items-start gap-3 rounded-lg border p-4 text-left transition-all'
  var CARD_ACTIVE_CLASS =
    'flex items-start gap-3 rounded-lg border p-4 text-left transition-all border-primary bg-primary/10 shadow-sm'
  var ICON_IDLE_CLASS =
    'bg-background text-muted-foreground shrink-0 rounded-md border p-2 [&_svg]:h-5 [&_svg]:w-5'
  var ICON_ACTIVE_CLASS =
    'shrink-0 rounded-md border p-2 [&_svg]:h-5 [&_svg]:w-5 border-primary bg-primary text-primary-foreground'

  /* 图标：构成主义的红楔 —— 一个方块被对角楔形切开，红楔从左下突入。
   * 用 currentColor 描边，随选中态变色。 */
  var ICON_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" ' +
    'aria-hidden="true">' +
    '<rect x="3" y="3" width="18" height="18" stroke="currentColor" stroke-width="2"/>' +
    '<path d="M3 21 L21 3 L21 21 Z" fill="currentColor" opacity="0.92"/>' +
    '</svg>'

  var CHECK_SVG =
    '<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" ' +
    'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' +
    '<path d="M20 6 9 17l-5-5"></path></svg>'

  /* ---------------------------------------------------------------- 状态 */

  function active() {
    try {
      return localStorage.getItem(ACTIVE_KEY) === '1'
    } catch (error) {
      return false
    }
  }

  function setActive(value) {
    try {
      localStorage.setItem(ACTIVE_KEY, value ? '1' : '0')
    } catch (error) {
      /* 隐私模式下仅本次会话生效：直接改 DOM，不落盘 */
    }
    apply()
    syncCard()
    syncPoster()
  }

  /* 首帧就落属性，避免先闪一下官方样式再切过来。
   * 注意：这里必须同步执行，不能等 DOMContentLoaded。 */
  function apply() {
    document.documentElement.setAttribute('data-cv-theme', active() ? 'on' : 'off')
  }

  apply()

  /* ---------------------------------------------------------------- 服务端风格 */

  var styleInFlight = false

  function patchWebuiStyle(value) {
    return fetch('/api/host/settings/appearance', {
      method: 'PATCH',
      credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-MaiBot-Host': '1' },
      body: JSON.stringify({ webui_style: value }),
    })
  }

  /**
   * 与服务端界面风格对齐。
   * force=true：用户刚点了构成主义卡片，把 webui_style 改成现代；
   * force=false：开机校验，若当前不是现代（用户选了千禧/未来复古），
   *              说明主题不该叠在官方风格上，直接停用并交还界面。
   */
  function syncServerStyle(force) {
    if (styleInFlight || location.pathname.indexOf('/auth') === 0) return
    styleInFlight = true
    var release = function () {
      styleInFlight = false
    }
    fetch('/api/host/settings', { credentials: 'same-origin', cache: 'no-store' })
      .then(function (resp) {
        if (!resp.ok) throw new Error('settings ' + resp.status)
        return resp.json()
      })
      .then(function (data) {
        var current = Number((data && data.webui && data.webui.webui_style) || 0)
        if (current === TARGET_STYLE) return null
        if (!force) {
          console.info('[constructivist-theme] 官方风格不是现代，构成主义自动让位')
          setActive(false)
          return null
        }
        console.info('[constructivist-theme] 选中构成主义，界面风格切到现代')
        return patchWebuiStyle(TARGET_STYLE).then(function () {
          location.reload()
        })
      })
      .catch(function (error) {
        if (window.console && console.warn) {
          console.warn('[constructivist-theme] 界面风格同步失败：' + error.message)
        }
      })
      .then(release, release)
  }

  /* ---------------------------------------------------------------- 卡片 */

  function el(tag, className, text) {
    var node = document.createElement(tag)
    if (className) node.className = className
    if (text !== undefined) node.textContent = text
    return node
  }

  function styleContainer() {
    var cards = document.querySelectorAll('[data-dashboard-option-card]')
    if (!cards.length) return null
    return cards[0].parentElement
  }

  function nativeCards() {
    return Array.prototype.filter.call(
      document.querySelectorAll('[data-dashboard-option-card]'),
      function (card) {
        return card.id !== CARD_ID
      }
    )
  }

  /* 选中构成主义时，把原生三张卡的选中态压掉（否则会出现两张卡同时高亮）。 */
  function dimNativeCards() {
    nativeCards().forEach(function (card) {
      var indicator = card.querySelector('[data-option-part="indicator"]')
      var icon = card.querySelector('[data-option-part="icon"]')
      card.setAttribute('aria-pressed', 'false')
      card.className = CARD_IDLE_CLASS
      if (icon) icon.className = ICON_IDLE_CLASS
      if (indicator) {
        indicator.setAttribute('data-selected', 'false')
        indicator.innerHTML = ''
      }
    })
  }

  function syncCard() {
    var card = document.getElementById(CARD_ID)
    if (!card) return
    var isOn = active()
    card.setAttribute('aria-pressed', isOn ? 'true' : 'false')
    card.className = isOn ? CARD_ACTIVE_CLASS : CARD_IDLE_CLASS
    var icon = card.querySelector('[data-option-part="icon"]')
    if (icon) icon.className = isOn ? ICON_ACTIVE_CLASS : ICON_IDLE_CLASS
    var indicator = card.querySelector('[data-option-part="indicator"]')
    if (indicator) {
      indicator.setAttribute('data-selected', isOn ? 'true' : 'false')
      indicator.innerHTML = isOn ? CHECK_SVG : ''
    }
    if (isOn) dimNativeCards()
  }

  function buildCard() {
    var card = el('button')
    card.type = 'button'
    card.id = CARD_ID
    card.setAttribute('data-dashboard-option-card', 'true')
    card.className = CARD_IDLE_CLASS

    var icon = el('span')
    icon.setAttribute('data-option-part', 'icon')
    icon.className = ICON_IDLE_CLASS
    icon.innerHTML = ICON_SVG

    var text = el('span', 'min-w-0 flex-1 space-y-1')
    text.appendChild(el('span', 'block font-semibold', '构成主义'))
    text.appendChild(
      el('span', 'text-muted-foreground block text-sm', '米纸、炭黑、单一朱红：红楔切角与直角皮肤')
    )

    var indicator = el('span')
    indicator.setAttribute('data-option-part', 'indicator')
    indicator.setAttribute('aria-hidden', 'true')

    card.appendChild(icon)
    card.appendChild(text)
    card.appendChild(indicator)

    card.addEventListener('click', function () {
      setActive(true)
      syncServerStyle(true)
    })
    return card
  }

  function ensureCard() {
    var container = styleContainer()
    if (!container) return
    if (document.getElementById(CARD_ID)) {
      syncCard()
      return
    }
    container.appendChild(buildCard())
    syncCard()
  }

  /* 用户点了原生三张卡之一 → 构成主义自动让位。
   * 捕获阶段监听，保证在宿主自己的 handler 之前把标记清掉。 */
  function watchNativeCardClicks() {
    document.addEventListener(
      'click',
      function (event) {
        var target = event.target
        if (!target || !target.closest) return
        var card = target.closest('[data-dashboard-option-card]')
        if (!card || card.id === CARD_ID) return
        if (!active()) return
        setActive(false)
      },
      true
    )
  }

  /* ---------------------------------------------------------------- 海报层 */

  /* 侧栏的海报构图节点。样式全部写在 theme/parts/60-poster.css 里，这里只
   * 负责三件事：选中时插上、取消时摘掉、React 重建侧栏 DOM 后自己长回来。
   *
   * 为什么需要节点：40-construct / 50-plakat 的实测结论是「一个元素只有
   * ::before / ::after 两个伪元素，细碎装饰层属于独立 DOM 节点才能表达的
   * 东西」。海报有 14 个图形 + 4 处俄文，伪元素不够用。
   *
   * 节点结构与 poster-ref/poster.html 一一对应，class 名就是 CSS 钩子；
   * 改形状请改 60-poster.css，不要改这里的 class 名。 */
  var POSTER_CLASS = 'cv-poster'
  var POSTER_SHAPES = [
    'p-black',
    'p-circle',
    'p-bl-tri',
    'p-red',
    'p-gray-poly tex',
    'p-gray-bar tex',
    'p-arrow',
    'p-red-tri',
    'p-black-bar',
    'p-dot',
  ]
  var POSTER_GROUPS = {
    'p-lines': ['l-red', 'l-black', 'l-vert', 'd1', 'd2', 'd3'],
    'p-topright': ['w1', 'w2', 'w3', 'w4', 'hmark'],
    'p-slashes': ['', ''],
  }
  var POSTER_TEXTS = [
    ['p-t p-klinom', 'КЛИНОМ'],
    ['p-t p-krasnym', 'КРАСНЫМ'],
    ['p-t p-bey', 'БЕЙ'],
    ['p-t p-belykh', 'БЕЛЫХ'],
  ]

  function buildPoster() {
    var root = el('div', POSTER_CLASS)
    root.setAttribute('aria-hidden', 'true')
    POSTER_SHAPES.forEach(function (name) {
      root.appendChild(el('i', name))
    })
    Object.keys(POSTER_GROUPS).forEach(function (group) {
      var box = el('div', group)
      POSTER_GROUPS[group].forEach(function (name) {
        box.appendChild(el('i', name))
      })
      root.appendChild(box)
    })
    root.appendChild(el('div', 'p-box', 'БЕЛЫХ'))
    POSTER_TEXTS.forEach(function (item) {
      root.appendChild(el('span', item[0], item[1]))
    })
    return root
  }

  /* 幂等：已插就不重复插；未选中就把节点摘干净（否则 60-poster.css 的
     wedge=off 规则一旦不匹配，俄文会以无样式纯文本露出来）。 */
  function syncPoster() {
    var sidebars = document.querySelectorAll('[data-observation-sidebar="true"]')
    Array.prototype.forEach.call(sidebars, function (sidebar) {
      var existing = sidebar.querySelector(':scope > .' + POSTER_CLASS)
      if (!active()) {
        if (existing) existing.remove()
        return
      }
      if (existing) return
      sidebar.insertBefore(buildPoster(), sidebar.firstChild)
    })
  }

  /* ---------------------------------------------------------------- 启动 */

  var scheduled = false

  function schedule() {
    if (scheduled) return
    scheduled = true
    setTimeout(function () {
      scheduled = false
      if (document.hidden) return
      apply()
      ensureCard()
      syncPoster()
    }, 180)
  }

  function start() {
    apply()
    watchNativeCardClicks()
    ensureCard()
    syncPoster()
    if (active()) syncServerStyle(false)
    /* 宿主是 React 应用，路由切换会重建 DOM，卡片要能自己长回来 */
    new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true })
    window.addEventListener('hashchange', schedule)
    window.addEventListener('popstate', schedule)
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', start)
  } else {
    start()
  }

  /* 调试入口：控制台里 __constructivist.enable(true) 可强制开关 */
  window.__constructivist = {
    get active() {
      return active()
    },
    enable: function (value) {
      setActive(!!value)
      if (active()) syncServerStyle(true)
    },
  }
})()
