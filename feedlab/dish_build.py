# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (C) 2026 Ivan De Cesaris, IZ0JNY
"""Build your own mesh dish (prime focus): radial ribs («a raggi di sole») on a hub, mesh tied on the ribs, rings,
back frame of struts to a node on the axis, feed legs.

Ivan (6/12/2026) sent a spreadsheet «480 cm f/D 0,5»: it lists the profile Y = X² / (4·F) every 1 cm from the centre
to X = D/2 (cm), which is what a builder draws on a board to bend the ribs. This module does the same and adds what a
builder needs on top of it:
  - the rib profile table (radius, depth, length along the rib for the bending marks, slope), and the template (dima)
    1:1 in DXF and tiled on A4 pages;
  - the error of the mesh stretched flat between two ribs (at radius r the mesh follows the chord of the two ribs,
    which lies in front of the paraboloid): peak and rms path error, the focal length the mesh really makes (where to
    put the phase centre, or how to bend the ribs so that the mesh makes the wanted F), Ruze loss at the band;
    the number of ribs suggested for a loss ≤ 0.1 dB; half ribs from a ring outwards (OK1DFC 8 m dish: 18 main + 36
    auxiliary ribs; K2RIW 12 ft stressed dish: 18 spokes; IK1HGI 120 cm: 12 ribs);
  - rings (bent tube or straight pieces between the ribs), hub plate with the bolt holes, struts from a node on the
    axis behind the hub (each full rib), feed legs, flat pattern of one mesh gore, bill of materials.
All lengths in mm here; the interface shows the dish in cm (Ivan 5/12/2026) and the parts in mm.
"""
from __future__ import annotations

import io
import math
import zipfile
from dataclasses import dataclass, field, replace

import numpy as np

C_MM_GHZ = 299.792458
A4_MAX_D = 1500.0     # the 1:1 template on A4 sheets only for small dishes; larger ones: draw it from template_table


@dataclass
class RibDish:
    D_mm: float = 4800.0          # aperture diameter
    F_mm: float = 2400.0          # focal length wanted for the dish
    n_ribs: int = 24              # full ribs, from the hub to the rim
    half_ribs: bool = False       # one more rib between two full ribs, from the ring at r_half outwards
    r_half_frac: float = 0.5      # where half ribs start (fraction of the radius)
    hub_mm: float = 400.0         # diameter of the hub plates
    clamp_mm: float = 120.0       # length of rib held between the hub plates
    mast_mm: float = 60.0         # hole for the mast in the hub plates
    bolt_mm: float = 6.5          # bolt holes (M6)
    rib_kind: str = "tube"        # "tube" (tube or profile bent on the template) | "plate" (cut from sheet/plywood)
    rib_w_mm: float = 20.0        # tube/profile: depth of the section (mesh side to back side)
    rib_h_hub_mm: float = 120.0   # plate rib: height at the hub
    rib_h_rim_mm: float = 40.0    # plate rib: height at the rim
    rings_inner: int = 1          # rings between the hub and the rim (the rim ring is always there)
    strut_fracs: tuple = (0.6,)   # where the back struts hold the ribs (fraction of the radius); () = none
    strut_back_mm: float = 600.0  # distance of the strut node on the axis behind the vertex
    feed_legs: int = 4            # 3 or 4 legs from the rim to the feed
    gore_overlap_mm: float = 30.0  # mesh margin on each side of a gore (tied on the rib)
    step_mm: float = 100.0        # step of the profile table (10 cm, as the spreadsheet's short table)
    correct_ribs: bool = False    # bend the ribs to F_rib so that the mesh makes F (see mesh_error)
    f_ghz: float = 1.296

    # ---------------------------------------------------------------- basic geometry
    @property
    def R(self) -> float:
        return 0.5 * self.D_mm

    @property
    def fD(self) -> float:
        return self.F_mm / self.D_mm

    @property
    def lam(self) -> float:
        return C_MM_GHZ / self.f_ghz

    @property
    def r_in(self) -> float:
        """Where the ribs start (inside the hub plates)."""
        return max(0.0, 0.5 * self.hub_mm - self.clamp_mm)

    @property
    def r_half(self) -> float:
        return self.r_half_frac * self.R

    @property
    def F_rib(self) -> float:
        return rib_focal(self) if self.correct_ribs else self.F_mm

    def z(self, r, F=None):
        """Depth of the rib (mesh side) at radius r, from the vertex: r² / 4F (the spreadsheet's Y = X² / 4F)."""
        F = F or self.F_rib
        return np.asarray(r, float) ** 2 / (4 * F) if np.ndim(r) else float(r) ** 2 / (4 * F)

    def arc(self, r, F=None) -> float:
        """Length along the rib from the centre to radius r: F·(u·√(1+u²) + asinh u), u = r / 2F."""
        F = F or self.F_rib
        u = np.asarray(r, float) / (2 * F)
        s = F * (u * np.sqrt(1 + u * u) + np.arcsinh(u))
        return s if np.ndim(r) else float(s)

    def slope_deg(self, r) -> float:
        return math.degrees(math.atan(r / (2 * self.F_rib)))

    def r_of_arc(self, s: float) -> float:
        lo, hi = 0.0, 2 * self.R + s
        for _ in range(80):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if self.arc(m) < s else (lo, m)
        return 0.5 * (lo + hi)

    @property
    def depth(self) -> float:
        return self.z(self.R)

    @property
    def rim_angle_deg(self) -> float:
        """Half angle seen from the focus (what the feed has to illuminate)."""
        return math.degrees(2 * math.atan(self.R / (2 * self.F_mm)))

    def ring_radii(self) -> list[float]:
        """Rings: the one where half ribs start (if any), `rings_inner` more spread between hub and rim, the rim."""
        rr = [self.R]
        if self.half_ribs:
            rr.append(self.r_half)
        k = self.rings_inner
        if k > 0:
            for i in range(1, k + 1):
                r = self.r_in + (self.R - self.r_in) * i / (k + 1)
                if not any(abs(r - q) < 0.08 * self.R for q in rr):
                    rr.append(r)
        return sorted(rr)

    def ribs_at(self, r: float) -> int:
        """Ribs the mesh rests on at radius r."""
        return 2 * self.n_ribs if self.half_ribs and r >= self.r_half else self.n_ribs


def rib_focal(d: RibDish) -> float:
    """Focal length to bend the ribs to so that the mesh between them makes the wanted F (best-fit paraboloid)."""
    Fr = d.F_mm
    base = replace(d, correct_ribs=False)
    for _ in range(4):
        e = mesh_error(replace(base, F_mm=Fr), F_target=Fr)
        Fr = Fr * d.F_mm / e["F_mesh"]
    return Fr


