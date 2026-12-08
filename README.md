# wysvideo

作者本人的视频风格库，可直接作为 Claude Code / Codex 的 skill 使用。目的是把做过的视频风格**固化**下来：每个风格有编号（视频 `vsNN`、封面 `csNN`）、中英文名、代表作和预览；成熟的风格再配上规范、渲染引擎和新工程模板，用代码逐帧渲染出新一期。

**[▶ 打开 Gallery](gallery/index.html)**（克隆后用浏览器打开 `gallery/index.html`：视频卡片悬停播放 12 秒无声预览，封面点开看大图）· 文字版 [GALLERY.md](GALLERY.md)

<img src="styles/graph-paper-pen/poster.jpg" width="100%" alt="vs01 方格纸红蓝笔《导数定义大题从 0 跟做》">

## 视频风格

状态：**已固化** = 有 STYLE.md 完整规范 + engine + template，可直接 `new` 一期；**已登记** = 多期在用，有风格卡和代表作，引擎待抽取；**一次性** = 只做过一期，登记备查。

<!-- gallery:videos -->
| ID | 风格 | 分类 | 代表作 | 状态 | 预览 |
| --- | --- | --- | --- | --- | --- |
| vs01 | [**方格纸红蓝笔** Graph Paper & Red-Blue Pen<br>`graph-paper-pen`（从零高数）](styles/graph-paper-pen/STYLE.md) | 速写板书 | 《导数定义大题从 0 跟做》 9:02 | 已固化 | [<img src="styles/graph-paper-pen/poster.jpg" width="240">](styles/graph-paper-pen/preview.mp4) |
| vs02 | [**暗底推导板** Dark Derivation Board<br>`dark-derivation-board`（《考研定积分解题流程图》推导板）](styles/dark-derivation-board/STYLE.md) | 暗场板书 | 《考研证明题专题》 | 已登记 | [<img src="styles/dark-derivation-board/poster.jpg" width="240">](styles/dark-derivation-board/preview.mp4) |
| vs03 | [**暗底网格图解** Dark Grid Flowchart<br>`dark-grid-flowchart`（3b1b 动态图解 + 暗色流程图）](styles/dark-grid-flowchart/STYLE.md) | 暗场板书 | 《考研线代解题流程图》 | 已登记 | <img src="styles/dark-grid-flowchart/poster.jpg" width="240"> |
| vs04 | [**深蓝彩条数据卡** Navy Data Cards<br>`navy-data-cards`（深色数据卡）](styles/navy-data-cards/STYLE.md) | 数据图表 | 《考研数三60分过线》 | 已登记 | [<img src="styles/navy-data-cards/poster.jpg" width="240">](styles/navy-data-cards/preview.mp4) |
| vs05 | [**雾面玻璃简报** Frosted Glass Briefing<br>`frosted-glass-briefing`（竞赛简报风、玻璃期刊风）](styles/frosted-glass-briefing/STYLE.md) | 编辑排版 | 《五分钟入门数学建模》 | 已登记 | [<img src="styles/frosted-glass-briefing/poster.jpg" width="240">](styles/frosted-glass-briefing/preview.mp4) |
| vs06 | [**米纸玻璃数据** Editorial Glass Data<br>`editorial-glass-data`（报纸玻璃）](styles/editorial-glass-data/STYLE.md) | 数据图表 | 《2026AI大事》 | 已登记 | [<img src="styles/editorial-glass-data/poster.jpg" width="240">](styles/editorial-glass-data/preview.mp4) |
| vs07 | [**实拍素材逐句剪** Stock Footage Cut<br>`stock-footage-cut`](styles/stock-footage-cut/STYLE.md) | 剪辑纪实 | 《为什么中国人爱擦屁股》 | 已登记 | <img src="styles/stock-footage-cut/poster.jpg" width="240"> |
| vs08 | [**白棚实物3D** White Studio 3D<br>`white-studio-3d`（实物科普）](styles/white-studio-3d/STYLE.md) | 三维渲染 | 《初高中物理全景 PV》 | 已登记 | [<img src="styles/white-studio-3d/poster.jpg" width="240">](styles/white-studio-3d/preview.mp4) |
| vs09 | [**米白纸本3D小人** Paper & 3D Figures<br>`paper-figure-explainer`](styles/paper-figure-explainer/STYLE.md) | 编辑排版 | 《日本人交不交社保》 | 一次性 | [<img src="styles/paper-figure-explainer/poster.jpg" width="240">](styles/paper-figure-explainer/preview.mp4) |
| vs10 | [**紫雾开源PV** Lavender Launch PV<br>`lavender-launch-pv`](styles/lavender-launch-pv/STYLE.md) | 产品展示 | 《千问开源 PV · 交给所有人》 | 一次性 | [<img src="styles/lavender-launch-pv/poster.jpg" width="240">](styles/lavender-launch-pv/preview.mp4) |
| vs11 | [**拼图沙盘地图** Jigsaw Diorama Map<br>`jigsaw-diorama-map`](styles/jigsaw-diorama-map/STYLE.md) | 三维渲染 | 《拼好给你·样片》 | 一次性 | [<img src="styles/jigsaw-diorama-map/poster.jpg" width="240">](styles/jigsaw-diorama-map/preview.mp4) |
<!-- /gallery:videos -->

