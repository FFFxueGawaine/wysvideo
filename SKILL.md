---
name: wyseduavi
description: 用户本人的教育类视频风格库（wyseduavi）。风格按美术语言命名，每个风格有一份规范（画面、声音、讲法、流程）、可以直接运行的渲染引擎、新工程模板和代表作。当前风格：01「方格纸红蓝笔」graph-paper-pen（别名：从零高数）——方格草稿纸、墨水公式、红蓝笔批注、书签和便利贴卡片，一期 2–3 道考研数学真题从零跟做，生活例子 + 一句主线，暂停卡、路线卡，本人声音 0.9 倍速；代表作《导数定义大题从 0 跟做》。触发：wyseduavi、方格纸红蓝笔、graph-paper-pen、从零高数、从 0 跟做、做一期考研数学讲题视频、按导数定义那期的风格做、高数大题跟做、新建一期跟做视频。不用于：故事/史话类考研视频、杂谈视频（zatan-video）、产品宣传片（video-shotcraft / motion-engineering）、只做封面（video-cover）或简介（video-intro）。
---

# wyseduavi · 教育视频风格库

风格表：[styles/README.md](styles/README.md)。每个风格是 `styles/<slug>/` 下的一组文件：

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
3. 新建：`"D:/AI Video/03-工具与模板/wyseduavi/styles/graph-paper-pen/engine/wy" new <片名>`，工程建在 `01-视频工程/<片名>/<日期>_v1`。之后在期目录下按 STYLE.md §11 走。
4. 三个关卡（文案 → 样片 → 正片渲染前）都停下来给用户确认；配音和渲染正片前先问用户。
5. 作者工作区的固定要求：每期加系列片头片尾（`03-工具与模板/系列片头片尾`）；封面用 video-cover「片中流程图」16:9 + 4:3；简介用 video-intro。
6. 用户提出风格层面的新要求（“以后都这样”），就改 `STYLE.md`，引擎和模板一起改；只针对某一期的要求，记在那一期的 README。

## 加新风格

1. 找到代表作工程，用美术语言起名（媒介 + 笔触，例如“方格纸红蓝笔”），定一个英文 slug，先请用户确认。
2. 复制 `styles/_template/style.json`，建 `styles/<slug>/`：把代表作的通用脚本抽成 `engine/`（参数放 ep.json），写 `STYLE.md`（章节编号和 graph-paper-pen 保持一致）和 `DEMO.md`，做 `template/`，从成片截 `poster.jpg` 和 `examples/`。
3. 用代表作验证：用新引擎重建它的页面，与原成片同一时刻的帧逐像素对比，完全一致才算完成。
4. 在 `styles/README.md` 加一行，并更新 README.md 和本文件的 description。
