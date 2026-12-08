"""wysvideo gallery 生成器。

读 styles/*/style.json（视频风格 vsNN）和 covers/covers.json（封面风格 csNN）：
  1. 视频风格：从代表作成片切 12 秒无声预览 styles/<slug>/preview.mp4（720p），没有 poster.jpg 时截一帧；
  2. 封面风格：把代表作封面压成 covers/img/<id>.jpg（宽 960）；
  3. 生成 gallery/index.html（可直接用浏览器打开，也可用 GitHub Pages）、GALLERY.md，
     并把 README.md / styles/README.md / covers/README.md 里 <!-- gallery:* --> 标记之间的表格换成最新的。

素材路径都相对工作区根目录 WY_ROOT（默认 D:/AI Video）。源文件不在本机时跳过该项、保留仓库里已有的文件。
标了 "private": true 的条目（画面含影视剧等第三方内容）不复制进仓库，只出现在 gallery/local.html（已 gitignore）。

用法：python gallery/build.py [--force]   # --force 重新切预览、重新压图
"""
import html
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROOT = Path(os.environ.get("WY_ROOT", "D:/AI Video"))
FORCE = "--force" in sys.argv
PREVIEW_SEC = 12

STATUS_V = {"engine": ("已固化", "有引擎和模板，可直接出新一期"), "registered": ("已登记", "多期在用，有代表作和画面规范，引擎待抽取"),
            "oneoff": ("一次性", "只做过一期，先登记备查")}
STATUS_C = {"registered": ("已登记", "已在 video-cover 风格库"), "new": ("新登记", "项目里总结过，本次收进风格库")}


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])
    return r.stdout


def src_path(rel):
    p = Path(rel)
    return p if p.is_absolute() else ROOT / rel


def load_styles():
    out = []
    for f in sorted((REPO / "styles").glob("*/style.json")):
        if f.parent.name.startswith("_"):
            continue
        s = json.loads(f.read_text(encoding="utf-8"))
        s["_dir"] = f.parent
        out.append(s)
    out.sort(key=lambda s: s.get("id", "vs99"))
    return out


def make_preview(s):
    # 含第三方画面的风格：预览和海报放 gallery/_local/<slug>/（gitignore），只给 local.html 用
    d = REPO / "gallery" / "_local" / s["slug"] if s.get("private") else s["_dir"]
    d.mkdir(parents=True, exist_ok=True)
    s["_media"] = d
    pv = s.get("preview") or {}
    src = src_path(pv["src"]) if pv.get("src") else None
    out = d / "preview.mp4"
    if src and src.exists() and (FORCE or not out.exists()):
        vf = "scale=-2:720" if not s.get("vertical") else "scale=720:-2"
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(pv.get("start", 0)), "-i", str(src), "-t", str(pv.get("dur", PREVIEW_SEC)),
             "-an", "-vf", vf + ",fps=30", "-c:v", "libx264", "-crf", "28", "-preset", "slow", "-pix_fmt", "yuv420p",
             "-movflags", "+faststart", str(out)])
        print("  preview", out.relative_to(REPO), f"{out.stat().st_size / 1e6:.1f} MB")
    poster = d / "poster.jpg"
    if src and src.exists() and (FORCE and s.get("status") != "engine" or not poster.exists()):
        t = s.get("frame_sec", pv.get("start", 0) + 3)
        run(["ffmpeg", "-y", "-v", "error", "-ss", str(t), "-i", str(src), "-frames:v", "1", "-vf", "scale=-2:720", "-q:v", "3", str(poster)])
        print("  poster ", poster.relative_to(REPO))
    if not poster.exists() and pv.get("poster_src") and src_path(pv["poster_src"]).exists():
        from PIL import Image
        im = Image.open(src_path(pv["poster_src"])).convert("RGB")
        im.thumbnail((1280, 1280))
        im.save(poster, quality=85)
        print("  poster ", poster.relative_to(REPO), "(from image)")
    s["_preview"] = out.exists()
    s["_poster"] = poster.exists()


def shrink(src, dst):
    from PIL import Image
    im = Image.open(src).convert("RGB")
    im.thumbnail((960, 960))
    dst.parent.mkdir(parents=True, exist_ok=True)
    im.save(dst, quality=82, optimize=True)


