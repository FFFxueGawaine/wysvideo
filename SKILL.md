---
name: wysvideo
description: 用户本人的视频风格库（wysvideo，原名 wyseduavi），用来固化做过的视频风格和封面风格。视频风格编号 vsNN、封面风格编号 csNN，按美术语言命名，gallery/index.html 可浏览全部风格的 ID、名字、预览视频和封面样图。已固化（有引擎可直接出片）：vs01「方格纸红蓝笔」graph-paper-pen（别名从零高数）——方格草稿纸、墨水公式、红蓝笔批注，一期 2–3 道考研数学真题从零跟做，代表作《导数定义大题从 0 跟做》。已登记 vs02–vs11（暗底推导板、暗底网格图解、深蓝彩条数据卡、雾面玻璃简报、米纸玻璃数据、实拍素材逐句剪、白棚实物3D 等）和封面 cs01–cs16。触发：wysvideo、wyseduavi、风格 gallery、有哪些视频风格/封面风格、vs01、cs09、方格纸红蓝笔、graph-paper-pen、从零高数、从 0 跟做、做一期考研数学讲题视频、按某某风格做、按导数定义那期的风格做、登记/固化一个新风格。不用于：杂谈视频的具体制作（zatan-video）、产品宣传片制作（video-shotcraft / motion-engineering）、封面的具体制作（video-cover）或简介（video-intro）。
---

# wysvideo · 视频风格库

总览：[GALLERY.md](GALLERY.md) / `gallery/index.html`；视频风格表 [styles/README.md](styles/README.md)；封面风格表 [covers/README.md](covers/README.md)。

编号：视频风格 `vsNN`、封面风格 `csNN`，一经分配不改、不复用。状态：`engine` 已固化（下面整套文件齐全）/ `registered` 已登记（多期在用，只有 style.json + 一页风格卡 STYLE.md）/ `oneoff` 一次性。封面风格名与 video-cover 的 `references/styles.md` 保持一致。

已固化风格是 `styles/<slug>/` 下的一组文件：

| 文件 | 内容 |
| --- | --- |
| `STYLE.md` | 风格规范：§1–9 画面、动态、声音、手法和易犯的错（每一期都适用），§10 讲法，§11 制作流程。**动手前完整读一遍。** |
| `DEMO.md` | 代表作的故事、结构和场次表。只作参考，不照搬。 |
| `style.json` | 中英文名、别名、分类、用途 |
| `poster.jpg`、`examples/` | 海报帧和关键帧拼图 |
| `engine/` | 共用引擎，入口 `wy` / `wy.cmd`。各期工程不复制脚本，直接调用这里 |
| `template/` | `wy new` 用的新工程骨架 |
| `demo/` | 代表作的源码（文案、ep.json、场景、图脚本） |

## 用法

1. 用户点名风格（中文名、slug 或别名都行）就用那个；没点名、内容是考研数学讲题，默认用 `graph-paper-pen`。
2. 先读 `STYLE.md`，再看 `poster.jpg` 和 `examples/`，照代表作的样子做，不另起一套视觉。
3. 新建：`"D:/AI Video/03-工具与模板/wysvideo/styles/graph-paper-pen/engine/wy" new <片名>`，工程建在 `01-视频工程/<片名>/<日期>_v1`。之后在期目录下按 STYLE.md §11 走。
4. 三个关卡（文案 → 样片 → 正片渲染前）都停下来给用户确认；配音和渲染正片前先问用户。
5. 作者工作区的固定要求：每期加系列片头片尾（`03-工具与模板/系列片头片尾`）；封面用 video-cover「片中流程图」16:9 + 4:3；简介用 video-intro。
6. 用户提出风格层面的新要求（“以后都这样”），就改 `STYLE.md`，引擎和模板一起改；只针对某一期的要求，记在那一期的 README。

## 用户点名一个已登记（未固化）的风格

先读 `styles/<slug>/STYLE.md` 风格卡和 style.json 的 `projects_cn`，打开代表作工程（作者工作区 `01-视频工程/<工程>`）的 style-guide / page.html / 引擎脚本，照代表作做；新一期放 `01-视频工程/<片名>/<日期>_v1`。用户说“固化/以后都这样做”时，按下面「加新风格」把它升级为已固化。

## 更新 gallery

改了任何 `style.json` 或 `covers/covers.json` 后运行 `D:/Miniconda/envs/ag/python.exe gallery/build.py`（`--force` 重切全部预览），再提交推送。画面含影视剧、官方角色、真人、他人截图的条目设 `"private": true`，预览只进 gitignore 的 `gallery/_local/`。

## 加新风格

1. 找到代表作工程，用美术语言起名（媒介 + 笔触，例如“方格纸红蓝笔”），定一个英文 slug 和下一个空闲的 `vsNN`，先请用户确认。只登记不固化时，建 `style.json`（status registered/oneoff，填 preview.src 和 start）+ 一页 STYLE.md 风格卡，跑 build.py 即可。
2. 复制 `styles/_template/style.json`，建 `styles/<slug>/`：把代表作的通用脚本抽成 `engine/`（参数放 ep.json），写 `STYLE.md`（章节编号和 graph-paper-pen 保持一致）和 `DEMO.md`，做 `template/`，从成片截 `poster.jpg` 和 `examples/`。
3. 用代表作验证：用新引擎重建它的页面，与原成片同一时刻的帧逐像素对比，完全一致才算完成。
4. 把 style.json 的 status 改为 engine，跑 build.py（风格表和 gallery 自动更新），并更新本文件的 description。

## 加新封面风格

在 `covers/covers.json` 末尾加一条（下一个 `csNN`，src 指向代表作封面），同时在 video-cover 的 `references/styles.md` 登记同名一行，跑 build.py。