# -------------------------------------------------------------------- error of the mesh between the ribs
def mesh_error(d: RibDish, F_target: float | None = None, nr: int = 160, nphi: int = 24) -> dict:
    """The mesh at radius r is stretched straight from one rib to the next: the chord of two points of the ribs at
    the same depth z_rib(r). At angle φ from the middle of the gap (ribs at ±α, α = π / ribs) it is at radius
    ρ = r·cos α / cos φ, depth z_rib(r), while the paraboloid there is ρ² / 4F: the mesh is deeper by
    Δz = z_rib(r) − ρ²/4F (0 on the ribs, largest in the middle of the gap, growing with r²). Path error of a ray
    reflected there: 2·Δz·cos²(ψ/2), tan(ψ/2) = ρ / 2F. Area-weighted over the aperture (uniform: the edge, where
    the error is largest, counts fully, on the safe side).
    Returns the peak and rms path error with the feed at F, the focal length of the best-fit paraboloid of the mesh
    (F_mesh: put the phase centre there) and the rms left after moving the feed there, with the Ruze losses at f.
    Ruze uses the normal surface error = path error / 2."""
    F = F_target or d.F_mm
    Fr = d.F_rib
    r = d.r_in + (d.R - d.r_in) * (np.arange(nr) + 0.5) / nr
    al = np.pi / np.array([d.ribs_at(x) for x in r])
    t = (np.arange(nphi) + 0.5) / nphi
    phi = al[:, None] * t[None, :]
    rho = r[:, None] * np.cos(al)[:, None] / np.cos(phi)
    zm = np.broadcast_to((r ** 2 / (4 * Fr))[:, None], rho.shape)
    w = rho * np.broadcast_to(al[:, None], rho.shape)                   # area of each sample (ρ dρ dφ)
    w = w / w.sum()

    def path(Fx, a=0.0):
        c2 = 1.0 / (1.0 + (rho / (2 * Fx)) ** 2)
        return 2 * (zm - a - rho ** 2 / (4 * Fx)) * c2

    def stats(p):
        m = float((w * p).sum())
        return float(np.sqrt((w * (p - m) ** 2).sum())), float(np.abs(p - m).max())

    rms0, peak0 = stats(path(F))
    # best-fit paraboloid of the mesh: zm ≈ a + ρ²/(4·F_mesh) (weighted least squares)
    A = np.column_stack([np.ones(rho.size), (rho ** 2).ravel()])
    sw = np.sqrt(w.ravel())
    (a0, b), *_ = np.linalg.lstsq(A * sw[:, None], zm.ravel() * sw, rcond=None)
    F_mesh = float(1 / (4 * b))
    rms1, peak1 = stats(path(F_mesh, a0))
    lam = d.lam
    ruze = lambda e: -685.8 * (0.5 * e / lam) ** 2
    # the largest gap between two ribs (where the mesh is held only by its tension): at the rim and, with half ribs,
    # just inside the ring where they start
    gaps = [2 * d.R * math.sin(math.pi / d.ribs_at(d.R))]
    if d.half_ribs:
        gaps.append(2 * d.r_half * math.sin(math.pi / d.n_ribs))
    dz_rim = d.R ** 2 / (4 * Fr) * (1 - math.cos(math.pi / d.ribs_at(d.R)) ** 2)
    return {"rms_path_mm": rms0, "peak_path_mm": peak0, "loss_db": ruze(rms0),
            "F_mesh": F_mesh, "rms_path_fit_mm": rms1, "peak_path_fit_mm": peak1, "loss_fit_db": ruze(rms1),
            "dz_rim_mm": dz_rim, "gap_max_mm": max(gaps), "focus_shift_mm": F_mesh - F}


def suggest_ribs(d: RibDish, max_loss_db: float = 0.1, step: int = 4) -> int:
    """Smallest number of full ribs (multiple of `step`, at least 8) whose mesh loss, with the feed at the mesh's
    focus, is within `max_loss_db` at the band."""
    for n in range(8, 145, step):
        if -mesh_error(replace(d, n_ribs=n, correct_ribs=False))["loss_fit_db"] <= max_loss_db:
            return n
    return 144


def loss_vs_ribs(d: RibDish, ns=None) -> list[dict]:
    ns = ns or list(range(8, 73, 4))
    out = []
    for n in ns:
        e = mesh_error(replace(d, n_ribs=n, correct_ribs=False))
        out.append({"n": n, "loss_db": e["loss_db"], "loss_fit_db": e["loss_fit_db"], "gap_mm": e["gap_max_mm"]})
    return out


# -------------------------------------------------------------------- tables
def profile_table(d: RibDish, step_mm: float | None = None) -> list[dict]:
    """Profile of the ribs every `step` from the centre to the rim (as the spreadsheet), with what is needed to mark
    and check a rib: depth from the vertex, depth below the rim plane, length along the rib from the hub end, slope."""
    st = step_mm or d.step_mm
    rr = list(np.arange(0.0, d.R, st)) + [d.R]
    if rr[-2] > d.R - 1e-6:
        rr.pop()
    s_in = d.arc(d.r_in)
    rows = []
    for r in rr:
        rows.append({"r": float(r), "z": d.z(r), "below_rim": d.depth - d.z(r),
                     "s": d.arc(r) - s_in if r >= d.r_in else None, "slope": d.slope_deg(r)})
    return rows


def rib_lengths(d: RibDish) -> dict:
    s_full = d.arc(d.R) - d.arc(d.r_in)
    s_half = d.arc(d.R) - d.arc(d.r_half) if d.half_ribs else 0.0
    return {"full": s_full, "half": s_half}


def ring_table(d: RibDish) -> list[dict]:
    out = []
    for r in d.ring_radii():
        n = d.ribs_at(r + 1e-6)
        out.append({"r": r, "z": d.z(r), "circ": 2 * math.pi * r, "ribs": n, "chord": 2 * r * math.sin(math.pi / n),
                    "s": d.arc(r) - d.arc(d.r_in)})
    return out


def strut_table(d: RibDish) -> list[dict]:
    """Back struts: from the node on the axis, `strut_back_mm` behind the vertex, to each full rib at r."""
    out = []
    for fr in d.strut_fracs:
        r = fr * d.R
        zr = d.z(r)
        L = math.hypot(r, zr + d.strut_back_mm)
        ang_axis = math.degrees(math.atan2(r, zr + d.strut_back_mm))
        ang_rib = abs(ang_axis - (90 - d.slope_deg(r)))
        out.append({"r": r, "z": zr, "L": L, "ang_axis": ang_axis, "ang_rib": 180 - ang_rib if ang_rib > 90 else ang_rib,
                    "s": d.arc(r) - d.arc(d.r_in), "n": d.n_ribs})
    return out


def feed_legs(d: RibDish) -> dict:
    """Legs from the rim (on full ribs) to the focus."""
    zR = d.depth
    L = math.hypot(d.R, d.F_mm - zR)
    n = d.feed_legs
    ok = d.n_ribs % n == 0
    return {"n": n, "L": L, "ang_rim": math.degrees(math.atan2(d.F_mm - zR, d.R)), "on_ribs": ok,
            "every": d.n_ribs // n if ok else None}


def mesh_area(d: RibDish) -> float:
    F, R = d.F_mm, d.R
    return 8 * math.pi * F * F / 3 * ((1 + (R / (2 * F)) ** 2) ** 1.5 - 1)


def gore(d: RibDish, n_pts: int = 120) -> dict:
    """Flat pattern of the mesh between two full ribs: x = across, y = along the middle of the gore from the hub
    end. At radius r the gore is the chord 2·r·sin(π/N); its middle line runs at r·cos(π/N) with the rib depth, so
    its length along y is that of the curve (r·cos α, z(r)). Margin `gore_overlap_mm` on each side, tied to the rib."""
    al = math.pi / d.n_ribs
    r = np.linspace(d.r_in, d.R, n_pts)
    z = d.z(r)
    y = np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(r) * math.cos(al), np.diff(z)))])
    hw = r * math.sin(al)
    return {"y": y, "half": hw, "r": r, "len": float(y[-1]), "w_rim": float(2 * hw[-1]), "w_in": float(2 * hw[0]),
            "y_half": float(np.interp(d.r_half, r, y)) if d.half_ribs else None}


