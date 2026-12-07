# wyseduavi

教育类视频风格库，可直接作为 Claude Code / Codex 的 skill 使用。每个风格有一份风格规范、可以运行的渲染引擎、新工程模板和代表作，用代码逐帧渲染出 1920×1080 的讲题视频。

<img src="styles/graph-paper-pen/poster.jpg" width="100%" alt="方格纸红蓝笔《导数定义大题从 0 跟做》">

## 风格

| # | 风格 | 代表作 | 适用 |
| --- | --- | --- | --- |
| 01 | [方格纸红蓝笔 Graph Paper & Red-Blue Pen](styles/graph-paper-pen/STYLE.md)（`graph-paper-pen`，别名：从零高数） | 《导数定义大题从 0 跟做》9:02 | 真题跟做、零基础数学课、逐步推导 |

方格纸红蓝笔：一张方格草稿纸，墨水公式一步一行地写下来，蓝笔标已知和方法，红笔标所求和答案，右栏有蓝色书签（参考）、黄色便利贴（记忆点）和绿色验算卡，配合暂停卡、路线卡和随口播同步标注的矢量图。

<img src="styles/graph-paper-pen/examples/keyframes.jpg" width="100%" alt="关键帧">

## 目录

```
SKILL.md                 skill 入口（给 agent 读）
styles/README.md         风格表
styles/_template/        新风格的 style.json 模板
styles/<slug>/
  STYLE.md               风格规范：画面、动态、声音、手法、易犯的错、讲法、制作流程
  DEMO.md                代表作：故事、结构、场次表
  style.json             元数据（中英文名、分类、用途）
  poster.jpg, examples/  海报帧、关键帧
  engine/                引擎：wy.py（统一入口）、runtime.js、theme.css、page.css、export.mjs、music.py、ASR 检查脚本
  template/              wy new 用的工程骨架
  demo/                  代表作源码（文案、ep.json、场景、图脚本）
```

## 快速开始（graph-paper-pen）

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

把仓库克隆或建目录联接到 `.claude/skills/wyseduavi`（或 `.agents/skills/wyseduavi`）即可。

## 授权

代码和文档：MIT，见 [LICENSE](LICENSE)。KaTeX（`engine/lib/katex`）：MIT，© Khan Academy 和其他贡献者。代表作里引用的考研真题题干只用于讲解。
