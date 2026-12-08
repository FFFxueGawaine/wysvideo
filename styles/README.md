# 视频风格表

编号 `vsNN`，中文名按美术语言命名（媒介 + 笔触/色彩），括号里是按内容叫的别名。每个风格目录有 `style.json`（元数据）和 `STYLE.md`；已固化的风格另有 `engine/`、`template/`、`demo/`、`DEMO.md`、`examples/`。

- **已固化**：完整规范 + 引擎 + 模板，可以直接出新一期。
- **已登记**：多期在用，`STYLE.md` 是一页风格卡（画面、代表作、同风格工程、制作方式、版权），引擎待从代表作抽取。
- **一次性**：只做过一期，登记备查。

本表由 `gallery/build.py` 生成，改 `style.json` 后重新运行，不要手改表格。

<!-- gallery:videos -->
| ID | 风格 | 分类 | 代表作 | 状态 | 预览 |
| --- | --- | --- | --- | --- | --- |
| vs01 | [**方格纸红蓝笔** Graph Paper & Red-Blue Pen<br>`graph-paper-pen`（从零高数）](graph-paper-pen/STYLE.md) | 速写板书 | 《导数定义大题从 0 跟做》 9:02 | 已固化 | [<img src="graph-paper-pen/poster.jpg" width="240">](graph-paper-pen/preview.mp4) |
| vs02 | [**暗底推导板** Dark Derivation Board<br>`dark-derivation-board`（《考研定积分解题流程图》推导板）](dark-derivation-board/STYLE.md) | 暗场板书 | 《考研证明题专题》 | 已登记 | [<img src="dark-derivation-board/poster.jpg" width="240">](dark-derivation-board/preview.mp4) |
| vs03 | [**暗底网格图解** Dark Grid Flowchart<br>`dark-grid-flowchart`（3b1b 动态图解 + 暗色流程图）](dark-grid-flowchart/STYLE.md) | 暗场板书 | 《考研线代解题流程图》 | 已登记 | <img src="dark-grid-flowchart/poster.jpg" width="240"> |
| vs04 | [**深蓝彩条数据卡** Navy Data Cards<br>`navy-data-cards`（深色数据卡）](navy-data-cards/STYLE.md) | 数据图表 | 《考研数三60分过线》 | 已登记 | [<img src="navy-data-cards/poster.jpg" width="240">](navy-data-cards/preview.mp4) |
| vs05 | [**雾面玻璃简报** Frosted Glass Briefing<br>`frosted-glass-briefing`（竞赛简报风、玻璃期刊风）](frosted-glass-briefing/STYLE.md) | 编辑排版 | 《五分钟入门数学建模》 | 已登记 | [<img src="frosted-glass-briefing/poster.jpg" width="240">](frosted-glass-briefing/preview.mp4) |
| vs06 | [**米纸玻璃数据** Editorial Glass Data<br>`editorial-glass-data`（报纸玻璃）](editorial-glass-data/STYLE.md) | 数据图表 | 《2026AI大事》 | 已登记 | [<img src="editorial-glass-data/poster.jpg" width="240">](editorial-glass-data/preview.mp4) |
| vs07 | [**实拍素材逐句剪** Stock Footage Cut<br>`stock-footage-cut`](stock-footage-cut/STYLE.md) | 剪辑纪实 | 《为什么中国人爱擦屁股》 | 已登记 | <img src="stock-footage-cut/poster.jpg" width="240"> |
| vs08 | [**白棚实物3D** White Studio 3D<br>`white-studio-3d`（实物科普）](white-studio-3d/STYLE.md) | 三维渲染 | 《初高中物理全景 PV》 | 已登记 | [<img src="white-studio-3d/poster.jpg" width="240">](white-studio-3d/preview.mp4) |
| vs09 | [**米白纸本3D小人** Paper & 3D Figures<br>`paper-figure-explainer`](paper-figure-explainer/STYLE.md) | 编辑排版 | 《日本人交不交社保》 | 一次性 | [<img src="paper-figure-explainer/poster.jpg" width="240">](paper-figure-explainer/preview.mp4) |
| vs10 | [**紫雾开源PV** Lavender Launch PV<br>`lavender-launch-pv`](lavender-launch-pv/STYLE.md) | 产品展示 | 《千问开源 PV · 交给所有人》 | 一次性 | [<img src="lavender-launch-pv/poster.jpg" width="240">](lavender-launch-pv/preview.mp4) |
| vs11 | [**拼图沙盘地图** Jigsaw Diorama Map<br>`jigsaw-diorama-map`](jigsaw-diorama-map/STYLE.md) | 三维渲染 | 《拼好给你·样片》 | 一次性 | [<img src="jigsaw-diorama-map/poster.jpg" width="240">](jigsaw-diorama-map/preview.mp4) |
<!-- /gallery:videos -->