def bill_of_materials(d: RibDish) -> list[tuple[str, str, str]]:
    """(part, quantity, size) — lengths with 5 % allowance on the ribs, rings and struts."""
    L = rib_lengths(d)
    rings = ring_table(d)
    struts = strut_table(d)
    legs = feed_legs(d)
    A = mesh_area(d)
    rib = (f"tubo/profilato {d.rib_w_mm:g} mm" if d.rib_kind == "tube"
           else f"piastra {d.rib_h_hub_mm:g}→{d.rib_h_rim_mm:g} mm")
    out = [("Costole intere", f"{d.n_ribs}", f"{rib}, {L['full'] / 10:.1f} cm sviluppo (+ margine)")]
    if d.half_ribs:
        out.append(("Mezze costole", f"{d.n_ribs}", f"{rib}, {L['half'] / 10:.1f} cm sviluppo, dall'anello a "
                                                    f"r {d.r_half / 10:.1f} cm"))
    for g in rings:
        out.append(("Anello", "1", f"r {g['r'] / 10:.1f} cm: circonferenza {g['circ'] / 10:.1f} cm, oppure "
                                   f"{g['ribs']} pezzi dritti da {g['chord'] / 10:.1f} cm"))
    for s in struts:
        out.append(("Puntoni posteriori", f"{s['n']}", f"{s['L'] / 10:.1f} cm (dal nodo sull'asse alla costola a "
                                                       f"r {s['r'] / 10:.1f} cm)"))
    out.append(("Gambe del feed", f"{legs['n']}", f"{legs['L'] / 10:.1f} cm (dal bordo al fuoco)"))
    nr = d.ribs_at(d.R)
    out.append(("Cordino perimetrale", "1", f"non elastico, {math.pi * d.D_mm / 10:.1f} cm, legato alle punte delle "
                                            f"costole ogni {2 * d.R * math.sin(math.pi / nr) / 10:.1f} cm: fissa il "
                                            f"diametro e la profondità (IK3GHY)"))
    out.append(("Piastre del mozzo", "2", f"Ø {d.hub_mm / 10:.1f} cm, foro centrale Ø {d.mast_mm:g} mm, "
                                          f"{2 * d.n_ribs} fori Ø {d.bolt_mm:g} mm"))
    out.append(("Rete", f"{d.n_ribs} spicchi", f"{A / 1e6:.2f} m² di superficie (+ sormonti ~{_overlap_pct(d):.0f} %)"))
    return out


def _overlap_pct(d: RibDish) -> float:
    g = gore(d)
    area = float(np.trapezoid(2 * g["half"], g["y"])) if hasattr(np, "trapezoid") else float(np.trapz(2 * g["half"], g["y"]))
    return 100 * 2 * d.gore_overlap_mm * g["len"] / max(area, 1.0)


def summary(d: RibDish) -> dict:
    e = mesh_error(d)
    L = rib_lengths(d)
    return {"D": d.D_mm, "F": d.F_mm, "fD": d.fD, "depth": d.depth, "rim_angle": d.rim_angle_deg,
            "F_rib": d.F_rib, "rib_full": L["full"], "rib_half": L["half"], "area_m2": mesh_area(d) / 1e6,
            "lam": d.lam, **e}


# -------------------------------------------------------------------- rib outline (template and plate rib)
def _normal_back(d: RibDish, r):
    k = np.asarray(r, float) / (2 * d.F_rib)
    n = np.sqrt(1 + k * k)
    return k / n, -1.0 / n              # unit normal pointing away from the focus (behind the dish)


def rib_curves(d: RibDish, n_pts: int = 200) -> dict:
    """Front of the rib (where the mesh lies) and its back: offset by the section depth (tube) or by the plate
    height, tapering from the hub to the rim. x = radius, y = depth (vertex 0, positive towards the focus)."""
    r = np.linspace(d.r_in, d.R, n_pts)
    z = d.z(r)
    nx, ny = _normal_back(d, r)
    if d.rib_kind == "plate":
        h = d.rib_h_hub_mm + (d.rib_h_rim_mm - d.rib_h_hub_mm) * (r - d.r_in) / max(d.R - d.r_in, 1)
    else:
        h = np.full_like(r, d.rib_w_mm)
    return {"r": r, "z": z, "bx": r + h * nx, "by": z + h * ny, "h": h}


def rib_holes(d: RibDish) -> list[tuple[float, float, float]]:
    """(x, y, Ø) of the holes in a full rib: two bolts in the hub, one for each strut (middle of the section)."""
    c = rib_curves(d, 400)
    out = []
    pos = [d.r_in + 0.25 * d.clamp_mm, d.r_in + 0.75 * d.clamp_mm] + [f * d.R for f in d.strut_fracs]
    for p in pos:
        i = int(np.argmin(np.abs(c["r"] - p)))
        x = 0.5 * (c["r"][i] + c["bx"][i])
        y = 0.5 * (c["z"][i] + c["by"][i])
        out.append((float(x), float(y), d.bolt_mm))
    return out


def template_table(d: RibDish, step_mm: float | None = None) -> dict:
    """What a builder needs to draw the rib template full size on a board with a straight edge: the edge is the
    reference line, `edge` mm below the vertex (whole cm, under the back of the rib); at every station X (from the
    axis, along the edge) the height of the mesh line R and of the template line D (back of the tube/profile, or of
    the plate). Stations every 10 cm (5 cm for dishes up to 1.5 m), the rim always included."""
    st = step_mm or (100.0 if d.D_mm > 1500 else 50.0)
    c = rib_curves(d, 1200)
    E = math.ceil((max(0.0, -float(c["by"].min())) + 30.0) / 10.0) * 10.0
    xs = list(np.arange(0.0, d.R, st)) + [d.R]
    rows = []
    s_in = d.arc(d.r_in)
    for x in xs:
        back = float(np.interp(x, c["bx"], c["by"])) + E if c["bx"][0] - 1e-6 <= x <= c["bx"][-1] + 1e-6 else None
        rows.append({"x": float(x), "front": d.z(x) + E, "back": back,
                     "s": d.arc(x) - s_in if x >= d.r_in else None})
    L = math.ceil((max(d.R, float(c["bx"].max())) + 100.0) / 100.0) * 100.0
    H = math.ceil((d.depth + E + 80.0) / 100.0) * 100.0
    return {"edge": E, "rows": rows, "board": (L, H), "step": st}


