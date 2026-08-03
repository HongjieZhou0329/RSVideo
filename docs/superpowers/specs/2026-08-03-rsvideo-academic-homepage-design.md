# RSVideo Academic Homepage Design

## Goal

重做 RSVideo 的 GitHub Pages 学术论文主页，使首屏更像论文项目页而不是占位卡片：标题最多两行，网格、轨道和旋转图卡保留但与文字分层，所有主要元素互不重叠；页面末尾保留空白 BibTeX 区块。

## Direction

采用方案 A：桌面端使用左右分栏 Hero。左侧负责论文信息，右侧负责视觉证据板。视觉板固定在独立容器中，装饰层使用绝对定位但受容器边界裁切，内容层使用普通流式布局，从结构上避免装饰穿过标题和按钮。

## Content

- 标题：`RSVideo: Are Your Vision-Language Models Ready for Remote Sensing Videos?`
- 作者、单位和通讯作者信息来自 `C:/Users/admin/Desktop/AAAI/arxiv/main.tex`。
- 首屏摘要压缩为一段可读简介，并突出 `10,773` instances、`1.47M` frames、`17.02h` footage 三个数据点。
- 主按钮：Paper、Code、Dataset；链接使用可替换的仓库/论文入口，不添加不存在的下载地址。
- 页面章节：Overview、Benchmark、Method、Results、BibTeX。
- BibTeX 章节只展示空代码框和 `Coming soon`，不填引用条目。

## Visual system

- 背景：暖白底色、深海军蓝文字、青绿和珊瑚橙作为证据高亮色。
- 网格：仅存在于右侧 visual board 背景层，低对比度，不覆盖文字。
- 轨道：三条椭圆轨道和节点，节点使用 CSS 圆形，不依赖外部 SVG。
- 旋转图卡：三张固定尺寸卡片，分别表示 perception、reasoning、evidence focusing；桌面端轻微错位/旋转，移动端取消旋转并改为纵向排列。
- 标题：使用 `clamp()`，正文区域设置 `max-inline-size` 和 `text-wrap: balance`，通过 `<br>` 只在期望断点换行，保证桌面端不超过两行。

## Responsive and interaction behavior

- 桌面端（`min-width: 960px`）：左右两栏，视觉板不小于 440px 高。
- 平板端：保留左右关系但缩小装饰层和卡片。
- 移动端（`max-width: 720px`）：先展示论文信息，再展示视觉板；装饰层固定在视觉板内，不与标题区域共享定位上下文。
- 顶部导航链接使用同页锚点；按钮带有可见 focus 状态。
- 视觉动画仅使用轻微 `transform`，并在 `prefers-reduced-motion: reduce` 下关闭。

## Verification

- HTML 结构通过解析检查，所有关键章节和空 BibTeX 状态存在。
- 本地静态服务器可加载首页，浏览器检查桌面和移动布局。
- 浏览器截图/DOM 检查确认：标题不超过两行、Hero 视觉元素没有溢出文字区、BibTeX 内容为空。