vs01 方格纸红蓝笔：一张方格草稿纸，墨水公式一步一行地写下来，蓝笔标已知和方法，红笔标所求和答案，右栏有蓝色书签（参考）、黄色便利贴（记忆点）和绿色验算卡，配合暂停卡、路线卡和随口播同步标注的矢量图。

<img src="styles/graph-paper-pen/examples/keyframes.jpg" width="100%" alt="关键帧">

## 封面风格

与 video-cover skill 的风格库同名（`03-工具与模板/video-cover/references/styles.md`），数据在 [covers/covers.json](covers/covers.json)。

<!-- gallery:covers -->
| ID | 封面风格 | 代表作 | 画面 | 适合 | 状态 | 样图 |
| --- | --- | --- | --- | --- | --- | --- |
| cs01 | **档案放大镜** Archive Magnifier | Codex 进化史 | 浅灰纸面、圆角外框；左上衬线大标题 + 一行副标题 + 红色短线；右侧散落真实推文/网页截图卡，一个放大镜圈住关键句，旁边黑底小卡写一个数字 | 资讯、进化史、事件复盘 | 已登记 | <img src="covers/img/cs01.jpg" width="240"> |
| cs02 | **终端日志** Terminal Log | Codex 进化史 | 黑底琥珀色 CRT 扫描线，点阵大字标题；右侧 [ OK ] 式时间表，一行高亮 [ BREAKTHROUGH ] | 开发者、AI 工具、编程 | 已登记 | <img src="covers/img/cs02.jpg" width="240"> |
| cs03 | **案卷时间轴** Case-File Timeline | Codex 进化史 | 深色案卷板，白色无衬线标题 + 一句带年份高亮的副标题；底部年份刻度轴，截图卡用红线连到轴上的突变点 | 时间线、调查、为什么突然 | 已登记 | <img src="covers/img/cs03.jpg" width="240"> |
| cs04 | **构成主义大数字** Constructivist Big Number | Codex 进化史 | 米色纸 + 红黑两色；竖排标题、一个巨大红色数字、斜切红色色带压英文副标题；角落放 logo/截图 | 一个数字讲清的话题 | 已登记 | <img src="covers/img/cs04.jpg" width="240"> |
| cs05 | **贴纸角色花字** Sticker Cast & Shout Text | 为什么二次元语竟然是意大利语 | 放射线底；顶部描边大标题，重点词换色；3–4 个角色白边贴纸站成一排，每人身边一个斜放的描边花字 | 二次元、游戏、人物盘点 | 已登记 | （含第三方画面，仅本机） |
| cs06 | **答题大字** Quiz Big Type | Claude 与 GPT 相爱相杀 | 纯白底；顶行三个品牌色名字用圆点隔开，中间一句粗黑提问，巨大红色数字，底部一句互动问 | 对比、挑战、测验 | 已登记 | <img src="covers/img/cs06.jpg" width="240"> |
| cs07 | **产品暗场** Product in the Dark | MacBook Pro 触屏版大胆推测 | 近黑底，产品实拍/渲染占右侧并带一个黄色问号；左侧小号黄色标签 + 两行超粗白字 + 三个描边药丸标签，底部灰色型号小字 | 产品、推测、评测、教程 | 已登记 | <img src="covers/img/cs07.jpg" width="240"> |
| cs08 | **真题数据卡** Exam Data Cards | 考研数学三·重难点必考 | 深海军蓝 + 淡数学符号；青色描边胶囊写年份，两行标题（第二行金色加粗），下方三张彩色描边数据卡（大号分数 + 两行说明） | 考研、考点、数据结论 | 已登记 | <img src="covers/img/cs08.jpg" width="240"> |
| cs09 | **片中流程图** Film-Frame Flowchart<br>⭐ 考研默认 | 考研线代解题流程图 | 成片关键帧铺满下半屏，上方深色渐变压两行超大衬线标题（第二行金黄），右上一条斜放的金色横条写一句总结，左上细描边胶囊写系列/年份 | 解题流程图、知识地图、考研系列默认 | 已登记 | <img src="covers/img/cs09.jpg" width="240"> |
| cs10 | **问答大字** Question Big Type<br>别名：wolala封面、我捞捞捞封面 | 封面资产·问答大字 | AI 写实插画铺满，主体靠左、右侧压深蓝黑渐变；右侧三行粗黑描边大字（轻微斜体），白字，重点词黄、最关键一词红，结尾黄色大问号 | 知识问答、反常识「为什么」、脑洞假设 | 已登记 | <img src="covers/img/cs10.jpg" width="240"> |
| cs11 | **出镜道具** Host with Prop | 封面资产·出镜道具 | 真实摄影场景铺满，右侧压暗；2D AI 娘站左侧举道具，白色贴纸描边；白底蓝框斜标签 + 红箭头指向道具；右上红色眉标 + 两行描边大字（白/黄） | 知识科普、解题讲解 | 已登记 | <img src="covers/img/cs11.jpg" width="240"> |
| cs12 | **报纸玻璃** Newspaper & Glass | 古代有没有考研·上（样张） | 报头 + 日期线、衬线标题、一抹红，图片放圆角磨砂玻璃卡里 | 新闻解读、学术、人物致敬 | 已登记 | （含第三方画面，仅本机） |
| cs13 | **期刊红黑** Journal Red & Black | 往年真题连续考的坑·第 1 坑 | 白底、黑色衬线大字为主体，红色 = 坑和重点；顶部红线 + 栏目眉标，右侧放片中关键帧小卡和一枚红色斜章 | 考研系列、真题盘点、避坑 | 新登记 | <img src="covers/img/cs13.jpg" width="240"> |
| cs14 | **牛皮纸试卷袋** Kraft Exam Envelope | YM 考研跟背 Day 1 | 9:16 竖版；真实牛皮纸试卷袋底，绝密★启用前、衬线品牌标题 + Day N、今天的公式标签、悬念问句 + 三卷分值和占比大数字 | 竖屏日更、公式随背 | 新登记 | <img src="covers/img/cs14.jpg" width="240"> |
| cs15 | **竞赛玻璃简报** Contest Glass Brief | 5 分钟入门美赛 | 蓝白渐变光底；左上蓝色栏目眉标、右上计时胶囊 05:00；两行衬线大标题（数字蓝、第二行红）+ 红色药丸副标题；底部三张磨砂玻璃数据卡 | 大学生竞赛科普、入门速览 | 新登记 | <img src="covers/img/cs15.jpg" width="240"> |
| cs16 | **爆款封面公式** Viral Cover Formula | 我们拆了影视飓风 941 张封面 | 实景照片 + 夸张表情的绿幕抠图角色 + 一个符号（黄色 ？/！）+ 不超过 8 个字的描边大字；分层：实景 → 巨字 → 角色 → 符号 | 数码、生活实验、反常识 | 新登记 | <img src="covers/img/cs16.jpg" width="240"> |
<!-- /gallery:covers -->