# -------------------------------------------------------------------- DXF (R12, read by every CAD)
class _Dxf:
    LAYERS = {"CUT": 7, "MESH": 3, "TEMPLATE": 1, "HOLES": 1, "MARKS": 5, "TEXT": 3, "RIB": 8}

    def __init__(self):
        self.ent: list[str] = []

    def line(self, p, q, layer="CUT"):
        self.ent += ["0", "LINE", "8", layer, "10", f"{p[0]:.3f}", "20", f"{p[1]:.3f}", "30", "0.0",
                     "11", f"{q[0]:.3f}", "21", f"{q[1]:.3f}", "31", "0.0"]

    def poly(self, pts, layer="CUT", closed=False):
        n = len(pts)
        for i in range(n if closed else n - 1):
            self.line(pts[i], pts[(i + 1) % n], layer)

    def circle(self, c, r, layer="HOLES"):
        self.ent += ["0", "CIRCLE", "8", layer, "10", f"{c[0]:.3f}", "20", f"{c[1]:.3f}", "30", "0.0", "40", f"{r:.3f}"]

    def text(self, p, s, h=10.0, layer="TEXT"):
        s = s.encode("ascii", "replace").decode("ascii")
        self.ent += ["0", "TEXT", "8", layer, "10", f"{p[0]:.3f}", "20", f"{p[1]:.3f}", "30", "0.0", "40", f"{h:.3f}", "1", s]

    def out(self) -> str:
        head = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4",
                "0", "ENDSEC", "0", "SECTION", "2", "TABLES", "0", "TABLE", "2", "LAYER", "70", str(len(self.LAYERS))]
        for name, col in self.LAYERS.items():
            head += ["0", "LAYER", "2", name, "70", "0", "62", str(col), "6", "CONTINUOUS"]
        head += ["0", "ENDTAB", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        return "\n".join(head + self.ent + ["0", "ENDSEC", "0", "EOF"]) + "\n"


def _stations(d: RibDish):
    st = d.step_mm
    return [r for r in np.arange(math.ceil(d.r_in / st) * st, d.R + 1e-6, st)] + ([d.R] if d.R % st else [])


def rib_dxf(d: RibDish) -> str:
    """1:1, x = radius from the axis, y = depth from the vertex (mm). MESH: front of the rib (the mesh lies on it);
    TEMPLATE: the curve to cut the template (dima) on — the back of the rib (tube: front offset by the section;
    plate rib: the plate outline on CUT); MARKS: stations every step with r and depth, the vertex line y = 0."""
    c = rib_curves(d)
    x = _Dxf()
    front = list(zip(c["r"], c["z"]))
    back = list(zip(c["bx"], c["by"]))
    if d.rib_kind == "plate":
        x.poly(front + back[::-1], "CUT", closed=True)
        for hx, hy, dia in rib_holes(d):
            x.circle((hx, hy), dia / 2)
    else:
        x.poly(front, "MESH")
        x.poly(back, "TEMPLATE")
    x.line((0, 0), (d.R, 0), "MARKS")
    x.line((0, d.depth), (d.R, d.depth), "MARKS")
    h = max(8.0, d.R / 150)
    for r in _stations(d):
        z = d.z(r)
        nx, ny = _normal_back(d, r)
        x.line((r, z), (r - 3 * h * nx, z - 3 * h * ny), "MARKS")
        x.line((r, 0), (r, -h), "MARKS")
        x.text((r + 0.3 * h, z + 0.6 * h), f"r{r / 10:.0f} z{z / 10:.2f}", h=0.7 * h)
    x.text((0, -3 * h), f"RIB / COSTOLA  D {d.D_mm / 10:.1f} cm  F {d.F_rib / 10:.2f} cm (f/D {d.F_rib / d.D_mm:.3f})"
                        f"  units mm  y = r^2/(4F)", h=h)
    return x.out()


def gore_dxf(d: RibDish) -> str:
    """One mesh gore 1:1 (cut N of them): CUT = with the overlap margin, RIB = the lines on the ribs, MARKS = the half
    rib (if any) and a line every step along the gore."""
    g = gore(d)
    x = _Dxf()
    m = d.gore_overlap_mm
    y, hw = g["y"], g["half"]
    x.poly(list(zip(hw + m, y)) + list(zip(-(hw + m), y))[::-1], "CUT", closed=True)
    x.poly(list(zip(hw, y)), "RIB")
    x.poly(list(zip(-hw, y)), "RIB")
    if g["y_half"] is not None:
        x.line((0, g["y_half"]), (0, g["len"]), "MARKS")
    for yy in np.arange(0, g["len"], d.step_mm):
        w = float(np.interp(yy, y, hw))
        x.line((-w, yy), (w, yy), "MARKS")
    x.text((-g["w_rim"] / 2, -40), f"GORE / SPICCHIO x{d.n_ribs}  overlap {m:g} mm each side", h=20)
    return x.out()


def hub_dxf(d: RibDish) -> str:
    """Hub plate (cut 2, drill them together): the ribs are clamped between them, two bolts each."""
    x = _Dxf()
    x.circle((0, 0), d.hub_mm / 2, "CUT")
    x.circle((0, 0), d.mast_mm / 2, "CUT")
    for i in range(d.n_ribs):
        a = 2 * math.pi * i / d.n_ribs
        ca, sa = math.cos(a), math.sin(a)
        x.line((ca * d.r_in, sa * d.r_in), (ca * d.hub_mm / 2, sa * d.hub_mm / 2), "RIB")
        for p in (d.r_in + 0.25 * d.clamp_mm, d.r_in + 0.75 * d.clamp_mm):
            x.circle((ca * p, sa * p), d.bolt_mm / 2)
    x.text((-d.hub_mm / 2, -d.hub_mm / 2 - 30), f"HUB / MOZZO x2  {d.n_ribs} ribs  bolts {d.bolt_mm:g} mm", h=12)
    return x.out()


def profile_csv(d: RibDish, step_mm: float = 10.0) -> str:
    """Like the spreadsheet: X and Y in cm every cm, plus the length along the rib and the depth below the rim."""
    lines = ["r_cm;z_cm;below_rim_cm;s_from_hub_cm;slope_deg"]
    for row in profile_table(d, step_mm):
        s = "" if row["s"] is None else f"{row['s'] / 10:.2f}"
        lines.append(f"{row['r'] / 10:.1f};{row['z'] / 10:.3f};{row['below_rim'] / 10:.3f};{s};{row['slope']:.2f}")
    return "\n".join(lines) + "\n"


# -------------------------------------------------------------------- figures (plotly)
def fig_3d(d: RibDish, height: int = 560):
    import plotly.graph_objects as go
    fig = go.Figure()
    r = np.linspace(d.r_in, d.R, 60)
    z = d.z(r)

    def add(xs, ys, zs, color, w, name, show):
        fig.add_trace(go.Scatter3d(x=xs, y=ys, z=zs, mode="lines", line=dict(color=color, width=w), name=name,
                                   showlegend=show, legendgroup=name, hoverinfo="skip"))

    for i in range(d.n_ribs):
        a = 2 * math.pi * i / d.n_ribs
        add(r * math.cos(a), r * math.sin(a), z, "#c0392b", 5, "costole", i == 0)
    if d.half_ribs:
        rh = np.linspace(d.r_half, d.R, 40)
        for i in range(d.n_ribs):
            a = 2 * math.pi * (i + 0.5) / d.n_ribs
            add(rh * math.cos(a), rh * math.sin(a), d.z(rh), "#e67e22", 4, "mezze costole", i == 0)
    for k, g in enumerate(ring_table(d)):
        n = g["ribs"]
        aa = np.linspace(0, 2 * math.pi, n + 1)
        add(g["r"] * np.cos(aa), g["r"] * np.sin(aa), np.full(n + 1, g["z"]), "#2c3e50", 4, "anelli", k == 0)
    for k, s in enumerate(strut_table(d)):
        for i in range(d.n_ribs):
            a = 2 * math.pi * i / d.n_ribs
            add([0, s["r"] * math.cos(a)], [0, s["r"] * math.sin(a)], [-d.strut_back_mm, s["z"]], "#7f8c8d", 3,
                "puntoni", k == 0 and i == 0)
    add([0, 0], [0, 0], [-d.strut_back_mm, 0], "#34495e", 8, "mozzo e palo", True)
    lg = feed_legs(d)
    for i in range(lg["n"]):
        a = 2 * math.pi * i / lg["n"]
        add([d.R * math.cos(a), 0], [d.R * math.sin(a), 0], [d.depth, d.F_mm], "#16a085", 3, "gambe del feed", i == 0)
    # the mesh, faint, as it really is: flat between the ribs
    nr = 24
    rr = np.linspace(d.r_in, d.R, nr)
    nn = 2 * d.n_ribs if d.half_ribs else d.n_ribs
    X, Y, Z = [], [], []
    for i in range(nn + 1):
        a = 2 * math.pi * i / nn
        X.append(rr * math.cos(a)); Y.append(rr * math.sin(a)); Z.append(d.z(rr))
    fig.add_trace(go.Surface(x=np.array(X), y=np.array(Y), z=np.array(Z), opacity=0.25, showscale=False,
                             colorscale=[[0, "#95a5a6"], [1, "#95a5a6"]], name="rete", hoverinfo="skip"))
    fig.add_trace(go.Scatter3d(x=[0], y=[0], z=[d.F_mm], mode="markers", marker=dict(size=5, color="#16a085"),
                               name="fuoco", hoverinfo="skip"))
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=10, b=0), legend=dict(x=0, y=1),
                      scene=dict(aspectmode="data", xaxis=dict(visible=False), yaxis=dict(visible=False),
                                 zaxis=dict(visible=False), camera=dict(eye=dict(x=1.3, y=-1.5, z=0.55))))
    return fig