def make_covers(covers):
    img = REPO / "covers" / "img"
    for c in covers:
        items = [(c["src"], img / f"{c['id']}.jpg")] + [(v["src"], img / f"{c['id']}_{i + 1}.jpg") for i, v in enumerate(c.get("variants", []))]
        c["_imgs"] = []
        for rel, dst in items:
            src = src_path(rel)
            if c.get("private"):
                if dst.exists():
                    dst.unlink()
                c["_imgs"].append(None)
                continue
            if src.exists() and (FORCE or not dst.exists()):
                shrink(src, dst)
                print("  cover  ", dst.relative_to(REPO))
            c["_imgs"].append(dst.relative_to(REPO).as_posix() if dst.exists() else None)


# ---------- markdown ----------

def md_styles(styles, base):
    rows = ["| ID | 风格 | 分类 | 代表作 | 状态 | 预览 |", "| --- | --- | --- | --- | --- | --- |"]
    for s in styles:
        rel = os.path.relpath(s["_dir"], base).replace("\\", "/")
        name = f"**{s['cn']}** {s['en']}<br>`{s['slug']}`" + (f"（{'、'.join(s['alias_cn'])}）" if s.get("alias_cn") else "")
        doc = f"[{name}]({rel}/STYLE.md)" if (s["_dir"] / "STYLE.md").exists() else name
        film = f"《{s['film_cn']}》" + (f" {int(s['dur'] // 60)}:{int(s['dur'] % 60):02d}" if s.get("dur") else "")
        if s.get("private"):
            pv = "（含第三方画面，仅本机）"
        elif s["_poster"] and s["_preview"]:
            pv = f"[<img src=\"{rel}/poster.jpg\" width=\"240\">]({rel}/preview.mp4)"
        elif s["_poster"]:
            pv = f"<img src=\"{rel}/poster.jpg\" width=\"240\">"
        else:
            pv = "—"
        rows.append(f"| {s['id']} | {doc} | {s.get('category_cn', '')} | {film} | {STATUS_V[s.get('status', 'registered')][0]} | {pv} |")
    return "\n".join(rows)


def md_covers(covers, base):
    rows = ["| ID | 封面风格 | 代表作 | 画面 | 适合 | 状态 | 样图 |", "| --- | --- | --- | --- | --- | --- | --- |"]
    for c in covers:
        im = c["_imgs"][0]
        pic = f"<img src=\"{os.path.relpath(REPO / im, base).replace(chr(92), '/')}\" width=\"240\">" if im else "（含第三方画面，仅本机）"
        name = f"**{c['cn']}** {c['en']}" + (f"<br>别名：{'、'.join(c['alias_cn'])}" if c.get("alias_cn") else "") + ("<br>⭐ 考研默认" if c.get("default") else "")
        rows.append(f"| {c['id']} | {name} | {c['film_cn']} | {c['look_cn']} | {'、'.join(c['fit_cn'])} | {STATUS_C[c['status']][0]} | {pic} |")
    return "\n".join(rows)


def replace_block(path, key, body):
    if not path.exists():
        return
    t = path.read_text(encoding="utf-8")
    pat = re.compile(rf"(<!-- gallery:{key} -->).*?(<!-- /gallery:{key} -->)", re.S)
    if not pat.search(t):
        print("  (no marker", key, "in", path.relative_to(REPO).as_posix() + ")")
        return
    path.write_text(pat.sub(lambda m: m.group(1) + "\n" + body + "\n" + m.group(2), t), encoding="utf-8")


# ---------- html ----------

def esc(x):
    return html.escape(str(x), quote=True)


