# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""Start-up window (splash) of cm-FeedLab: a photorealistic aluminium Chaparral feed at 3.4 GHz (9 cm), the name,
the subtitle and the solver (T-Solver, openEMS) with its logo, shown while the app server starts.

Same page as mm-FeedLab's (copper) and the PRO edition's (gold), approved by Ivan on 9/12/2026. The feed is the
Chaparral 3.4 GHz of the shared geometry (FeedLab-core), rendered offline with Blender Cycles (tools/splash/);
the picture, cropped, is in feedlab/splash_img.py. The picture is
kept as a string (splash_img.IMG, WebP with alpha) so that the packages need no extra data file.
The page must keep the words «avvio in corso…»: desktop.py replaces them when the server does not start.
"""
from __future__ import annotations

import html as _html

SUBTITLE = "Illuminatori per bande centimetriche · 1.3–10 GHz"
STARTING = "avvio in corso…"

# colours of the page: aluminium with the light blue of «cm» (#8cc4f0)
THEME = {"bg1": "#182a3d", "bg2": "#0c131b", "lt": "#eef6ff", "ac": "#8cc4f0", "dk": "#4a7fae", "s1": "#b9cde0",
         "s2": "#93a8bb", "rg": "140,196,240"}

_CSS = """
html,body{margin:0;height:100%;overflow:hidden}
body{font-family:"Segoe UI",Arial,sans-serif;color:#e8e2d4;display:flex;align-items:center;justify-content:center;
 background:radial-gradient(ellipse 70% 60% at 50% 36%,@bg1@ 0%,@bg2@ 46%,#0b0d12 100%)}
.w{text-align:center;display:flex;flex-direction:column;align-items:center}
.feed{height:min(50vh,520px);width:auto;margin-bottom:1.5vh;filter:drop-shadow(0 18px 30px rgba(0,0,0,.55))}
.t{font-size:min(6.2vh,54px);font-weight:300;letter-spacing:.04em;color:#f4efe4;margin:0}
.t b{font-weight:700;letter-spacing:.08em;background:linear-gradient(180deg,@lt@ 0%,@ac@ 45%,@dk@ 100%);
 -webkit-background-clip:text;background-clip:text;color:transparent}
.s{font-size:min(2.4vh,20px);color:@s1@;margin-top:.5vh;letter-spacing:.02em}
.s i{font-style:normal;color:@ac@;font-weight:600}
.sv{display:flex;gap:28px;margin-top:3.4vh}
.c{display:flex;flex-direction:column;align-items:center;gap:8px}
.lg{background:#f7f5f0;border-radius:12px;height:min(8.6vh,80px);width:min(27vh,250px);display:flex;align-items:center;
 justify-content:center;box-shadow:0 6px 18px rgba(0,0,0,.45),inset 0 0 0 1px rgba(@rg@,.55)}
.lg img{max-height:84%;max-width:88%}
.lg img.oe{transform:scale(1.9)}
.n{font-size:min(2.1vh,17px);font-weight:700;letter-spacing:.14em;color:@ac@}
.n span{display:block;font-size:.72em;font-weight:400;letter-spacing:.06em;color:@s2@;margin-top:2px}
.st{margin-top:3.6vh;font-size:min(1.9vh,15px);opacity:.75}
.bar{width:220px;height:2px;margin:10px auto 0;background:rgba(@rg@,.18);overflow:hidden;border-radius:2px}
.bar div{width:35%;height:100%;background:linear-gradient(90deg,transparent,@ac@,transparent);animation:m 1.6s ease-in-out infinite}
@keyframes m{0%{transform:translateX(-110%)}100%{transform:translateX(330%)}}
"""


def css(theme: dict | None = None) -> str:
    out = _CSS
    for k, v in (theme or THEME).items():
        out = out.replace(f"@{k}@", v)
    return out


def title_html(name: str) -> str:
    """«cm-FeedLab» → «<b>cm</b>-FeedLab» (the band prefix coloured)."""
    pre, dash, rest = name.partition("-")
    return f"<b>{_html.escape(pre)}</b>{dash}{_html.escape(rest)}" if dash else _html.escape(name)


def solver_card(logo_uri: str, name: str, sub: str, cls: str = "") -> str:
    c = f' class="{cls}"' if cls else ""
    return (f'<div class="c"><div class="lg"><img{c} alt="openEMS" src="{logo_uri}"></div>'
            f'<div class="n">{_html.escape(name)}<span>{_html.escape(sub)}</span></div></div>')


def page(img_b64: str, title: str, subtitle: str, cards: str, starting: str, theme: dict | None = None) -> str:
    return (f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css(theme)}</style></head><body><div class="w">'
            f'<img class="feed" alt="" src="data:image/webp;base64,{img_b64}">'
            f'<div class="t">{title}</div><div class="s">{_html.escape(subtitle)}</div>'
            f'<div class="sv">{cards}</div>'
            f'<div class="st">{_html.escape(starting)}<div class="bar"><div></div></div></div></div></body></html>')


def html(name: str, tr=lambda s: s) -> str:
    """The splash page for program `name` («cm-FeedLab»), texts through `tr`."""
    from feedlab_core.openems_logo import data_uri as oems_uri
    from .splash_img import IMG
    return page(IMG, title_html(name), tr(SUBTITLE), solver_card(oems_uri(), "T-SOLVER", "openEMS · FDTD", "oe"),
                tr(STARTING))