# -------------------------------------------------------------------- PDF drawings (matplotlib)
def _save(pdf, fig):
    """Translate every text of the page into the interface language (tables, titles, notes), then save it."""
    from matplotlib.text import Text

    from . import i18n
    if i18n.get_lang() != "it":
        texts = list(fig.findobj(Text))
        for ax in fig.axes:
            for tb in ax.tables:
                texts += [cl.get_text() for cl in tb.get_celld().values()]
        for t in texts:
            v = t.get_text()
            if v:
                t.set_text(i18n.tr(v))
    pdf.savefig(fig)
    fig.clf()


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def drawing_pdf(d: RibDish, title: str | None = None) -> bytes:
    """A3 landscape: 1) data and profile table; 2) rib with the stations; 3) top and side view (rings, struts, feed
    legs); 4) mesh gore and hub plate; 5) bill of materials."""
    plt = _plt()
    from matplotlib.backends.backend_pdf import PdfPages
    from matplotlib.patches import Circle, Polygon

    from . import i18n
    A3 = (16.54, 11.69)
    title = title or f"Parabola a rete Ø {d.D_mm / 10:.0f} cm, f/D {d.fD:.2f} — cm-FeedLab"
    s = summary(d)
    buf = io.BytesIO()
    with PdfPages(buf) as pdf:
        # ---- 1: data + table
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, title, fontsize=16, weight="bold")
        lines = [
            f"Diametro D = {d.D_mm / 10:.1f} cm   Focale F = {d.F_mm / 10:.2f} cm   f/D = {d.fD:.3f}   "
            f"Profondità al centro = {d.depth / 10:.2f} cm   Angolo di bordo dal fuoco = ±{d.rim_angle_deg:.1f}°",
            f"Profilo delle costole: Y = X² / (4·F_costole), F_costole = {d.F_rib / 10:.2f} cm"
            + ("  (corretta: la rete tra le costole fa la parabola di focale F)" if d.correct_ribs else ""),
            f"Costole: {d.n_ribs} intere" + (f" + {d.n_ribs} mezze da r = {d.r_half / 10:.1f} cm" if d.half_ribs else "")
            + f", sviluppo {s['rib_full'] / 10:.1f} cm dal mozzo al bordo (partono a r = {d.r_in / 10:.1f} cm)",
            f"Rete tra le costole ({d.f_ghz * 1000:.0f} MHz, λ = {d.lam / 10:.2f} cm): errore di percorso rms "
            f"{s['rms_path_mm']:.2f} mm (picco {s['peak_path_mm']:.1f} mm), perdita {s['loss_db']:.2f} dB col feed a F; "
            f"la rete fa una parabola di focale {s['F_mesh'] / 10:.2f} cm → col centro di fase lì: rms "
            f"{s['rms_path_fit_mm']:.2f} mm, perdita {s['loss_fit_db']:.2f} dB",
            f"Varco massimo della rete tra due costole: {s['gap_max_mm'] / 10:.1f} cm. Superficie della rete: "
            f"{s['area_m2']:.2f} m².",
        ]
        for i, t in enumerate(lines):
            fig.text(0.04, 0.91 - 0.025 * i, t, fontsize=9.5)
        rows = profile_table(d)
        ax = fig.add_axes([0.04, 0.05, 0.92, 0.72])
        ax.axis("off")
        cols = ["r (cm)", "Y = profondità (cm)", "sotto il piano del bordo (cm)", "lungo la costola dal mozzo (cm)",
                "pendenza (°)"]
        cell = [[f"{q['r'] / 10:.1f}", f"{q['z'] / 10:.2f}", f"{q['below_rim'] / 10:.2f}",
                 "—" if q["s"] is None else f"{q['s'] / 10:.1f}", f"{q['slope']:.1f}"] for q in rows]
        per = 34
        chunks = [cell[i:i + per] for i in range(0, len(cell), per)][:3]
        for k, ch in enumerate(chunks):
            tb = ax.table(cellText=ch, colLabels=cols, loc="upper left",
                          bbox=[k / len(chunks), 1 - (len(ch) + 1) / (per + 1), 1 / len(chunks) - 0.01,
                                (len(ch) + 1) / (per + 1)])
            tb.auto_set_font_size(False)
            tb.set_fontsize(7.5)
        _save(pdf, fig); plt.close(fig)

        # ---- 2: template to draw full size (Ivan 6/12/2026: «devi fare un disegno che permetta di farsi una dima»)
        tt = template_table(d)
        E = tt["edge"]
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — DIMA DA TRACCIARE A GRANDEZZA REALE", fontsize=15, weight="bold")
        ax = fig.add_axes([0.04, 0.33, 0.6, 0.57])
        c = rib_curves(d)
        L, Hb = tt["board"]
        ax.add_patch(Polygon([(0, -E), (L, -E), (L, Hb - E), (0, Hb - E)], closed=True, fc="#faf3e6", ec="0.5", lw=0.6))
        if d.rib_kind == "plate":
            ax.add_patch(Polygon(list(zip(c["r"], c["z"])) + list(zip(c["bx"], c["by"]))[::-1], closed=True,
                                 fc="#f3d9b8", ec="k", lw=0.8))
        else:
            ax.plot(c["bx"], c["by"], color="#c0392b", lw=1.3)
        ax.plot(c["r"], c["z"], color="#27ae60", lw=1.3)
        ax.plot([0, L], [-E, -E], color="k", lw=1.6)
        ax.plot([0, 0], [-E, Hb - E], color="#2c3e50", lw=0.8, ls="-.")
        ax.text(0, Hb - E, " asse (X = 0)", fontsize=7.5, va="bottom")
        ax.text(L, -E, "  bordo dritto di riferimento", fontsize=7.5, va="center")
        for k, q in enumerate(tt["rows"]):
            x = q["x"]
            ax.plot([x, x], [-E, q["front"] - E], color="0.6", lw=0.4)
            ax.plot(x, q["front"] - E, "o", ms=2.2, color="#27ae60")
            if q["back"] is not None:
                ax.plot(x, q["back"] - E, "o", ms=2.2, color="#c0392b")
            if k % max(1, len(tt["rows"]) // 14) == 0 or k == len(tt["rows"]) - 1:
                ax.text(x, -E - 0.015 * L, f"{x / 10:g}", fontsize=6.5, ha="center", va="top")
        ax.text(0, -E - 0.045 * L, "X (cm) dall'asse, lungo il bordo dritto", fontsize=7, va="top")
        ax.annotate("", (L * 0.985, -E), (L * 0.985, tt["rows"][-1]["front"] - E), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(L * 0.99, 0.5 * (tt["rows"][-1]["front"]) - E, f" {tt['rows'][-1]['front'] / 10:.2f} cm", fontsize=7.5,
                va="center")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-0.04 * L, 1.12 * L); ax.set_ylim(-E - 0.08 * L, Hb - E + 0.04 * L)
        # table
        ax = fig.add_axes([0.67, 0.06, 0.3, 0.84]); ax.axis("off")
        cols = ["X (cm)", "rete R (cm)", "dima D (cm)" if d.rib_kind == "tube" else "dorso piastra (cm)",
                "lungo la costola (cm)"]
        rows = [[f"{q['x'] / 10:g}", f"{q['front'] / 10:.2f}", "—" if q["back"] is None else f"{q['back'] / 10:.2f}",
                 "" if q["s"] is None else f"{q['s'] / 10:.1f}"] for q in tt["rows"]]
        n = len(rows) + 1
        tb = ax.table(cellText=rows, colLabels=cols, loc="upper left", bbox=[0, 1 - min(1.0, 0.026 * n), 1, min(1.0, 0.026 * n)])
        tb.auto_set_font_size(False); tb.set_fontsize(7.5 if n < 40 else 6)
        tol = min(2.0, round(d.lam / 50, 1))
        steps = [
            f"Altezze misurate dal bordo dritto, che sta {E / 10:g} cm sotto il vertice della parabola. Pannello almeno "
            f"{L / 10:.0f} × {Hb / 10:.0f} cm (compensato, MDF o lamiera); se serve, due pezzi uniti con un coprigiunto.",
            "1) Rendi dritto il bordo di riferimento (staggia o filo teso): è la base di tutte le misure.",
            "2) Segna le stazioni X sul bordo misurando sempre dall'asse (X = 0), mai sommando i passi.",
            "3) A ogni stazione tira la perpendicolare con la squadra e segna l'altezza R (rete, verde)"
            + (" e D (dima, rossa)." if d.rib_kind == "tube" else " e il dorso della piastra."),
            "4) Pianta un chiodino su ogni punto, appoggia un listello flessibile di 3–5 mm e traccia la curva. In "
            "alternativa (IK3GHY) avvita una vite su ogni punto della linea D: la costola curvata deve toccarle tutte.",
            ("5) Taglia sulla linea D: il dorso del tubo/profilato si appoggia lì e la rete sta sulla linea R."
             if d.rib_kind == "tube" else "5) Taglia la piastra sulla linea R e sul dorso: è la costola stessa."),
            f"6) Controlla con la tabella: tolleranza ±{tol:g} mm alla frequenza di {d.f_ghz * 1000:.0f} MHz. Ritaglia anche la "
            f"dima rovescia (femmina) per controllare ogni costola finita.",
            f"7) Sul tubo dritto segna le distanze «lungo la costola» dal capo nel mozzo (r = {d.r_in / 10:.1f} cm): "
            f"dopo la curvatura ogni segno deve cadere sulla sua stazione X.",
        ]
        import textwrap
        fig.text(0.04, 0.29, "\n".join("\n".join(textwrap.wrap(i18n.tr(t), 118)) for t in steps), fontsize=8.5, va="top",
                 linespacing=1.35)
        _save(pdf, fig); plt.close(fig)

        # ---- 3: top and side views
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — VISTA FRONTALE E TELAIO POSTERIORE", fontsize=15, weight="bold")
        ax = fig.add_axes([0.03, 0.08, 0.42, 0.82])
        for i in range(d.n_ribs):
            a = 2 * math.pi * i / d.n_ribs
            ax.plot([d.r_in * math.cos(a), d.R * math.cos(a)], [d.r_in * math.sin(a), d.R * math.sin(a)], color="#c0392b", lw=1.2)
            if d.half_ribs:
                b = a + math.pi / d.n_ribs
                ax.plot([d.r_half * math.cos(b), d.R * math.cos(b)], [d.r_half * math.sin(b), d.R * math.sin(b)],
                        color="#e67e22", lw=0.9)
        for g in ring_table(d):
            ax.add_patch(Circle((0, 0), g["r"], fill=False, ec="#2c3e50", lw=0.9))
            ax.text(g["r"] * 0.71, g["r"] * 0.71, f"r {g['r'] / 10:.1f}", fontsize=7, color="#2c3e50")
        ax.add_patch(Circle((0, 0), d.hub_mm / 2, fc="#bdc3c7", ec="k", lw=0.8))
        for st_ in strut_table(d):
            for i in range(d.n_ribs):
                a = 2 * math.pi * i / d.n_ribs
                ax.plot(st_["r"] * math.cos(a), st_["r"] * math.sin(a), "o", ms=2.5, color="#7f8c8d")
        lg = feed_legs(d)
        for i in range(lg["n"]):
            a = 2 * math.pi * i / lg["n"]
            ax.plot([d.R * math.cos(a), 0], [d.R * math.sin(a), 0], color="#16a085", lw=0.8, ls="--")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-1.08 * d.R, 1.08 * d.R); ax.set_ylim(-1.08 * d.R, 1.08 * d.R)
        ax.set_title(f"{d.n_ribs} costole ogni {360 / d.n_ribs:.2f}°" + (" + mezze costole" if d.half_ribs else ""),
                     fontsize=10)
        ax = fig.add_axes([0.5, 0.3, 0.47, 0.6])
        rr = np.linspace(-d.R, d.R, 200)
        ax.plot(rr, rr ** 2 / (4 * d.F_rib), color="#c0392b", lw=1.6)
        ax.plot([-d.R, d.R], [d.depth] * 2, color="0.6", lw=0.5, ls="--")
        ax.plot([0, 0], [-d.strut_back_mm, d.F_mm], color="#34495e", lw=1.0)
        ax.plot(0, d.F_mm, "o", color="#16a085")
        ax.text(0, d.F_mm, f"  fuoco  F = {d.F_mm / 10:.2f} cm", fontsize=8)
        for sgn in (-1, 1):
            ax.plot([sgn * d.R, 0], [d.depth, d.F_mm], color="#16a085", lw=0.9, ls="--")
            for st_ in strut_table(d):
                ax.plot([0, sgn * st_["r"]], [-d.strut_back_mm, st_["z"]], color="#7f8c8d", lw=1.1)
        for st_ in strut_table(d):
            ax.text(st_["r"], st_["z"], f"  puntone {st_['L'] / 10:.1f} cm", fontsize=8, va="top")
        ax.text(-d.R / 2, (d.depth + d.F_mm) / 2, f"gamba {lg['L'] / 10:.1f} cm  ", fontsize=8, ha="right")
        ax.text(0, -d.strut_back_mm, f"  nodo {d.strut_back_mm / 10:.1f} cm dietro il vertice", fontsize=8, va="top")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title("Vista laterale: puntoni dal nodo sull'asse a ogni costola intera, gambe del feed", fontsize=10)
        ax = fig.add_axes([0.5, 0.06, 0.47, 0.2]); ax.axis("off")
        rows = [[f"{g['r'] / 10:.1f}", f"{g['z'] / 10:.2f}", f"{g['s'] / 10:.1f}", f"{g['circ'] / 10:.1f}",
                 f"{g['ribs']} × {g['chord'] / 10:.1f}"] for g in ring_table(d)]
        rows += [[f"{t['r'] / 10:.1f}", f"{t['z'] / 10:.2f}", f"{t['s'] / 10:.1f}", f"puntone {t['L'] / 10:.1f}",
                  f"{t['ang_axis']:.1f}° dall'asse"] for t in strut_table(d)]
        tb = ax.table(cellText=rows, colLabels=["r (cm)", "profondità (cm)", "lungo la costola (cm)",
                                                "anello: circonferenza (cm)", "pezzi dritti (cm)"],
                      loc="upper left", bbox=[0, 0, 1, 1])
        tb.auto_set_font_size(False); tb.set_fontsize(8)
        _save(pdf, fig); plt.close(fig)

        # ---- 4: gore and hub
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — SPICCHIO DI RETE E MOZZO", fontsize=15, weight="bold")
        g = gore(d)
        ax = fig.add_axes([0.03, 0.06, 0.5, 0.84])
        m = d.gore_overlap_mm
        ax.add_patch(Polygon(list(zip(g["half"] + m, g["y"])) + list(zip(-(g["half"] + m), g["y"]))[::-1], closed=True,
                             fc="#ecf0f1", ec="k", lw=0.8))
        ax.plot(g["half"], g["y"], color="#c0392b", lw=0.8); ax.plot(-g["half"], g["y"], color="#c0392b", lw=0.8)
        if g["y_half"] is not None:
            ax.plot([0, 0], [g["y_half"], g["len"]], color="#e67e22", lw=0.8, ls="--")
        for yy in np.arange(0, g["len"] + 1, 2 * d.step_mm):
            w = float(np.interp(yy, g["y"], g["half"]))
            ax.plot([-w, w], [yy, yy], color="0.7", lw=0.4)
            ax.text(w + m + 0.01 * g["len"], yy, f"{yy / 10:.0f}: {2 * w / 10:.1f}", fontsize=6.5, va="center")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(f"{d.n_ribs} spicchi, lunghezza {g['len'] / 10:.1f} cm, larghezza {g['w_in'] / 10:.1f} → "
                     f"{g['w_rim'] / 10:.1f} cm + {m / 10:g} cm di sormonto per lato", fontsize=9)
        ax = fig.add_axes([0.58, 0.35, 0.38, 0.55])
        ax.add_patch(Circle((0, 0), d.hub_mm / 2, fc="#bdc3c7", ec="k"))
        ax.add_patch(Circle((0, 0), d.mast_mm / 2, fc="w", ec="k"))
        for i in range(d.n_ribs):
            a = 2 * math.pi * i / d.n_ribs
            for p in (d.r_in + 0.25 * d.clamp_mm, d.r_in + 0.75 * d.clamp_mm):
                ax.add_patch(Circle((p * math.cos(a), p * math.sin(a)), max(d.bolt_mm / 2, d.hub_mm / 150), fc="w", ec="k", lw=0.5))
            ax.plot([d.r_in * math.cos(a), d.hub_mm / 2 * math.cos(a)], [d.r_in * math.sin(a), d.hub_mm / 2 * math.sin(a)],
                    color="#c0392b", lw=0.5, ls=":")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-0.6 * d.hub_mm, 0.6 * d.hub_mm); ax.set_ylim(-0.6 * d.hub_mm, 0.6 * d.hub_mm)
        ax.set_title(f"Piastre del mozzo ×2: Ø {d.hub_mm:g} mm, foro {d.mast_mm:g} mm, {2 * d.n_ribs} fori "
                     f"Ø {d.bolt_mm:g} mm, r = {d.r_in + 0.25 * d.clamp_mm:.0f} / {d.r_in + 0.75 * d.clamp_mm:.0f} mm",
                     fontsize=9)
        fig.text(0.58, 0.3, "Le costole si serrano tra le due piastre (forarle insieme).\nLe mezze costole partono "
                            "dall'anello: fissarle all'anello e al bordo.\nLa rete si lega alle costole ogni 5–10 cm, "
                            "ben tesa:\nil calcolo dell'errore la considera dritta da costola a costola.",
                 fontsize=9, va="top")
        _save(pdf, fig); plt.close(fig)

        # ---- 5: BOM
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — DISTINTA MATERIALI", fontsize=15, weight="bold")
        ax = fig.add_axes([0.04, 0.35, 0.92, 0.55]); ax.axis("off")
        bom = bill_of_materials(d)
        tb = ax.table(cellText=[list(b) for b in bom], colLabels=["Pezzo", "Quantità", "Dimensioni"], loc="upper left",
                      colWidths=[0.2, 0.1, 0.7], bbox=[0, 1 - 0.07 * (len(bom) + 1), 1, 0.07 * (len(bom) + 1)])
        tb.auto_set_font_size(False); tb.set_fontsize(9.5)
        for (_, col), cl in tb.get_celld().items():
            cl.set_text_props(ha="left" if col != 1 else "center")
            cl.PAD = 0.02
        import textwrap
        from . import i18n
        fig.text(0.04, 0.3, "\n".join(textwrap.wrap(i18n.tr(SOURCES_PDF), 190)), fontsize=8.5, va="top")
        _save(pdf, fig); plt.close(fig)
    return buf.getvalue()


