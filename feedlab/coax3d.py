# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""3D view of the coaxial connectors mounted on the feed's input guide (Ivan, 5/12/2026).

Shows how the connector goes on the feed: the input tube cut open, the backshort plate at the bottom, the
connector (square flange, threaded body, PTFE through the wall), the probe (centre pin + rod) inside the guide,
the 4 screws and, when the holes are not threaded, the nuts inside. With «exploded» the connector and the screws
come out along their axis, so that the order of the parts is clear. Everything follows the dimensions chosen or
typed in the tab (flange, holes spacing, Ø holes, PTFE, pin, probe position and length).

Axes: z = feed axis (0 = outer face of the base plate), the connector of probe 1 points along +x, the one of
probe 2 along +y. mm.
"""
from __future__ import annotations

import math

import numpy as np
import plotly.graph_objects as go

from .coax_drawing import BODY

COL = {"tube": "#a5b4c4", "plate": "#7d8b99", "flange": "#c0c6cc", "body": "#d4af37", "body_716": "#37b24d", "ptfe": "#f5f5f0",
       "pin": "#e8a33d", "rod": "#d9480f", "screw": "#495057", "nut": "#868e96", "saddle": "#5c7cfa", "flat": "#f59f00"}


def _frame(axis):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = np.array([0.0, 0.0, 1.0]) if abs(a[2]) < 0.9 else np.array([1.0, 0.0, 0.0])
    u = np.cross(a, t)
    u /= np.linalg.norm(u)
    return a, u, np.cross(a, u)


def cylinder(p0, axis, r, length, n=36, r_in=0.0):
    """Closed cylinder (or tube with r_in > 0) from p0 along axis: (vertices, faces)."""
    a, u, v = _frame(axis)
    p0 = np.asarray(p0, float)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = np.cos(th)[:, None] * u + np.sin(th)[:, None] * v
    rings = [p0 + r * ring, p0 + a * length + r * ring]
    if r_in > 0:
        rings += [p0 + r_in * ring, p0 + a * length + r_in * ring]
    V = np.vstack(rings)
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j), (i, n + j, n + i)]                       # outside
        if r_in > 0:
            F += [(2 * n + i, 3 * n + j, 2 * n + j), (2 * n + i, 3 * n + i, 3 * n + j)]   # inside
            F += [(i, 2 * n + j, j), (i, 2 * n + i, 2 * n + j)]                           # bottom ring
            F += [(n + i, n + j, 3 * n + j), (n + i, 3 * n + j, 3 * n + i)]               # top ring
    if r_in <= 0:
        c0, c1 = len(V), len(V) + 1
        V = np.vstack([V, p0, p0 + a * length])
        for i in range(n):
            j = (i + 1) % n
            F += [(c0, j, i), (c1, n + i, n + j)]
    return V, np.asarray(F)


def tube_sector(z0, z1, r_in, r_out, th0, th1, n=60, flats=(), nz=2):
    """Tube wall between the angles th0 → th1 (radians), closed at the cut faces: the tube cut open.
    flats: (φ, zc, half, H) spot faces: inside the square |z − zc| ≤ half, |r sin(θ − φ)| ≤ half the outer surface
    is the plane at distance H from the axis (the wall milled flat under a connector flange)."""
    th = np.linspace(th0, th1, n)
    zs = set(np.linspace(z0, z1, nz).tolist())
    for _, zc, hf, _H in flats:
        zs.update(np.linspace(zc - hf, zc + hf, 24).tolist())
    zz = np.array(sorted(z for z in zs if z0 <= z <= z1))
    m = len(zz)
    TH, Z = np.meshgrid(th, zz, indexing="ij")              # n × m
    R_o = np.full(TH.shape, float(r_out))
    for phi, zc, hf, H in flats:
        c = np.cos(TH - phi)
        u = r_out * np.sin(TH - phi)
        inside = (np.abs(Z - zc) <= hf + 1e-9) & (np.abs(u) <= hf + 1e-9) & (r_out * c > H)
        R_o = np.where(inside, H / np.maximum(c, 1e-6), R_o)
    def grid(R, ZZ):
        return np.stack([R * np.cos(TH), R * np.sin(TH), ZZ], -1).reshape(-1, 3)
    V = np.vstack([grid(R_o, Z), grid(np.full(TH.shape, float(r_in)), Z)])
    N = n * m
    idx = lambda i, j: i * m + j
    F = []
    for i in range(n - 1):
        for j in range(m - 1):
            a, b, c_, d = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            F += [(a, b, c_), (a, c_, d), (N + a, N + c_, N + b), (N + a, N + d, N + c_)]
        for j in (0, m - 1):                                   # bottom and top rings
            a, b = idx(i, j), idx(i + 1, j)
            F += [(a, N + b, b), (a, N + a, N + b)]
    for i in (0, n - 1):                                       # cut faces
        for j in range(m - 1):
            a, d = idx(i, j), idx(i, j + 1)
            F += [(a, d, N + d), (a, N + d, N + a)]
    return V, np.asarray(F)


def saddle(c0, axis, side, R_out, top, half, n=24):
    """Saddle adapter: square 2·half, flat at distance `top` from the axis, bottom on the tube (radius R_out)."""
    a = np.asarray(axis, float)
    sd = np.asarray(side, float)
    tz = np.array([0.0, 0.0, 1.0])
    us = np.linspace(-half, half, n)
    U, W = np.meshgrid(us, us, indexing="ij")
    bot = np.sqrt(np.maximum(R_out ** 2 - U ** 2, 0.0))
    def pts(X):
        return (np.asarray(c0, float) + X[..., None] * a + U[..., None] * sd + W[..., None] * tz).reshape(-1, 3)
    V = np.vstack([pts(np.full(U.shape, float(top))), pts(bot)])
    N = n * n
    idx = lambda i, j: i * n + j
    F = []
    for i in range(n - 1):
        for j in range(n - 1):
            p, q, r, t = idx(i, j), idx(i + 1, j), idx(i + 1, j + 1), idx(i, j + 1)
            F += [(p, q, r), (p, r, t), (N + p, N + r, N + q), (N + p, N + t, N + r)]
    edges = [[idx(i, 0) for i in range(n)], [idx(n - 1, j) for j in range(n)],
             [idx(i, n - 1) for i in range(n - 1, -1, -1)], [idx(0, j) for j in range(n - 1, -1, -1)]]
    for e in edges:
        for k in range(len(e) - 1):
            F += [(e[k], N + e[k], N + e[k + 1]), (e[k], N + e[k + 1], e[k + 1])]
    return V, np.asarray(F)


def box(center, axis, side, thick):
    """Square plate side × side, thickness thick along axis, starting at center (its inner face)."""
    a, u, v = _frame(axis)
    c = np.asarray(center, float)
    h = side / 2
    V = [c + a * t + u * x + v * y for t in (0, thick) for x in (-h, h) for y in (-h, h)]
    F = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1),
         (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
    return np.asarray(V), np.asarray(F)


def hexagon(center, axis, across_flats, thick):
    a, u, v = _frame(axis)
    c = np.asarray(center, float)
    r = across_flats / math.sqrt(3)
    th = np.linspace(0, 2 * math.pi, 6, endpoint=False) + math.pi / 6
    ring = np.cos(th)[:, None] * u + np.sin(th)[:, None] * v
    V = np.vstack([c + r * ring, c + a * thick + r * ring, [c, c + a * thick]])
    F = []
    for i in range(6):
        j = (i + 1) % 6
        F += [(i, j, 6 + j), (i, 6 + j, 6 + i), (12, j, i), (13, 6 + i, 6 + j)]
    return V, np.asarray(F)


def _mesh(V, F, color, name, opacity=1.0, group=None, show=True):
    return go.Mesh3d(x=V[:, 0], y=V[:, 1], z=V[:, 2], i=F[:, 0], j=F[:, 1], k=F[:, 2], color=color,
                     opacity=opacity, name=name, legendgroup=group or name, showlegend=show, flatshading=False,
                     hovertext=name, hoverinfo="text", lighting=dict(ambient=0.55, diffuse=0.8, specular=0.25,
                                                                   roughness=0.6))


def revolve(p0, axis, loop, n=64):
    """Solid of revolution of a closed loop [(s along axis, r), ...] about the axis through p0: (vertices, faces)."""
    a, u, v = _frame(axis)
    p0 = np.asarray(p0, float)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ring = np.cos(th)[:, None] * u + np.sin(th)[:, None] * v
    m = len(loop)
    V = np.vstack([p0 + a * s_ + r_ * ring for s_, r_ in loop])
    F = []
    for k in range(m):
        k2 = (k + 1) % m
        for i in range(n):
            j = (i + 1) % n
            F += [(k * n + i, k2 * n + i, k2 * n + j), (k * n + i, k2 * n + j, k * n + j)]
    return V, np.asarray(F)


# what the front of each panel jack looks like (only for the 3D view): coupling thread Ø and pitch, bore of the
# outer conductor at the mating face, how deep the insulator sits, female centre contact Ø and its socket hole
# (IEC 61169-16 N, IEC 61169-15 SMA, IEC 61169-4 7/16; mm)
FACE = {"N": dict(thread=15.9, pitch=25.4 / 24, bore=8.0, ins=4.0, contact=3.04, hole=1.7, c_rec=4.6),
        "SMA": dict(thread=6.35, pitch=25.4 / 36, bore=4.1, ins=0.0, contact=1.27, hole=0.9, c_rec=0.0),
        "7/16": dict(thread=29.0, pitch=1.5, bore=16.0, ins=9.0, contact=7.0, hole=4.7, c_rec=2.0)}
METAL = dict(ambient=0.22, diffuse=0.95, specular=0.7, roughness=0.35, fresnel=0.3)
STEEL = "#c3c8ce"                          # nickel plated / stainless body: no colour (Ivan, 10/12/2026)


def helix_thread(p0, axis, s0, s1, r_maj, r_min, pitch, n=72):
    """Outer surface of a real (helical) 60° thread from s0 to s1 along axis: crests at r_maj, roots at r_min."""
    a, u, v = _frame(axis)
    p0 = np.asarray(p0, float)
    th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    ss = np.linspace(s0, s1, max(int((s1 - s0) / pitch * 10), 8) + 1)
    rows = []
    for s_ in ss:
        ph = (s_ / pitch - th / (2 * math.pi)) % 1.0           # position inside the turn at each angle
        r = r_min + (r_maj - r_min) * (1.0 - np.abs(2.0 * ph - 1.0))   # triangle: root - crest - root
        rows.append(p0 + a * s_ + (r * np.cos(th))[:, None] * u + (r * np.sin(th))[:, None] * v)
    V = np.vstack(rows)
    F = []
    for k in range(len(ss) - 1):
        for i in range(n):
            j = (i + 1) % n
            F += [(k * n + i, (k + 1) * n + i, (k + 1) * n + j), (k * n + i, (k + 1) * n + j, k * n + j)]
    return V, np.asarray(F)


def _metal(V, F, color, name, group=None, show=True):
    m = _mesh(V, F, color, name, group=group, show=show)
    m.update(lighting=METAL, flatshading=False)
    return m


def jack(base, axis, connector, bl, tr=lambda s: s, group=None, show=True, color=None):
    """Realistic body of a panel jack, from the outer face of its flange along axis: threaded barrel with the
    collar, open mating face with the outer conductor bore, insulator set back in it and the slotted female centre
    contact. Replaces the plain cylinder (Ivan, 10/12/2026: «a rendering of the connector, without that cap»)."""
    f = FACE.get(connector, FACE["N"])
    R, P = f["thread"] / 2, f["pitch"]
    rb = min(f["bore"] / 2, R - 0.6)
    r_min = R - 0.6134 * P                               # ISO/UTS 60° thread depth
    sc = min(1.2 + 0.1 * R, 0.25 * bl)                     # plain collar next to the flange
    s_end = bl - 0.4 * P                                  # thread runs out just before the chamfered face
    loop = [(0.0, rb), (0.0, R * 1.04), (sc, R * 1.04), (sc, r_min), (bl - 0.2, r_min), (bl, r_min - 0.2),
            (bl, rb + 0.15), (bl - 0.3, rb)]
    name = _T(tr, "Corpo del connettore {c}", c="7/16 DIN" if connector == "7/16" else connector)
    col = color or STEEL
    out = [_metal(*revolve(base, axis, loop, n=72), col, name, group=group, show=show),
           _metal(*helix_thread(base, axis, sc + 0.1, s_end, R, r_min, P, n=96 if R > 10 else 72), col, name,
                  group=group, show=False)]
    a = np.asarray(axis, float) / np.linalg.norm(axis)
    rc, rh = f["contact"] / 2, f["hole"] / 2
    s_ins = bl - f["ins"]                                  # face of the insulator
    ins = [(0.0, rc), (0.0, rb), (s_ins, rb), (s_ins, rc)]
    out.append(_mesh(*revolve(base, axis, ins, n=48), COL["ptfe"], tr("Isolante"), group=group, show=show))
    s_c = bl - f["c_rec"]                                  # tip of the centre contact
    con = [(0.0, 0.0), (0.0, rc), (s_c - 0.15, rc), (s_c, rc - 0.15), (s_c, rh), (s_c - 0.6 * rc - 1.0, rh),
           (s_c - 0.6 * rc - 1.0, 0.0)]
    out.append(_metal(*revolve(base, axis, con, n=40), "#e6b422", tr("Contatto centrale (femmina)"),
                      group=group, show=show))
    return out


def _nut_af(screw: str) -> float:
    return {"M2": 4.0, "M2.5": 5.0, "M3": 5.5, "M4": 7.0, "4-40 UNC": 6.35, "2-56 UNC": 4.76}.get(screw, 5.5)


def _screw_d(screw: str) -> float:
    return {"M2": 2.0, "M2.5": 2.5, "M3": 3.0, "M4": 4.0, "4-40 UNC": 2.84, "2-56 UNC": 2.18}.get(screw, 3.0)


def parts(launcher, holes, z_base: float = 0.0, z_top: float | None = None, exploded: float = 0.0,
          nuts: bool = False, tr=lambda s: s, tube: bool = True) -> list:
    """Plotly traces of the input guide with its connectors. tube=False: only the connectors, screws, nuts and
    saddle (to put them on the whole feed of the «3D model»)."""
    con = launcher.con
    R = launcher.guide_diam / 2
    w = launcher.wall
    Ro = R + w
    bd, bl, ft, _ = BODY.get(launcher.connector, BODY["N"])
    z_top = z_top if z_top is not None else max(h["z"] for h in holes) + max(con.flange, 0.15 * launcher.lam_g)
    from .probe import seat_info
    si = seat_info(launcher)
    out = []
    flats = [(math.radians(h["angle_deg"]), h["z"], con.flange / 2, si["flange_x"]) for h in holes] \
        if launcher.seat == "flat" else []
    # input tube cut open on the side of the viewer (−y, between −170° and −10°) so the probes inside show
    if tube:
        V, F = tube_sector(z_base, z_top, R, Ro, math.radians(-25), math.radians(190), n=170 if flats else 100,
                           flats=flats)
        out.append(_mesh(V, F, COL["tube"], tr("Guida d'ingresso (tubo, sezionato)"), opacity=0.55))
        zp = min(h["z"] for h in holes) - launcher.probe_z[0]                # inner face of the backshort
        V, F = cylinder((0, 0, z_base), (0, 0, 1), Ro, max(zp - z_base, 0.8), n=90)
        out.append(_mesh(V, F, COL["plate"], tr("Piastra di fondo (backshort)"), opacity=1.0))
    sd = _screw_d(con.screw)
    first = True
    for h in holes:
        ang = math.radians(h["angle_deg"])
        ax_ = np.array([math.cos(ang), math.sin(ang), 0.0])                # outward, radial
        tz = np.array([0.0, 0.0, 1.0])
        side = np.cross(tz, ax_)
        c0 = np.array([0.0, 0.0, h["z"]])
        seat = si["flange_x"]                    # inner face of the flange: on the tube, the saddle or the spot face
        ex = exploded
        if launcher.seat == "flat":                 # the milled face, shown in colour
            V, F = box(c0 + ax_ * (seat - 0.05), ax_, con.flange, 0.1)
            out.append(_mesh(V, F, COL["flat"], tr("Zona spianata"), group="fz", show=first))
        if launcher.seat == "saddle":
            V, F = saddle(c0 + ax_ * 0.5 * ex, ax_, side, Ro, seat, con.flange / 2)
            out.append(_mesh(V, F, COL["saddle"], tr("Adattatore a sella"), group="sa", show=first))
        sh = c0 + ax_ * (seat + ex)
        show = first
        g = lambda k: f"{k}"
        V, F = box(sh, ax_, con.flange, ft)
        out.append(_metal(V, F, COL["flange"], tr("Flangia del connettore"), group=g("fl"), show=show))
        # realistic jack (helical thread, open mating face, insulator, female contact), plain metal, no colour
        # (Ivan, 10/12/2026: «non deve essere colorato, voglio si vedano le filettature esterne»)
        out += jack(sh + ax_ * ft, ax_, launcher.connector, bl, tr, group=g("bd"), show=show,
                    color=STEEL)
        V, F = cylinder(c0 + ax_ * (R + ex), ax_, con.ptfe_diam / 2, seat - R + ft + 0.2, n=32)
        out.append(_mesh(V, F, COL["ptfe"], tr("PTFE (passa nel foro centrale)"), group=g("pt"), show=show))
        V, F = cylinder(c0 + ax_ * (R + ex), ax_, con.pin_diam / 2, seat - R + ft + 0.1, n=20)
        out.append(_mesh(V, F, COL["pin"], tr("Pin centrale"), group=g("pn"), show=show))
        V, F = cylinder(c0 + ax_ * (R - launcher.probe_len + ex), ax_, launcher.probe_diam / 2,
                        launcher.probe_len + 0.3, n=24)
        out.append(_mesh(V, F, COL["rod"], tr("Sonda (tondino saldato al pin)"), group=g("rd"), show=show))
        b = con.spacing / 2
        for i, (du, dz) in enumerate(((-b, -b), (b, -b), (b, b), (-b, b))):
            p = c0 + side * du + tz * dz
            s_ex = 2.0 * ex
            r_loc = math.sqrt(max(Ro * Ro - du * du, 0.0))                  # tube surface under this hole
            top = seat + ft
            V, F = cylinder(p + ax_ * (r_loc - (w + 1.0 if nuts else w) + s_ex), ax_, sd / 2,
                            top - r_loc + (w + 1.0 if nuts else w) + 0.1, n=16)
            out.append(_mesh(V, F, COL["screw"], tr("Viti di fissaggio"), group=g("sc"), show=show and i == 0))
            V, F = cylinder(p + ax_ * (top + s_ex), ax_, sd * 0.9, sd * 0.65, n=20)
            out.append(_mesh(V, F, COL["screw"], tr("Viti di fissaggio"), group=g("sc"), show=False))
            if nuts:
                V, F = hexagon(p + ax_ * (r_loc - w - 0.8 * sd - 0.2 - 0.4 * ex), ax_, _nut_af(con.screw), 0.8 * sd)
                out.append(_mesh(V, F, COL["nut"], tr("Dadi (all'interno della guida)"), group=g("nt"), show=show and i == 0))
        first = False
    return out


def _T(tr, s, **kw):
    return tr(s).format(**kw)


def figure(launcher, holes, z_base: float = 0.0, z_top: float | None = None, exploded: float = 0.0,
           nuts: bool = False, tr=lambda s: s, height: int = 560) -> go.Figure:
    fig = go.Figure(parts(launcher, holes, z_base, z_top, exploded, nuts, tr))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), legend=dict(orientation="h", y=-0.02),
                      scene=dict(aspectmode="data", xaxis_title="x (mm)", yaxis_title="y (mm)", zaxis_title="z (mm)",
                                 camera=dict(eye=dict(x=1.0, y=-0.95, z=0.35), center=dict(x=0.3, y=0.0, z=-0.05))))
    return fig


def saddle_figure(geo, tr=lambda s: s, height: int = 380) -> go.Figure:
    """The saddle adapter alone (from the same solid as its STEP/STL), with its main dimensions (Ivan, 5/12/2026)."""
    from . import cad
    from .probe import SCREW_DRILLS, seat_info
    lau = geo.coax
    con = lau.con
    si = seat_info(lau)
    vs, ts = cad.saddle_solid(geo).val().tessellate(0.03, 0.2)
    V = np.array([(v.x, v.y, v.z) for v in vs])
    F = np.array(ts)
    fig = go.Figure(_mesh(V, F, COL["saddle"], tr("Adattatore a sella"), show=False))
    # a piece of the tube under it (translucent), so that the curved side reads at once
    R0, L0 = seat_info(lau)["R_out"], con.flange * 0.7
    th = np.linspace(-1, 1, 41) * min(math.pi / 2, 0.8 * con.flange / R0)
    yy = np.linspace(-L0, L0, 2)
    TH, YY = np.meshgrid(th, yy, indexing="ij")
    P = np.stack([R0 * np.sin(TH), YY, R0 * np.cos(TH) - R0], -1).reshape(-1, 3)
    Ft = [(i * 2, i * 2 + 2, i * 2 + 3) for i in range(40)] + [(i * 2, i * 2 + 3, i * 2 + 1) for i in range(40)]
    fig.add_trace(_mesh(P, np.array(Ft), COL["tube"], tr("Tubo del feed"), opacity=0.35, show=False))
    h, top, gap = con.flange / 2, si["saddle_centre"], si["gap"]
    clear = SCREW_DRILLS.get(con.screw, (3.4, 2.5))[0]
    notes = [((0, -h, top + 0.3), f"{top:.1f} mm"),
             ((h, -h, top + 0.3), f"{si['saddle_edge']:.2f} mm"),
             ((0, h + 1.5, top), f"{con.flange:.1f} × {con.flange:.1f}"),
             ((0, 0, top + 2.5), f"Ø {con.ptfe_diam:.1f}"),
             ((con.spacing / 2, con.spacing / 2, top + 2.0), f"4 × Ø {clear:.1f}"),
             ((0, 0, -gap - 1.5), f"R {si['R_out']:.2f}")]
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=0, b=0), showlegend=False,
                      scene=dict(aspectmode="data", xaxis=dict(visible=False), yaxis=dict(visible=False),
                                 zaxis=dict(visible=False), camera=dict(eye=dict(x=0.45, y=-1.35, z=0.55)),
                                 annotations=[dict(x=p[0], y=p[1], z=p[2], text=t, showarrow=False,
                                                   font=dict(size=11, color="#c92a2a"), bgcolor="rgba(255,255,255,0.8)")
                                              for p, t in notes]))
    return fig
