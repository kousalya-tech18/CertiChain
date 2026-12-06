"""3D animated CertiChain home banner (pure CSS 3D - works inside st.html, no JS needed)."""
import random
from urllib.parse import quote


def _uri(svg):
    return "data:image/svg+xml;utf8," + quote(svg)


def _net_uri():
    N = dict(A=(130, 70), B=(870, 70), C=(500, 35), D=(50, 300), E=(950, 300), F=(170, 470),
             G=(830, 470), H=(255, 150), I=(745, 150), J=(300, 330), K=(700, 330), L=(500, 230))
    edges = "AH AC AD AJ BI BC BE BK CH CI CL HJ IK DJ EK JF KG DF EG AL BL JL KL".split()
    lines = "".join(f"<line x1='{N[a][0]}' y1='{N[a][1]}' x2='{N[b][0]}' y2='{N[b][1]}'/>" for a, b in edges)
    nodes = "".join(f"<circle cx='{x}' cy='{y}' r='4.5'/>" for k, (x, y) in N.items() if k != "L")
    return _uri(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 560'><style>"
        ".l{stroke:#e7f5ed;stroke-opacity:.5;stroke-width:1.3}"
        ".p{stroke:#7dffd0;stroke-width:2.6;stroke-linecap:round;stroke-dasharray:8 90;animation:m 3.2s linear infinite}"
        ".n{fill:#e7f5ed;animation:b 2.4s ease-in-out infinite}"
        "@keyframes m{to{stroke-dashoffset:-98}}@keyframes b{50%{opacity:.35}}</style>"
        f"<g class='l' fill='none'>{lines}</g><g class='p' fill='none'>{lines}</g><g class='n'>{nodes}</g></svg>")


def _wave_uri(dy, op):
    return _uri(
        "<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 300' preserveAspectRatio='none'>"
        f"<path d='M-20 {200+dy} C 140 {60+dy}, 300 {40+dy}, 430 {130+dy} S 600 {220+dy}, 700 {110+dy} "
        f"S 900 {40+dy}, 1020 {160+dy}' fill='none' stroke='#36e6a0' stroke-opacity='{op}' stroke-width='3.2' "
        "stroke-linecap='round' stroke-dasharray='0.1 7' vector-effect='non-scaling-stroke'/></svg>")


def _lock(n, step):
    """Padlock built from stacked slices -> real 3D thickness."""
    back, front = (24, 118, 92), (231, 245, 237)
    out = []
    for i in range(n):
        t = i / (n - 1)
        c = "rgb(%d,%d,%d)" % tuple(round(b + (f - b) * t ** 1.6) for b, f in zip(back, front))
        z = (i - (n - 1)) * step
        key = "<span class='h3-kh'></span><span class='h3-ks'></span>" if i == n - 1 else ""
        out.append(f"<span class='h3-sl' style='--c:{c};transform:translateZ({z:.2f}em)'>"
                   f"<span class='h3-sh'></span><span class='h3-bd'></span>{key}</span>")
    return "".join(out)


def css():
    c = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;800&display=swap');