SOURCES_PDF = ("Fonti: profilo Y = X²/(4F) come il foglio di calcolo 'Dish calculator' (480 cm, f/D 0,5); "
               "K2RIW, 'A 12-Foot Stressed Parabolic Dish', ARRL Handbook (18 raggi tra due piastre, dima con punti "
               "ogni 6 pollici, errore di picco ±λ/8 < 1 dB); OK1DFC, 'Construction of 8 m offset dish for EME "
               "operation' (18 costole principali + 36 ausiliarie su dima); IK3GHY, 'A Portable Foldable 2.5 m Dish', DUBUS 2/2026 "
               "(24 costole in tubo quadro 10 × 10 × 1 mm curvate su dima di legno con viti ogni 10 cm, cordino "
               "perimetrale non elastico); IK1HGI, parabola a rete 120 cm (12 costole "
               "curvate su dima, punti ogni 10 cm); J. Ruze, Proc. IEEE 1966 (perdita per errore di superficie). "
               "L'errore della rete tra le costole è calcolato da cm-FeedLab sulla geometria.")


def template_pdf_a4(d: RibDish) -> bytes:
    """The rib template 1:1 on A4 landscape pages to print at 100 % and tape together: grid of pages with row/column
    labels, crosses at the corners to line them up, a 100 mm bar on every page to check the printer scale.
    Empty pages are left out."""
    plt = _plt()
    from matplotlib.backends.backend_pdf import PdfPages

    c = rib_curves(d, 600)
    xs = np.concatenate([c["r"], c["bx"]]); ys = np.concatenate([c["z"], c["by"]])
    x0, x1 = float(xs.min()) - 20, float(xs.max()) + 20
    y0, y1 = min(float(ys.min()), 0.0) - 20, float(ys.max()) + 20
    W, H = 297.0, 210.0
    M = 10.0
    pw, ph = W - 2 * M, H - 2 * M
    ncol = int(math.ceil((x1 - x0) / pw)); nrow = int(math.ceil((y1 - y0) / ph))
    buf = io.BytesIO()
    pages = 0
    with PdfPages(buf) as pdf:
        for j in range(nrow):
            for i in range(ncol):
                ax0, ay0 = x0 + i * pw, y0 + j * ph
                inside = ((xs >= ax0 - 5) & (xs <= ax0 + pw + 5) & (ys >= ay0 - 5) & (ys <= ay0 + ph + 5)).any()
                if not inside:
                    continue
                fig = plt.figure(figsize=(W / 25.4, H / 25.4))
                ax = fig.add_axes([M / W, M / H, pw / W, ph / H])
                ax.set_xlim(ax0, ax0 + pw); ax.set_ylim(ay0, ay0 + ph)
                ax.axis("off")
                for gx in np.arange(math.ceil(ax0 / 50) * 50, ax0 + pw, 50):
                    ax.axvline(gx, color="0.88", lw=0.3)
                for gy in np.arange(math.ceil(ay0 / 50) * 50, ay0 + ph, 50):
                    ax.axhline(gy, color="0.88", lw=0.3)
                ax.plot(c["r"], c["z"], color="#27ae60", lw=0.8)
                if d.rib_kind == "plate":
                    ax.plot(c["bx"], c["by"], color="k", lw=0.8)
                    ax.plot([c["r"][0], c["bx"][0]], [c["z"][0], c["by"][0]], color="k", lw=0.8)
                    ax.plot([c["r"][-1], c["bx"][-1]], [c["z"][-1], c["by"][-1]], color="k", lw=0.8)
                    for hx, hy, dia in rib_holes(d):
                        ax.add_patch(plt.Circle((hx, hy), dia / 2, fill=False, lw=0.6))
                else:
                    ax.plot(c["bx"], c["by"], color="#c0392b", lw=0.9)
                ax.axhline(0, color="0.4", lw=0.4, ls="--")
                for r in _stations(d):
                    if ax0 - 5 <= r <= ax0 + pw + 5:
                        zz = d.z(r)
                        ax.plot([r, r], [zz - 15, zz + 15], color="#2c3e50", lw=0.5)
                        ax.text(r + 2, zz + 6, f"r {r / 10:.0f} cm  Y {zz / 10:.2f} cm", fontsize=6, color="#2c3e50")
                for cx, cy in ((ax0, ay0), (ax0 + pw, ay0), (ax0, ay0 + ph), (ax0 + pw, ay0 + ph)):
                    ax.plot([cx - 6, cx + 6], [cy, cy], color="k", lw=0.4)
                    ax.plot([cx, cx], [cy - 6, cy + 6], color="k", lw=0.4)
                ax.plot([ax0 + 8, ax0 + 108], [ay0 + 6, ay0 + 6], color="k", lw=1.2)
                ax.text(ax0 + 112, ay0 + 6, "100 mm", fontsize=6, va="center")
                fig.text(0.5, 0.985, f"Dima costola 1:1 — riga {j + 1}/{nrow}, colonna {i + 1}/{ncol} — stampare al "
                                     f"100 % (senza adattare alla pagina). Verde: rete; "
                                     f"{'nero: contorno della costola' if d.rib_kind == 'plate' else 'rosso: dima (dorso)'}",
                         fontsize=6.5, ha="center", va="top")
                _save(pdf, fig); plt.close(fig)
                pages += 1
    return buf.getvalue()