## 目录

```
SKILL.md                 skill 入口（给 agent 读）
GALLERY.md               视频 + 封面风格总表（生成）
gallery/build.py         gallery 生成器：切预览、压封面、写 index.html 和各 README 表格
gallery/index.html       可视化 gallery（生成）
covers/covers.json       封面风格数据；covers/img/ 样图
styles/README.md         视频风格表
styles/_template/        新风格的 style.json 模板
styles/<slug>/
  STYLE.md               风格规范：画面、动态、声音、手法、易犯的错、讲法、制作流程
  DEMO.md                代表作：故事、结构、场次表
  style.json             元数据（id、状态、中英文名、分类、用途、预览来源、同风格工程）
  poster.jpg, preview.mp4  海报帧、12 秒无声预览（gallery 用）
  examples/              关键帧
  engine/                引擎：wy.py（统一入口）、runtime.js、theme.css、page.css、export.mjs、music.py、ASR 检查脚本
  template/              wy new 用的工程骨架
  demo/                  代表作源码（文案、ep.json、场景、图脚本）
```

## 更新 gallery

改了 `styles/*/style.json` 或 `covers/covers.json` 后运行：

```bash
python gallery/build.py          # 只补缺的预览和样图；--force 全部重切
```

预览从作者工作区（`WY_ROOT`）里的代表作成片切出，源文件不在本机时保留仓库里已有的文件。画面含影视剧、官方角色、他人截图等第三方内容的条目标 `"private": true`：预览只生成到 `gallery/_local/` 和 `gallery/local.html`（已 gitignore），公开仓库里只留文字。