def html_page(styles, covers, local=False):
    def rel(p):  # 仓库内文件，相对 gallery/
        return "../" + p

    vcards = []
    for s in styles:
        d = s["_dir"].relative_to(REPO).as_posix()
        md = s["_media"].relative_to(REPO).as_posix()
        st, st_tip = STATUS_V[s.get("status", "registered")]
        hidden = s.get("private") and not local
        poster = rel(md + "/poster.jpg") if s["_poster"] and not hidden else ""
        video = rel(md + "/preview.mp4") if s["_preview"] and not hidden else ""
        doc = rel(d + "/STYLE.md") if (s["_dir"] / "STYLE.md").exists() else ""
        nomedia = "含第三方画面<br>预览只在本机 local.html" if hidden else "暂无预览"
        tags = "".join(f"<li>{esc(u)}</li>" for u in s.get("uses_cn", []))
        alias = f"<span class=alias>别名 {esc('、'.join(s['alias_cn']))}</span>" if s.get("alias_cn") else ""
        projects = s.get("projects_cn", [])
        vcards.append(f"""
<article class="card v{' vert' if s.get('vertical') else ''}" data-kind="video" data-status="{esc(s.get('status', 'registered'))}" data-video="{esc(video)}" data-poster="{esc(poster)}">
  <div class=media>{f'<img loading=lazy src="{esc(poster)}" alt="">' if poster else f'<div class=nomedia>{nomedia}</div>'}{'<video muted loop playsinline preload=none></video><span class=play>▶ 预览</span>' if video else ''}</div>
  <div class=meta>
    <div class=row><span class=id>{esc(s['id'])}</span><span class="st st-{esc(s.get('status', 'registered'))}" title="{esc(st_tip)}">{st}</span><span class=cat>{esc(s.get('category_cn', ''))}</span></div>
    <h3>{esc(s['cn'])}<small>{esc(s['en'])}</small></h3>
    <div class=slug><code>{esc(s['slug'])}</code>{alias}</div>
    <p class=line>{esc(s.get('line_cn', ''))}</p>
    <p class=film>代表作《{esc(s.get('film_cn', ''))}》{f'<span class=n>同风格 {len(projects)} 期</span>' if len(projects) > 1 else ''}</p>
    <ul class=tags>{tags}</ul>
    {f'<a class=doc href="{esc(doc)}">规范 STYLE.md →</a>' if doc else ''}
  </div>
</article>""")

    ccards = []
    for c in covers:
        st, st_tip = STATUS_C[c["status"]]
        im = c["_imgs"][0]
        if local and not im:
            im_src = "file:///" + str(src_path(c["src"])).replace("\\", "/")
        else:
            im_src = rel(im) if im else ""
        vars_ = []
        for i, v in enumerate(c.get("variants", [])):
            vi = c["_imgs"][i + 1]
            if vi:
                vars_.append(f'<img loading=lazy src="{esc(rel(vi))}" title="{esc(v["cn"])}" alt="{esc(v["cn"])}">')
        alias = f"<span class=alias>别名 {esc('、'.join(c['alias_cn']))}</span>" if c.get("alias_cn") else ""
        badge = '<span class="st st-default">考研默认</span>' if c.get("default") else ""
        ratio = c.get("ratio", "16:9 + 4:3")
        ccards.append(f"""
<article class="card c{' vert' if c.get('ratio') == '9:16' else ''}" data-kind="cover" data-status="{esc(c['status'])}">
  <div class=media>{f'<img loading=lazy src="{esc(im_src)}" alt="{esc(c["cn"])}" class=zoom>' if im_src else '<div class=nomedia>含第三方画面<br>仅在本机 gallery 显示</div>'}</div>
  <div class=meta>
    <div class=row><span class=id>{esc(c['id'])}</span><span class="st st-c{esc(c['status'])}" title="{esc(st_tip)}">{st}</span>{badge}<span class=cat>{esc(ratio)}</span></div>
    <h3>{esc(c['cn'])}<small>{esc(c['en'])}</small></h3>
    <div class=slug><code>{esc(c['slug'])}</code>{alias}</div>
    <p class=line>{esc(c['look_cn'])}</p>
    <p class=film>代表作：{esc(c['film_cn'])}</p>
    <ul class=tags>{''.join(f'<li>{esc(u)}</li>' for u in c['fit_cn'])}</ul>
    {f'<p class=note>{esc(c["note_cn"])}</p>' if c.get('note_cn') else ''}
    {f'<div class=vars>{"".join(vars_)}</div>' if vars_ else ''}
  </div>
</article>""")

    n_eng = sum(1 for s in styles if s.get("status") == "engine")
    return TEMPLATE.replace("{{VCARDS}}", "".join(vcards)).replace("{{CCARDS}}", "".join(ccards)) \
        .replace("{{NV}}", str(len(styles))).replace("{{NE}}", str(n_eng)).replace("{{NC}}", str(len(covers)))


TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>wysvideo · 风格 Gallery</title>
<style>
:root{--paper:#f5f2ea;--ink:#16202c;--sub:#5d6672;--line:#d9d4c7;--red:#b23a2e;--blue:#1f4e8c;--gold:#b8892a;--card:#fffdf8}
*{box-sizing:border-box}html{background:var(--paper);color:var(--ink)}
body{margin:0;font:15px/1.6 "Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif}
header{max-width:1320px;margin:0 auto;padding:44px 32px 8px;border-bottom:2px solid var(--ink)}
.mast{display:flex;justify-content:space-between;align-items:baseline;font-size:12px;letter-spacing:.14em;color:var(--sub);text-transform:uppercase}
h1{font:700 52px/1.1 "Noto Serif SC","Songti SC","SimSun",serif;margin:14px 0 6px}
h1 em{font-style:normal;color:var(--red)}
.dek{color:var(--sub);max-width:820px;margin:0 0 18px}
nav{max-width:1320px;margin:0 auto;padding:14px 32px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;position:sticky;top:0;background:var(--paper);z-index:5;border-bottom:1px solid var(--line)}
nav button{font:inherit;border:1px solid var(--ink);background:none;color:var(--ink);padding:5px 14px;border-radius:999px;cursor:pointer}
nav button.on{background:var(--ink);color:var(--paper)}
nav .sep{width:1px;height:22px;background:var(--line);margin:0 6px}
nav input{margin-left:auto;font:inherit;border:1px solid var(--line);background:var(--card);padding:5px 12px;border-radius:999px;width:220px}
main{max-width:1320px;margin:0 auto;padding:10px 32px 60px}
section h2{font:700 26px/1.2 "Noto Serif SC",serif;margin:30px 0 4px;display:flex;align-items:baseline;gap:12px}
section h2 span{font:13px "Noto Sans SC",sans-serif;color:var(--sub)}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:22px;margin-top:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;overflow:hidden;display:flex;flex-direction:column}
.card:hover{border-color:var(--ink)}
.media{position:relative;aspect-ratio:16/9;background:#e7e2d6;overflow:hidden}
.card.vert .media{aspect-ratio:16/9}
.media img,.media video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.card.vert .media img,.card.vert .media video{object-fit:contain;background:#2a2a2a}
.media video{opacity:0;transition:opacity .2s}.card.playing video{opacity:1}
.play{position:absolute;left:10px;bottom:10px;background:rgba(22,32,44,.82);color:#fff;font-size:12px;padding:3px 10px;border-radius:999px}
.card.playing .play{display:none}
.nomedia{position:absolute;inset:0;display:grid;place-items:center;text-align:center;color:var(--sub);font-size:13px}
.zoom{cursor:zoom-in}
.meta{padding:14px 16px 16px;display:flex;flex-direction:column;gap:6px;flex:1}
.row{display:flex;gap:6px;align-items:center;font-size:12px}
.id{font:700 13px "JetBrains Mono",Consolas,monospace;color:var(--red);letter-spacing:.04em}
.st{border-radius:999px;padding:1px 8px;border:1px solid}
.st-engine{color:#1d6b3a;border-color:#1d6b3a}.st-registered{color:var(--blue);border-color:var(--blue)}
.st-cregistered{color:var(--blue);border-color:var(--blue)}.st-cnew{color:var(--gold);border-color:var(--gold)}.st-default{color:#fff;background:var(--red);border-color:var(--red)}
.cat{margin-left:auto;color:var(--sub)}
h3{font:700 21px/1.25 "Noto Serif SC",serif;margin:2px 0 0}
h3 small{display:block;font:400 12px "Noto Sans SC",sans-serif;color:var(--sub);letter-spacing:.03em}
.slug{font-size:12px;color:var(--sub);display:flex;gap:8px;flex-wrap:wrap}
code{font:12px Consolas,monospace;background:#efeadf;padding:0 5px;border-radius:4px}
.line{margin:2px 0;color:#2c3540}
.film{margin:0;font-size:13px;color:var(--sub)}.film .n{margin-left:8px;color:var(--gold)}
.note{margin:0;font-size:12px;color:var(--red)}
.tags{list-style:none;padding:0;margin:2px 0 0;display:flex;flex-wrap:wrap;gap:5px}
.tags li{font-size:12px;background:#f0ece2;border-radius:999px;padding:1px 9px}
.doc{margin-top:auto;padding-top:6px;font-size:13px;color:var(--blue);text-decoration:none}
.vars{display:flex;gap:6px;margin-top:4px}.vars img{width:31%;border-radius:6px;border:1px solid var(--line);cursor:zoom-in}
.hide{display:none!important}
#lb{position:fixed;inset:0;background:rgba(12,16,22,.9);display:none;place-items:center;z-index:10;cursor:zoom-out}
#lb.on{display:grid}#lb img,#lb video{max-width:92vw;max-height:88vh;border-radius:8px}
footer{max-width:1320px;margin:0 auto;padding:20px 32px 40px;color:var(--sub);font-size:12px;border-top:1px solid var(--line)}
</style></head><body>
<header>
  <div class=mast><span>wysvideo · style gallery</span><span>视频风格 {{NV}} · 已固化 {{NE}} · 封面风格 {{NC}}</span></div>
  <h1>做过的风格，<em>一页</em>看完</h1>
  <p class=dek>视频风格用 <code>vsNN</code> 编号、封面风格用 <code>csNN</code> 编号，中文名按美术语言（媒介 + 笔触/色彩）起，代表作是这个风格最典型的一期。鼠标移到视频卡片上播放 12 秒无声预览，点开看大图或完整预览。</p>
</header>
<nav>
  <button data-f="all" class=on>全部</button><button data-f="video">视频风格</button><button data-f="cover">封面风格</button>
  <span class=sep></span><button data-s="engine">已固化</button><button data-s="registered">已登记</button><button data-s="oneoff">一次性</button><button data-s="new">新登记封面</button>
  <input id=q placeholder="搜索 ID / 名字 / 用途">
</nav>
<main>
  <section id=sv><h2>视频风格 <span>vs · 点卡片看完整预览</span></h2><div class=grid>{{VCARDS}}</div></section>
  <section id=sc><h2>封面风格 <span>cs · 与 video-cover 风格库同名</span></h2><div class=grid>{{CCARDS}}</div></section>
</main>
<footer>由 gallery/build.py 根据 styles/*/style.json 和 covers/covers.json 生成。改数据后重新运行即可，不要手改本页。</footer>
<div id=lb></div>
<script>
const cards=[...document.querySelectorAll('.card')],lb=document.getElementById('lb');
let F='all',S=null;
function apply(){const q=document.getElementById('q').value.trim().toLowerCase();
 cards.forEach(c=>{const ok=(F==='all'||c.dataset.kind===F)&&(!S||c.dataset.status===S)&&(!q||c.textContent.toLowerCase().includes(q));c.classList.toggle('hide',!ok)});
 document.getElementById('sv').classList.toggle('hide',F==='cover'||S==='new');document.getElementById('sc').classList.toggle('hide',F==='video'||S==='engine'||S==='oneoff');}
document.querySelectorAll('nav [data-f]').forEach(b=>b.onclick=()=>{F=b.dataset.f;document.querySelectorAll('nav [data-f]').forEach(x=>x.classList.toggle('on',x===b));apply()});
document.querySelectorAll('nav [data-s]').forEach(b=>b.onclick=()=>{S=S===b.dataset.s?null:b.dataset.s;document.querySelectorAll('nav [data-s]').forEach(x=>x.classList.toggle('on',x.dataset.s===S));apply()});
document.getElementById('q').oninput=apply;
document.querySelectorAll('.card.v').forEach(c=>{const v=c.querySelector('video');if(!v)return;
 c.onmouseenter=()=>{if(!v.src)v.src=c.dataset.video;v.currentTime=0;v.play().then(()=>c.classList.add('playing')).catch(()=>{})};
 c.onmouseleave=()=>{v.pause();c.classList.remove('playing')};
 c.querySelector('.media').onclick=()=>{lb.innerHTML='<video controls autoplay loop muted src="'+c.dataset.video+'"></video>';lb.classList.add('on')}});
document.querySelectorAll('.zoom,.vars img').forEach(i=>i.onclick=e=>{e.stopPropagation();lb.innerHTML='<img src="'+i.src+'">';lb.classList.add('on')});
lb.onclick=e=>{if(e.target.tagName!=='VIDEO'){lb.classList.remove('on');lb.innerHTML=''}};
document.onkeydown=e=>{if(e.key==='Escape'){lb.classList.remove('on');lb.innerHTML=''}};
</script></body></html>"""


def main():
    styles = load_styles()
    covers = json.loads((REPO / "covers" / "covers.json").read_text(encoding="utf-8"))
    print("video styles:", len(styles))
    for s in styles:
        make_preview(s)
    print("cover styles:", len(covers))
    make_covers(covers)

    (REPO / "gallery" / "index.html").write_text(html_page(styles, covers), encoding="utf-8")
    (REPO / "gallery" / "local.html").write_text(html_page(styles, covers, local=True), encoding="utf-8")
    g = ["# wysvideo Gallery", "",
         "可视化版本：[gallery/index.html](gallery/index.html)（克隆后用浏览器打开；视频卡片悬停播放预览）。本页由 `gallery/build.py` 生成。", "",
         f"## 视频风格（{len(styles)}）", "", md_styles(styles, REPO), "",
         f"## 封面风格（{len(covers)}）", "", md_covers(covers, REPO), ""]
    (REPO / "GALLERY.md").write_text("\n".join(g), encoding="utf-8")
    replace_block(REPO / "README.md", "videos", md_styles(styles, REPO))
    replace_block(REPO / "README.md", "covers", md_covers(covers, REPO))
    replace_block(REPO / "styles" / "README.md", "videos", md_styles(styles, REPO / "styles"))
    replace_block(REPO / "covers" / "README.md", "covers", md_covers(covers, REPO / "covers"))
    print("written gallery/index.html, gallery/local.html, GALLERY.md")


if __name__ == "__main__":
    main()