def readme_txt(d: RibDish) -> str:
    s = summary(d)
    return "\n".join([
        f"cm-FeedLab - mesh dish / parabola a rete  D {d.D_mm / 10:.1f} cm  f/D {d.fD:.3f}  F {d.F_mm / 10:.2f} cm",
        f"Ribs / costole: {d.n_ribs}" + (f" + {d.n_ribs} half ribs from r {d.r_half / 10:.1f} cm" if d.half_ribs else ""),
        f"Rib profile / profilo: y = r^2 / (4 * {d.F_rib / 10:.3f} cm)",
        f"Mesh between ribs at {d.f_ghz * 1000:.0f} MHz: rms path error {s['rms_path_mm']:.2f} mm, "
        f"loss {s['loss_db']:.2f} dB; best focus {s['F_mesh'] / 10:.2f} cm, loss there {s['loss_fit_db']:.2f} dB",
        "",
        "rib_1to1.dxf            rib 1:1 (layers MESH/TEMPLATE or CUT, MARKS), mm",
        "drawings.pdf page 2     template to draw full size: straight edge, stations, heights, steps",
    ] + (["rib_template_A4.pdf     the same 1:1 on A4 pages: print at 100 % (small dishes only)"] if d.D_mm <= A4_MAX_D else []) + [
        "gore_1to1.dxf           one mesh gore (cut N), mm",
        "hub_plate.dxf           hub plate (cut 2), mm",
        "profile.csv             profile every 1 cm, as the spreadsheet (cm)",
        "drawings.pdf            data, tables, rib, views, gore, hub, bill of materials",
    ]) + "\n"


def package_zip(d: RibDish) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", readme_txt(d))
        z.writestr("rib_1to1.dxf", rib_dxf(d))
        z.writestr("gore_1to1.dxf", gore_dxf(d))
        z.writestr("hub_plate.dxf", hub_dxf(d))
        z.writestr("profile.csv", profile_csv(d))
        z.writestr("drawings.pdf", drawing_pdf(d))
        if d.D_mm <= A4_MAX_D:
            z.writestr("rib_template_A4.pdf", template_pdf_a4(d))
    return buf.getvalue()
