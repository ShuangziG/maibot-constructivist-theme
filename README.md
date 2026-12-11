# 构成主义主题

> MaiBot的构成主义风格WebUI界面

米纸、炭黑、单一朱红，圆角归零、阴影归零。视觉母题取自埃尔·利西茨基的
《以红楔攻打白军》——斜切的红楔、实心的墨柱、印刷块式的硬边。

## 长什么样

左侧墨柱压住全页，主区右上红楔切入，看板模块带 `№ 01` 编号，
页栏右侧一枚 `СИСТЕМА · КОНТРОЛЬ` 眉标。

侧栏底部压着一整幅构成主义海报：大黑三角、白圆、红楔、点阵灰块，
以及 `КЛИНОМ · КРАСНЫМ · БЕЙ · БЕЛЫХ` 四处俄文。空态不是一行灰字，
而是一枚楔形构图；图表的柱是斜切的红黑交替；看板有完整的版心骨架。

**浅色 · 米纸**

<a href="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-home.png"><img src="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-home.png" width="880" alt="构成主义主题下的 MaiBot WebUI 首页（浅色 · 米纸）"></a>

**深色 · 炭黑**

<a href="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-dark.png"><img src="https://raw.githubusercontent.com/ShuangziG/maibot-constructivist-theme/main/docs/images/webui-dark.png" width="880" alt="构成主义主题下的 MaiBot WebUI 首页（深色 · 炭黑）"></a>

## 安装

**插件市场**：在 MaiBot 的插件市场里搜索「构成主义」，点安装。

**手动安装**：把整个目录放到 MaiBot 的插件目录下（bot 私有
`bots/<bot_id>/plugins/`，或共享 `modules/MaiBot/plugins/`）：

```
git clone https://github.com/ShuangziG/maibot-constructivist-theme
```

## 使用

装好之后，它不会自己生效，需要你去选它。

1. 打开 WebUI，进入 **设置 → 外观 → 界面风格**
2. 会看到「现代 / 未来复古 / 千禧」之外多出一张 **构成主义** 卡片，点它
3. 主题立刻套上

不想用了就点回其他任意一张卡，界面马上回到官方原样，不用卸载插件。

> **选了没反应？** 多半是页面还没重新加载。见下面 FAQ 第一条。

## FAQ

**Q：界面风格里找不到「构成主义」这张卡？**

先确认插件已经加载成功（插件列表里能看到它、没有被标为失败），
然后刷新一下页面。插件是在加载时把卡片插进页面的，没加载过就不会有。

**Q：我选不了，或者选了界面没变化？**

主题的注入写在磁盘上的 `index.html` 里，你浏览器里开着的页面还是旧的那份，
得让它重新读一次。做法取决于你用哪种 WebUI：

| 你用的是 | 怎么做 |
|---|---|
| 浏览器访问 `http://127.0.0.1:8001` | 刷新一下页面就够了 |
| 一键包内置的 WebUI | 点一键包上方的 **停止**，再点 **启动** |

两种方式都**不需要重启整台机器**，也不用重装插件。

**Q：为什么我选了构成主义，界面风格却变成了「现代」？**

这是刻意的。构成主义的直角和硬投影跟千禧、未来复古的圆角纹理放在一起会互相打架，
所以选中构成主义时，会把底层的官方风格统一到「现代」当骨架。

**Q：换浏览器或清缓存之后，主题没了？**

选中状态记在浏览器本地（`localStorage`），不写在服务端。换浏览器、换设备、
清缓存之后都要重新选一次。

**Q：会影响别的主题吗？**

不会。没选中时它一条样式规则都不生效，界面与官方完全一致，跟没装一样。

**Q：能改配色、密度这些吗？**

能。在插件的配置页里有五个开关：楔红（红/暗红/铁锈红）、纸色（米纸/灰纸/白纸）、
红楔构图（开/关）、密度（紧凑/标准）、动效（全开/平静）。改完保存即时生效，
之后照样刷新页面就能看到。

**Q：卸载之后会留残留吗？**

不会。插件卸载时会把注入的样式、脚本和页面属性一并摘掉，界面回到官方原样。

**Q：支持哪些版本？**

MaiBot 1.4.0 ~ 1.4.99，插件 SDK 2.0.0 ~ 2.99.99。

## 作者

**Evil双子**

- GitHub：<https://github.com/ShuangziG>
- 问题反馈：<https://github.com/ShuangziG/maibot-constructivist-theme/issues>

## 开源协议

[MIT](LICENSE) © 2026 Evil双子