## 快速开始（vs01 graph-paper-pen）

需要：Python 3.10+（numpy、scipy、Pillow）、Node 22+、ffmpeg、Chrome 或 Edge。配音和 ASR 检查还需要一个带 `speak.py` 的 GPT-SoVITS 工程和 faster-whisper（见下面的环境变量）；不配音的话，可以用 `build --est` 按字数估算时长来预览画面。

```bash
E=styles/graph-paper-pen/engine
WY_PY=python $E/wy new 我的第一期 --base ./projects   # 建工程：ep.json、文案模板、样片/、正片/
cd projects/我的第一期/*_v1
WY_PY=python ../../../$E/wy parse 正片                # 文案 → script.json
WY_PY=python ../../../$E/wy build 正片 --est          # 没有配音时按字数估时长
WY_PY=python ../../../$E/wy page 正片                 # 拼出 page.html，可以直接用浏览器打开（?t=秒 跳到某一时刻）
WY_PY=python ../../../$E/wy shots 正片 2:.9 8:.9 12:.9  # 截图拼成 sheet.jpg
```

有配音时的完整流程：`voice → asr → (pick) → build → page → shots → mix → render → stop`，见 [STYLE.md §11](styles/graph-paper-pen/STYLE.md)。

| 环境变量 | 默认值（作者机器） | 作用 |
| --- | --- | --- |
| `WY_PY` | `D:/Miniconda/envs/ag/python.exe` | 运行 wy.py 和 music.py 的 python |
| `WY_ROOT` | `D:/AI Video` | 工作区根目录，`wy new` 不带 `--base` 时建在 `<ROOT>/01-视频工程` |
| `WY_TTS` | `<ROOT>/07-音频与配音/TTS` | GPT-SoVITS 配音工程（含 `speak.py`、`run.py`，服务端口 9872） |
| `WY_TTS_PY` | `<TTS>/.venv/Scripts/python.exe` | 运行 speak.py 的 python |
| `WY_ASR_PY` | `<TTS>/GPT-SoVITS-v5/.venv/Scripts/python.exe` | 装了 faster-whisper 和 CUDA 的 python |

`ep.json` 里的 `voice` 是 TTS 工程里登记的音色 ID；代表作用的是作者本人声音的微调模型，这个模型不在本仓库里，请换成你自己有权使用的音色。

## 作为 skill 安装

把仓库克隆或建目录联接到 `.claude/skills/wysvideo`（或 `.agents/skills/wysvideo`）即可。

## 授权

代码和文档：MIT，见 [LICENSE](LICENSE)。KaTeX（`engine/lib/katex`）：MIT，© Khan Academy 和其他贡献者。代表作里引用的考研真题题干只用于讲解。预览片段（`preview.mp4`、`poster.jpg`）和封面样图（`covers/img/`）是作者作品的截取，只用于展示风格，不在 MIT 授权范围内；cs11 里的 DeepSeek娘 形象为 CC BY-NC-SA。