.h3-banner{position:relative;width:100%;height:100vh;min-height:520px;overflow:hidden;
 perspective:1100px;perspective-origin:50% 42%;
 background:radial-gradient(circle at 50% 28%,#021014 0%,transparent 45%),
  radial-gradient(circle at 12% 16%,#0b6b5266 0%,transparent 40%),
  radial-gradient(circle at 88% 85%,#0a8f6a88 0%,transparent 45%),
  linear-gradient(160deg,#03161a,#021a17 55%,#003a2c);}
.h3-banner *{box-sizing:border-box}
.h3-scene{position:absolute;inset:0;transform-style:preserve-3d;animation:h3-cam 12s ease-in-out infinite alternate}
@keyframes h3-cam{from{transform:rotateY(-6deg) rotateX(2deg)}to{transform:rotateY(6deg) rotateX(-1.5deg)}}

.h3-keys{position:absolute;left:0;right:0;bottom:0;height:45%;opacity:.12;
 background:repeating-linear-gradient(90deg,#36e6a0 0 40px,transparent 40px 50px),repeating-linear-gradient(0deg,transparent 0 34px,#061a20 34px 44px);
 -webkit-mask-image:linear-gradient(to top,#000,transparent);mask-image:linear-gradient(to top,#000,transparent)}
.h3-net{position:absolute;inset:-14% -10%;background:url("__NET__") center/cover no-repeat;
 transform:translateZ(-340px);animation:h3-drift 9s ease-in-out infinite alternate}
@keyframes h3-drift{from{transform:translateZ(-340px) translateX(-18px)}to{transform:translateZ(-340px) translateX(18px)}}

.h3-st{position:absolute;bottom:30%;width:2px;transform:translateZ(var(--z));
 background:linear-gradient(to top,rgba(54,230,160,0),rgba(54,230,160,.85));animation:h3-bob ease-in-out infinite alternate}
.h3-st::after{content:"";position:absolute;top:-5px;left:-4px;width:10px;height:10px;border-radius:50%;
 background:#2af5b0;box-shadow:0 0 12px 3px rgba(42,245,176,.7)}
@keyframes h3-bob{from{transform:translateZ(var(--z)) translateY(-16px)}to{transform:translateZ(var(--z)) translateY(18px)}}

.h3-floor{position:absolute;left:-30%;right:-30%;bottom:-8%;height:62%;transform-origin:50% 100%;
 transform:translateZ(-60px) rotateX(74deg);opacity:.6;
 background:radial-gradient(circle,#36e6a0 0 1.8px,transparent 2.4px) 0 0/30px 30px;
 -webkit-mask-image:linear-gradient(to top,#000 30%,transparent);mask-image:linear-gradient(to top,#000 30%,transparent);
 animation:h3-flow 2.4s linear infinite}
@keyframes h3-flow{to{background-position:0 30px}}
.h3-wv{position:absolute;left:-10%;right:-10%;bottom:7%;height:34%;background-size:100% 100%;background-repeat:no-repeat;
 transform:translateZ(var(--z));animation:h3-wave 5s ease-in-out infinite alternate;animation-delay:var(--d)}
@keyframes h3-wave{from{transform:translateZ(var(--z)) translateY(0) scaleY(1)}to{transform:translateZ(var(--z)) translateY(-24px) scaleY(1.2)}}
.h3-orb{position:absolute;border-radius:50%;transform:translateZ(var(--z));
 background:radial-gradient(circle,rgba(125,255,208,.95),rgba(25,230,161,.4) 35%,transparent 70%);
 animation:h3-pulse 3.6s ease-in-out infinite alternate;animation-delay:var(--d)}
@keyframes h3-pulse{from{opacity:.45;transform:translateZ(var(--z)) scale(.8)}to{opacity:1;transform:translateZ(var(--z)) scale(1.25)}}

.h3-bin{position:absolute;top:34%;color:rgba(231,245,237,.2);font:800 clamp(30px,3.2vw,56px)/1.05 'Poppins',sans-serif;
 letter-spacing:3px;text-shadow:0 0 18px rgba(54,230,160,.5)}
.h3-bl{left:11%;animation:h3-binl 6s ease-in-out infinite alternate}
.h3-br{right:11%;animation:h3-binr 6s ease-in-out infinite alternate}
@keyframes h3-binl{from{transform:translateZ(40px) rotateY(32deg) translateY(-8px)}to{transform:translateZ(120px) rotateY(12deg) translateY(10px)}}
@keyframes h3-binr{from{transform:translateZ(40px) rotateY(-32deg) translateY(10px)}to{transform:translateZ(120px) rotateY(-12deg) translateY(-8px)}}

.h3-lk{position:relative;width:10em;height:12em;transform-style:preserve-3d}
.h3-sl{position:absolute;inset:0;display:block}
.h3-sh{position:absolute;left:1.9em;top:0;width:6.2em;height:7em;display:block;border:1.2em solid var(--c);border-bottom:0;border-radius:3.1em 3.1em 0 0}
.h3-bd{position:absolute;left:0;bottom:0;width:10em;height:7.4em;display:block;border-radius:1.1em;background:var(--c)}
.h3-kh{position:absolute;left:4.1em;top:6.2em;width:1.8em;height:1.8em;border-radius:50%;background:#0b4a3a}
.h3-ks{position:absolute;left:4.45em;top:7.4em;width:1.1em;height:2.8em;border-radius:.4em;background:#0b4a3a}

.h3-hub{position:absolute;left:50%;top:44%;width:0;height:0;transform-style:preserve-3d;
 font-size:min(1.28vw,2.5vh);animation:h3-hover 6s ease-in-out infinite alternate}
@keyframes h3-hover{from{transform:translateZ(60px) translateY(-1.2em)}to{transform:translateZ(120px) translateY(1.2em)}}
.h3-lkw{position:absolute;left:-5em;top:-6em;width:10em;height:12em;transform-style:preserve-3d;animation:h3-spin 9s ease-in-out infinite alternate}
@keyframes h3-spin{from{transform:rotateY(-38deg) rotateX(-6deg)}to{transform:rotateY(38deg) rotateX(4deg)}}
.h3-glow{position:absolute;left:-18em;top:-18em;width:36em;height:36em;border-radius:50%;
 background:radial-gradient(circle,rgba(54,230,160,.4),transparent 62%);transform:translateZ(-5em)}
.h3-ring{position:absolute;border-radius:50%;border:.2em dotted rgba(54,230,160,.8)}
.h3-ring::after{content:"";position:absolute;top:-.6em;left:calc(50% - .6em);width:1.2em;height:1.2em;border-radius:50%;
 background:#2af5b0;box-shadow:0 0 1.2em .3em rgba(42,245,176,.8)}
.h3-r1{left:-15em;top:-15em;width:30em;height:30em;animation:h3-o1 14s linear infinite}
.h3-r2{left:-19em;top:-19em;width:38em;height:38em;animation:h3-o2 20s linear infinite}
.h3-r3{left:-11em;top:-11em;width:22em;height:22em;border-style:solid;border-color:rgba(231,245,237,.35);animation:h3-o3 10s linear infinite}
@keyframes h3-o1{from{transform:rotateX(72deg) rotateZ(0)}to{transform:rotateX(72deg) rotateZ(360deg)}}
@keyframes h3-o2{from{transform:rotateY(74deg) rotateX(12deg) rotateZ(0)}to{transform:rotateY(74deg) rotateX(12deg) rotateZ(-360deg)}}
@keyframes h3-o3{from{transform:rotateX(72deg) rotateZ(360deg)}to{transform:rotateX(72deg) rotateZ(0)}}

.h3-sm{position:absolute;width:10em;height:12em;font-size:clamp(4px,.42vw,8px);transform-style:preserve-3d;
 transform:translate(-50%,-50%) translateZ(var(--z));animation:h3-fl 5s ease-in-out infinite alternate;animation-delay:var(--d)}
@keyframes h3-fl{from{transform:translate(-50%,-50%) translateZ(var(--z)) rotateY(-30deg) translateY(-12px)}
 to{transform:translate(-50%,-50%) translateZ(var(--z)) rotateY(30deg) translateY(14px)}}

.h3-brand{position:absolute;top:72px;right:48px;z-index:6;background:#0a3e33;border:1px solid #17634c;color:#36e6a0;
 padding:6px 20px;border-radius:16px;font:800 15px 'Poppins','Segoe UI',sans-serif;letter-spacing:.5px;
 box-shadow:0 0 22px rgba(54,230,160,.35);animation:h3-glowb 3s ease-in-out infinite alternate}
@keyframes h3-glowb{to{box-shadow:0 0 36px rgba(54,230,160,.75)}}
.h3-cap{position:absolute;left:50%;bottom:118px;z-index:6;width:max-content;max-width:86%;text-align:center;
 transform:translateX(-50%);animation:h3-capf 4s ease-in-out infinite alternate}
@keyframes h3-capf{from{transform:translateX(-50%) translateY(0)}to{transform:translateX(-50%) translateY(-8px)}}
.h3-c1{display:block;color:#e7f5ed;font:600 clamp(11px,1.05vw,16px) 'Poppins','Segoe UI',sans-serif;letter-spacing:.38em;text-transform:uppercase;margin-bottom:8px}
.h3-c2{display:block;font:800 clamp(20px,2.6vw,40px)/1.15 'Poppins','Segoe UI',sans-serif;
 background:linear-gradient(90deg,#43e6a4,#d9ffee 50%,#36e6a0);background-size:200% 100%;
 -webkit-background-clip:text;background-clip:text;-webkit-text-fill-color:transparent;color:transparent;
 filter:drop-shadow(0 0 14px rgba(54,230,160,.45));animation:h3-shine 5s linear infinite}
@keyframes h3-shine{to{background-position:200% 0}}
.h3-line{width:110px;height:3px;border-radius:3px;margin:12px auto 0;background:linear-gradient(90deg,transparent,#36e6a0,transparent)}
@media (max-width:700px){.h3-bin{display:none}.h3-brand{right:16px}.h3-cap{padding:0 16px}}
@media (prefers-reduced-motion:reduce){.h3-banner *{animation:none!important}}
</style>"""
    return c.replace("__NET__", _net_uri())


def html():
    r = random.Random(7)
    stems = ""
    for _ in range(36):
        x = r.uniform(2, 98)
        mid = 36 < x < 64
        h = r.uniform(10, 32) if mid else r.uniform(18, 50)
        stems += (f"<span class='h3-st' style='left:{x:.1f}%;height:{h:.0f}vh;opacity:{0.3 if mid else 1};"
                  f"--z:{r.randint(-420, 160)}px;animation-duration:{r.uniform(4, 8):.1f}s;"
                  f"animation-delay:-{r.uniform(0, 8):.1f}s'></span>")

    waves = "".join(
        f"<div class='h3-wv' style='background-image:url(\"{_wave_uri(dy, op)}\");--z:{z}px;--d:-{d}s'></div>"
        for dy, op, z, d in [(0, .85, -220, 0), (25, .6, -140, 1.2), (50, .45, -60, 2.4), (75, .3, 30, 3.6)])

    orbs = "".join(
        f"<span class='h3-orb' style='left:{x}%;top:{y}%;width:{s}vw;height:{s}vw;--z:{z}px;--d:-{i*.7:.1f}s'></span>"
        for i, (x, y, s, z) in enumerate([(4, 74, 4, -80), (12, 90, 5, 40), (30, 82, 3.4, -150), (50, 94, 6, 60),
                                          (66, 84, 5, -40), (82, 90, 3.2, 90), (92, 76, 4, -120), (40, 70, 2.4, -200)]))

    small = "".join(
        f"<div class='h3-sm' style='left:{x}%;top:{y}%;--z:{z}px;--d:-{d}s'><div class='h3-lk'>{_lock(6, .5)}</div></div>"
        for x, y, z, d in [(25.5, 27, 160, 0), (74.5, 27, 160, 1.5), (30, 62, -20, 3), (70, 62, -20, 4.5)])

    return (
        "<div class='h3-banner'><div class='h3-scene'>"
        "<div class='h3-keys'></div><div class='h3-net'></div>" + stems +
        "<div class='h3-floor'></div>" + waves + orbs +
        "<div class='h3-bin h3-bl'>1011<br>0110</div><div class='h3-bin h3-br'>0100<br>1000</div>"
        "<div class='h3-hub'><div class='h3-glow'></div><div class='h3-ring h3-r1'></div>"
        "<div class='h3-ring h3-r2'></div><div class='h3-ring h3-r3'></div>"
        f"<div class='h3-lkw'><div class='h3-lk'>{_lock(10, .36)}</div></div></div>" + small +
        "</div><div class='h3-brand'>CertiChain</div>"
        "<div class='h3-cap'><span class='h3-c1'>Blockchain-Verified Certificates</span>"
        "<span class='h3-c2'>Securing the Future of<br>Academic Record Management</span>"
        "<div class='h3-line'></div></div></div>")