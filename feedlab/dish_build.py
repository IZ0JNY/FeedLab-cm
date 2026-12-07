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
    rib_h_hub_mm: float = 120.0   # plate rib: height at the hub
    rib_h_rim_mm: float = 40.0    # plate rib: height at the rim
    rings_inner: int = 1          # rings between the hub and the rim (the rim ring is always there)
    strut_fracs: tuple = (0.6,)   # where the back struts hold the ribs (fraction of the radius); () = none
    strut_back_mm: float = 600.0  # distance of the strut node on the axis behind the vertex
    feed_legs: int = 4            # 3 or 4 legs from the rim to the feed
    gore_overlap_mm: float = 30.0  # mesh margin on each side of a gore (tied on the rib)
    roll_w_mm: float = 1000.0     # width of the mesh roll (cutting plan)
    gore_split: str = "auto"      # "auto" (the layout that wastes less) | "interi" (whole gores) | "metà" (halves)
    step_mm: float = 100.0        # step of the profile table (10 cm, as the spreadsheet's short table)
    correct_ribs: bool = False    # bend the ribs to F_rib so that the mesh makes F (see mesh_error)
    material: str = "alluminio"   # see MATERIALS
    sec_kind: str = "tubo quadro"  # see SECTIONS
    sec_b_mm: float = 20.0        # width (or outer Ø for round sections)
    sec_h_mm: float = 20.0        # depth, perpendicular to the mesh (for square/round = b)
    sec_t_mm: float = 2.0         # wall / flange thickness
    mesh_g_mm: float = 6.0        # mesh opening, centre to centre (square grid, or its equivalent)
    mesh_d_mm: float = 0.6        # wire Ø
    mesh_mat: str = "acciaio zincato"   # wire material (MATERIALS)
    hub_t_mm: float = 5.0         # hub plates thickness
    bar_mm: float = 6000.0        # commercial bar length
    mesh_fix: str = "piattina"    # how the mesh is held on the ribs: a key of MESH_FIX
    press_r: tuple = ()           # radii of the pressing rings in front of the mesh (mm), see press_rings
    press_rod_mm: float = 0.0     # Ø of the pressing rings' rod (0 = suggested, see press_rod)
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


# materials: density kg/m³, Young's modulus N/mm² (Ivan 6/12/2026: «materiale (alluminio suppongo) e le sezioni»)
MATERIALS = {"alluminio": (2700.0, 69000.0), "acciaio zincato": (7850.0, 200000.0), "acciaio inox": (7900.0, 193000.0)}
# sections of the ribs (b = width, h = depth perpendicular to the mesh, t = wall/flange); round: b = outer Ø
SECTIONS = ("tubo quadro", "tubo rettangolare", "tubo tondo", "tondo pieno", "piatto pieno", "profilato a L",
            "profilato a U", "profilato a T")
# standard square aluminium tubes (side, wall) tried by suggest_section, smallest first
STD_SQUARE = [(10, 1), (15, 1.5), (20, 1.5), (20, 2), (25, 2), (30, 2), (35, 2), (40, 2), (40, 3), (50, 3), (60, 3),
              (80, 3), (100, 4)]


def section_props(kind: str, b: float, h: float, t: float) -> dict:
    """Area (mm²), second moment for bending in the plane of the rib (mm⁴, neutral axis parallel to the mesh) and
    the depth of the section (mm, what the template is offset by)."""
    if kind == "tubo quadro":
        h = b
    if kind in ("tubo quadro", "tubo rettangolare"):
        bi, hi = b - 2 * t, h - 2 * t
        A = b * h - max(bi, 0) * max(hi, 0)
        I = (b * h ** 3 - max(bi, 0) * max(hi, 0) ** 3) / 12
        return {"A": A, "I": I, "h": h}
    if kind == "tubo tondo":
        di = max(b - 2 * t, 0)
        return {"A": math.pi / 4 * (b * b - di * di), "I": math.pi / 64 * (b ** 4 - di ** 4), "h": b}
    if kind == "tondo pieno":
        return {"A": math.pi / 4 * b * b, "I": math.pi / 64 * b ** 4, "h": b}
    if kind == "piatto pieno":
        return {"A": b * h, "I": b * h ** 3 / 12, "h": h}
    # open profiles: L (b × h, t), U (web b, flanges h, t: web against the mesh), T (flange b against the mesh, stem h)
    if kind == "profilato a L":
        parts = [(b, t, t / 2), (t, h - t, t + (h - t) / 2)]
    elif kind == "profilato a U":
        parts = [(b, t, t / 2), (t, h - t, t + (h - t) / 2), (t, h - t, t + (h - t) / 2)]
    else:
        parts = [(b, t, t / 2), (t, h - t, t + (h - t) / 2)]
    A = sum(w * hh for w, hh, _ in parts)
    yc = sum(w * hh * y for w, hh, y in parts) / A
    I = sum(w * hh ** 3 / 12 + w * hh * (y - yc) ** 2 for w, hh, y in parts)
    return {"A": A, "I": I, "h": h}


def section_name(d) -> str:
    k, b, h, t = d.sec_kind, d.sec_b_mm, d.sec_h_mm, d.sec_t_mm
    if k == "tubo quadro":
        return f"tubo quadro {b:g}×{b:g}×{t:g} mm"
    if k == "tubo tondo":
        return f"tubo tondo Ø {b:g}×{t:g} mm"
    if k == "tondo pieno":
        return f"tondo pieno Ø {b:g} mm"
    if k == "piatto pieno":
        return f"piatto {b:g}×{h:g} mm (di costa)"
    return f"{k} {b:g}×{h:g}×{t:g} mm"


def rib_mechanics(d) -> dict:
    """Mass per metre and how much the tip of a rib bends under its own weight and its share of the mesh, with the
    dish looking at the horizon (ribs horizontal: the worst case for gravity). Without struts the rib is a cantilever
    from the hub; with struts the part beyond the outermost strut is (a slightly optimistic estimate). Load: own
    weight uniform, mesh triangular (its share grows with r). Wind and ice are not included."""
    rho, E = MATERIALS.get(d.material, MATERIALS["alluminio"])
    sp = section_props(d.sec_kind, d.sec_b_mm, d.sec_h_mm, d.sec_t_mm)
    kg_m = sp["A"] * 1e-6 * rho
    g = 9.81e-3                                       # N per kg, per mm → N/mm loads with kg/m
    L = d.R - (max(d.strut_fracs) * d.R if d.strut_fracs else d.r_in)
    q = kg_m * g                                      # N/mm (kg/m × 9.81 N/kg / 1000 mm/m)
    nr = d.ribs_at(d.R)
    w0 = mesh_kg_m2(d) * 1e-6 * (2 * math.pi * d.R / nr) * 9.81      # N/mm at the tip from the mesh
    EI = E * sp["I"]
    delta = q * L ** 4 / (8 * EI) + 11 * w0 * L ** 4 / (120 * EI)
    tol = min(3.0, d.lam / 50)
    return {"kg_m": kg_m, "A": sp["A"], "I": sp["I"], "h": sp["h"], "L_free": L, "tip_mm": delta, "tol_mm": tol,
            "ok": delta <= tol}


def mesh_kg_m2(d) -> float:
    """Mass of a square wire mesh per m² of surface: two wires of Ø d every g mm → 2·(π·d²/4)/g mm³ per mm²."""
    rho = MATERIALS.get(d.mesh_mat, MATERIALS["acciaio zincato"])[0]
    return 2 * (math.pi * d.mesh_d_mm ** 2 / 4) / d.mesh_g_mm * 1e-3 * rho / 1000 * 1000


def mesh_solidity(d) -> float:
    """Solid fraction of the mesh seen by the wind: 1 − ((g − d)/g)²."""
    return min(1.0, 1 - ((d.mesh_g_mm - d.mesh_d_mm) / d.mesh_g_mm) ** 2)


WIND_KMH = (50, 80, 100, 130, 150)
DISCLAIMER = ("⚠️ Il carico del vento è solo una STIMA. Il carico vero si ricava dalle norme (EN 1991-1-4) o da una "
              "simulazione CFD, e il sostegno (telaio, costole, palo e plinto di fondazione) va verificato con "
              "un'analisi agli elementi finiti (FEM) o un calcolo strutturale fatto da un esperto di strutture. "
              "L'autore di cm-FeedLab non si prende alcuna responsabilità per danni a cose o persone.")


def wind_load(d) -> list[dict]:
    """ESTIMATE of the wind force on the dish facing the wind, q = ½·ρ·v² (ρ 1.25 kg/m³). Solid dish: Cf 1.4 on the
    aperture area. Mesh: the same Cf scaled by 1 − (1 − φ)² (φ = solid fraction; conservative, a porous screen never
    drags less than its solid fraction), plus the ribs and struts as bars (Cf 2.0 on their width). Not a design
    value: the load comes from the standard (EN 1991-1-4) or a CFD simulation, and the frame and ribs are checked with
    a finite element analysis (FEM) or a structural calculation."""
    A = math.pi * d.R ** 2 * 1e-6
    phi = mesh_solidity(d)
    k = 1 - (1 - phi) ** 2
    L = rib_lengths(d)
    bars = (d.n_ribs * L["full"] + (d.n_ribs * L["half"] if d.half_ribs else 0)
            + sum(t["L"] for t in strut_table(d)) * d.n_ribs) * d.sec_b_mm * 1e-6
    out = []
    for v in WIND_KMH:
        q = 0.5 * 1.25 * (v / 3.6) ** 2
        F_mesh = q * (1.4 * k * A + 2.0 * bars)
        out.append({"v": v, "q": q, "F_mesh_N": F_mesh, "F_solid_N": q * 1.4 * A, "kgf": F_mesh / 9.81})
    return out


def _bars(n_pieces: int, piece: float, bar: float) -> int:
    per = max(1, int(bar // piece)) if piece <= bar else 0
    return int(math.ceil(n_pieces / per)) if per else int(math.ceil(n_pieces * piece / bar))


def shopping_list(d) -> dict:
    """What to buy and the weights: ribs, half ribs, rings, struts and feed legs in commercial bars of the rib section
    (5 % allowance, ring pieces straight from rib to rib), mesh (net, with overlaps, roll length), perimeter cord,
    bolts and ties, hub plates; mass of every item and of the whole dish (feed and mount not included)."""
    rho = MATERIALS.get(d.material, MATERIALS["alluminio"])[0]
    mech = rib_mechanics(d)
    kgm = mech["kg_m"]
    L = rib_lengths(d)
    rows = []
    tot = 0.0

    def add(item, qty, note, kg):
        nonlocal tot
        rows.append((item, qty, note, kg))
        tot += kg

    sec = section_name(d)
    pieces = [("Costole intere", d.n_ribs, 1.05 * L["full"])]
    if d.half_ribs:
        pieces.append(("Mezze costole", d.n_ribs, 1.05 * L["half"]))
    for g in ring_table(d):
        pieces.append((f"Anello r {g['r'] / 10:.0f} cm (pezzi dritti)", g["ribs"], g["chord"] * 1.03))
    for t in strut_table(d):
        pieces.append((f"Puntoni a r {t['r'] / 10:.0f} cm", d.n_ribs, t["L"] * 1.03))
    lg = feed_legs(d)
    pieces.append(("Gambe del feed", lg["n"], lg["L"] * 1.03))
    bars_tot, metres = 0, 0.0
    for name, n, piece in pieces:
        b = _bars(n, piece, d.bar_mm)
        bars_tot += b
        metres += n * piece / 1000
        add(name, f"{n} × {piece / 10:.1f} cm", f"{sec}: {b} {'barra' if b == 1 else 'barre'} da {d.bar_mm / 1000:g} m",
            n * piece / 1000 * kgm)
    cp = cutting_plan(d)
    A = mesh_area(d) / 1e6
    buy = cp["roll_len"] * cp["roll_w"] / 1e6
    mk = mesh_kg_m2(d)
    add("Rete", f"{buy:.1f} m² da comprare",
        f"maglia {d.mesh_g_mm:g} mm, filo {d.mesh_d_mm:g} mm ({d.mesh_mat}, {mk:.2f} kg/m²): {A:.1f} m² netti, "
        f"{cp['roll_len'] / 1000:.1f} m di rotolo largo {cp['roll_w'] / 10:g} cm, scarto {100 * cp['waste']:.0f} %",
        A * mk * (1 + _overlap_pct(d) / 100))
    add("Cordino perimetrale", f"{1.1 * math.pi * d.D_mm / 1000:.1f} m", "non elastico (Dyneema o nylon), +10 % per i nodi",
        0.0)
    hub_kg = 2 * math.pi / 4 * (d.hub_mm ** 2 - d.mast_mm ** 2) * d.hub_t_mm * 1e-9 * rho
    add("Piastre del mozzo", "2", f"Ø {d.hub_mm / 10:g} cm, spessore {d.hub_t_mm:g} mm ({d.material})", hub_kg)
    nb = 2 * d.n_ribs + 2 * d.n_ribs * len(d.strut_fracs) + sum(g["ribs"] for g in ring_table(d)) + 2 * lg["n"]
    add("Viteria", f"{nb} bulloni M6 con dado", "mozzo, puntoni, anelli e gambe (inox A2), più una scorta",
        nb * 0.012)
    for item, qty, note, kg in fix_rows(d):
        add(item, qty, note, kg)
    pt = press_table(d)
    if pt:
        rod = press_rod(d)
        L = sum(t["cut"] for t in pt)
        nb = sum(t["pieces"] for t in pt)
        kg = math.pi / 4 * rod ** 2 * L * 1e-9 * MATERIALS["alluminio"][0]
        add("Anelli pressori", f"{len(pt)} × tondo pieno Ø {rod:g} mm",
            f"alluminio, {L / 1000:.1f} m ({nb} {'barra' if nb == 1 else 'barre'} da {d.bar_mm / 1000:g} m), "
            f"anelli Ø {', '.join(f'{t['D'] / 10:.1f}' for t in pt)} cm", kg)
        nf = sum(t["ribs"] for t in pt)
        add("Fissaggi degli anelli pressori", f"{nf} cavallotti a U (o viti con rondella)",
            f"uno per costola su ogni anello, inox, più {len(pt)} manicotti di giunzione", nf * 0.01)
    return {"rows": rows, "total_kg": tot, "bars": bars_tot, "metres": metres, "mesh_net_m2": A, "mesh_buy_m2": buy,
            "mesh_kg": A * mk * (1 + _overlap_pct(d) / 100)}


def suggest_section(d) -> tuple[float, float]:
    """Smallest standard square tube of the material whose tip deflection stays within λ/50 (at most 3 mm)."""
    for a, t in STD_SQUARE:
        if rib_mechanics(replace(d, sec_kind="tubo quadro", sec_b_mm=a, sec_h_mm=a, sec_t_mm=t))["ok"]:
            return float(a), float(t)
    return float(STD_SQUARE[-1][0]), float(STD_SQUARE[-1][1])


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
    if d.press_r:
        # pressing rings: the mesh is pushed back onto the paraboloid along each ring, see press_factor
        y = r[:, None] * np.cos(al)[:, None] * np.tan(phi)
        a = (r * np.sin(al))[:, None]
        zm = rho ** 2 / (4 * Fr) + (zm - rho ** 2 / (4 * Fr)) * press_factor(d, r[:, None], y, a)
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


# -------------------------------------------------------------------- pressing rings (Ivan 7/12/2026)
# «si inseriscono degli anelli davanti, noi li chiamiamo anelli pressori... 2 o 3 anelli in funzione del diametro
# della parabola, che vanno a pressare la rete e ricreare la rotondità»: hoops bent to the circle of the paraboloid at
# radius r_k, in front of the mesh, held to every rib. Between the ribs the flat mesh lies in front of the paraboloid
# by Δz = (a² − y²) / 4F (a = half gap, y from the middle of the gap): the ring pushes it back onto the paraboloid.
def press_factor(d: RibDish, x, y, a, n_terms: int = 15):
    """How much of the flat-mesh error Δz is left at radius x, y from the middle of the gap (half gap a), with the
    mesh held at Δz = 0 along the pressing rings. Model: the mesh as a membrane with the same tension in every
    direction, held on the ribs (y = ±a) and on the rings (x = r_k), loaded so that far from any ring it is flat from
    rib to rib (the error of mesh_error). In a cell the solution of ∇²u = −2c, u = 0 on its sides, is
    u = c·[(a² − y²) − Σ B_n·cos(k_n·y)·H_n(x)], n odd, k_n = nπ/2a, B_n = 32a²(−1)^((n−1)/2)/(nπ)³ (the Fourier
    series of a² − y²), H_n = 1 on a ring and falling as e^(−k_n·distance): the ring helps for about one gap width
    on each side. The rim and the hub are not held (the perimeter cord runs straight from rib to rib).
    Returns u / Δz (0 on a ring, 1 far from the rings)."""
    rr = np.array(sorted(float(q) for q in d.press_r), float)
    x, y, a = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float), np.asarray(a, float))
    lo = np.full(x.shape, -np.inf)
    hi = np.full(x.shape, np.inf)
    for q in rr:
        lo = np.where((q <= x) & (q > lo), q, lo)
        hi = np.where((q > x) & (q < hi), q, hi)
    corr = np.zeros(x.shape)
    for n in range(1, 2 * n_terms, 2):
        k = n * np.pi / (2 * a)
        B = 32 * a * a * (-1) ** ((n - 1) // 2) / (n * np.pi) ** 3
        has_lo, has_hi = np.isfinite(lo), np.isfinite(hi)
        dl = np.where(has_lo, x - lo, 0.0)
        dh = np.where(has_hi, hi - x, 0.0)
        L = np.where(has_lo & has_hi, hi - lo, dl + dh + 1.0)
        both = np.where(has_lo & has_hi, (np.exp(-k * dl) - np.exp(-k * (2 * L - dl)) + np.exp(-k * dh)
                                          - np.exp(-k * (2 * L - dh))) / np.maximum(1 - np.exp(-2 * k * L), 1e-300), 0)
        H = np.where(has_lo & has_hi, both, np.where(has_lo, np.exp(-k * dl), np.where(has_hi, np.exp(-k * dh), 0.0)))
        corr = corr + B * np.cos(k * y) * H
    u0 = np.maximum(a * a - y * y, 1e-12)
    return np.clip(1 - corr / u0, 0.0, 1.0)


def press_rings(d: RibDish, n: int) -> tuple:
    """Radii (mm) of n pressing rings that make the mesh error smallest (rms with the feed at the mesh's focus):
    coordinate search from rings spread evenly over the area of the dish."""
    if n <= 0:
        return ()
    base = replace(d, correct_ribs=False)
    lo_r, hi_r = d.r_in + 0.15 * (d.R - d.r_in), d.R - 0.01 * d.R

    def cost(rr):
        return mesh_error(replace(base, press_r=tuple(sorted(rr))), nr=120, nphi=12)["rms_path_fit_mm"]

    rr = [d.R * math.sqrt((k + 0.7) / (n + 0.4)) for k in range(n)]
    rr = [min(hi_r, max(lo_r, q)) for q in rr]
    step = 0.08 * d.R
    best = cost(rr)
    while step > 0.004 * d.R:
        moved = False
        for i in range(n):
            for sgn in (1, -1):
                tr = list(rr)
                tr[i] = min(hi_r, max(lo_r, tr[i] + sgn * step))
                c = cost(tr)
                if c < best - 1e-9:
                    rr, best, moved = tr, c, True
        if not moved:
            step *= 0.5
    return tuple(round(q / 5) * 5 for q in sorted(rr))            # 5 mm: what one marks on a rib


def suggest_press_n(d: RibDish) -> int:
    """Pressing rings suggested: the fewest (at most 4) that halve the rms error of the flat mesh (feed at the mesh's
    focus); 2 or 3 on most dishes, as Ivan uses («2 o 3 anelli in funzione del diametro della parabola»). None when
    the mesh is already within 0.25 mm rms of path."""
    base = replace(d, correct_ribs=False, press_r=())
    e0 = mesh_error(base)["rms_path_fit_mm"]
    if e0 < 0.25:
        return 0
    for n in range(1, 5):
        if mesh_error(replace(base, press_r=press_rings(base, n)))["rms_path_fit_mm"] <= 0.55 * e0:
            return n
    return 4


def press_rod(d: RibDish) -> float:
    """Ø (mm) of the rod of the pressing rings: the user's, or a solid aluminium round bar that bends to a ring and
    spans the gap between two ribs without giving way to the mesh tension: about 1/60 of the largest span, 6–12 mm."""
    if d.press_rod_mm:
        return d.press_rod_mm
    if not d.press_r:
        return 0.0
    span = max(2 * q * math.sin(math.pi / d.ribs_at(q)) for q in d.press_r)
    return float(min((6, 8, 10, 12), key=lambda v: (v < span / 60, abs(v - span / 60))))


def press_table(d: RibDish) -> list[dict]:
    """Pressing rings: radius, Ø, depth, distance along the rib from the hub end (to mark), cut length of the rod
    (circumference + 10 cm for the joint sleeve), pieces of commercial bar, how many fixings (one on every rib)."""
    out = []
    rod = press_rod(d)
    for q in sorted(d.press_r):
        circ = 2 * math.pi * q
        cut = circ + 100.0
        out.append({"r": q, "D": 2 * q, "z": d.z(q), "below_rim": d.depth - d.z(q), "s": d.arc(q) - d.arc(d.r_in),
                    "circ": circ, "cut": cut, "pieces": int(math.ceil(cut / d.bar_mm)), "ribs": d.ribs_at(q),
                    "rod": rod})
    return out


# -------------------------------------------------------------------- up to which frequency the mesh works
MESH_BANDS = ((1296.0, "23 cm"), (2320.0, "13 cm"), (3400.0, "9 cm"), (5760.0, "6 cm"), (10368.0, "3 cm"))
MESH_T_GOOD, MESH_T_OK = 20.0, 15.0              # dB through the mesh: 1 % and 3 % of the power (KB2SA, Otoshi)


def mesh_bands(d: RibDish) -> dict:
    """Up to which frequency this dish works: the mesh (Otoshi's square-grid formula, as the rest of FeedLab: at least
    20 dB of loss through it is good, 1 % of the power and ~3 K of ground noise; 15 dB, 3 %, still usable) and the
    surface (rms path error of the flat gores, with the feed at the mesh's focus and the pressing rings: Ruze loss
    within 0.5 dB). For each band of FeedLab: the loss through the mesh, the leakage, the Ruze loss and a verdict.
    Ivan (7/12/2026): «in generale fino a 6 cm, i 3 cm no»."""
    from .reflector import mesh_transmission_db
    g, w = d.mesh_g_mm, d.mesh_d_mm
    v = math.log(1.0 / (1.0 - math.exp(-math.pi * w / g)))
    f_of_T = lambda T: C_MM_GHZ / (2 * g * v * 10 ** (T / 20)) * 1000          # MHz
    e = mesh_error(d)
    rms = e["rms_path_fit_mm"]
    f_surf = C_MM_GHZ * 1000 * math.sqrt(0.5 / 685.8) / max(0.5 * rms, 1e-6)  # Ruze 0.5 dB, normal error = path/2
    rows = []
    for f, name in MESH_BANDS:
        lam = C_MM_GHZ / (f / 1000)
        T = mesh_transmission_db(g, w, lam)
        ruze = -685.8 * (0.5 * rms / lam) ** 2
        if f > 6000:
            verdict = "no"
        elif T >= MESH_T_GOOD and -ruze <= 0.5:
            verdict = "sì"
        elif T >= MESH_T_OK and -ruze <= 1.0:
            verdict = "al limite"
        else:
            verdict = "no"
        rows.append({"f": f, "band": name, "T_db": T, "leak_pct": 100 * 10 ** (-T / 10), "ruze_db": ruze,
                     "verdict": verdict})
    def g_for(f):                                     # largest opening that still gives 20 dB with this wire
        lam = C_MM_GHZ / (f / 1000)
        lo, hi = w * 1.05, 100.0
        for _ in range(60):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if mesh_transmission_db(m, w, lam) >= MESH_T_GOOD else (lo, m)
        return lo
    for q in rows:
        q["g_max_mm"] = g_for(q["f"]) if q["f"] < 6000 else None
    return {"rows": rows, "f_good": f_of_T(MESH_T_GOOD), "f_ok": f_of_T(MESH_T_OK), "f_surface": f_surf,
            "f_max": min(f_of_T(MESH_T_GOOD), f_surf, 6000.0)}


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


def cutting_plan(d: RibDish, cut_gap_mm: float = 20.0) -> dict:
    """The layout chosen by `gore_split`: whole gores, halves, or (auto) the one that wastes less mesh."""
    whole = _cutting_plan(d, cut_gap_mm, False)
    if d.gore_split == "interi" and whole["fits"]:
        return whole
    half = _cutting_plan(d, cut_gap_mm, True)
    if d.gore_split == "metà" or not whole["fits"]:
        return half
    return half if half["roll_len"] < 0.9 * whole["roll_len"] else whole


STRIP_SCREW_MM = 150.0                           # pitch of the screws of the pressure strip on the rib


MESH_FIX = {
    "piattina": "piattina di spinta avvitata (consigliata)",
    "viti con rondella": "viti autofilettanti con rondella larga",
    "autoforanti": "viti autoforanti con testa a rondella",
    "filo": "legature in filo inox",
}
FIX_PITCH_MM = {"piattina": 150.0, "viti con rondella": 100.0, "autoforanti": 100.0, "filo": 75.0}


def fix_rows(d) -> list[tuple]:
    """Shopping rows (item, quantity, notes, kg) for the way the mesh is held on the ribs. Cable ties are not
    offered: the sun breaks them (Ivan)."""
    L = rib_lengths(d)
    lens = [(d.n_ribs, L["full"])] + ([(d.n_ribs, L["half"])] if d.half_ribs else [])
    p = FIX_PITCH_MM.get(d.mesh_fix, 150.0)
    n_pts = sum(n * (int(math.ceil(Lp / p)) + 1) for n, Lp in lens)
    if d.mesh_fix == "piattina":
        w, t = strip_dims(d)
        sb = sum(_bars(n, Lp, d.bar_mm) for n, Lp in lens)
        sm = sum(n * Lp for n, Lp in lens) / 1000
        return [("Piattina di spinta", f"{sum(n for n, _ in lens)} × {L['full'] / 10:.1f} cm"
                 + (f" + {d.n_ribs} × {L['half'] / 10:.1f} cm" if d.half_ribs else ""),
                 f"piatto di alluminio {w:g}×{t:g} mm sopra la rete, per tutta la lunghezza di ogni costola: "
                 f"{sm:.1f} m, {sb} barre da {d.bar_mm / 1000:g} m", sm * w * t * 1e-6 * 2700),
                ("Viti della piattina", f"{n_pts} viti autofilettanti inox Ø 3,9 (o rivetti Ø 4)",
                 f"una ogni {p / 10:g} cm e una a ogni capo; foro Ø 3 nella costola, Ø 4,5 nella piattina",
                 n_pts * 0.0015)]
    if d.mesh_fix == "viti con rondella":
        return [("Viti con rondella", f"{n_pts} viti autofilettanti inox Ø 4,2 × 13 + {n_pts} rondelle larghe "
                 f"4,3 × 20 mm", f"una ogni {p / 10:g} cm sul centro della costola; foro Ø 3,3; la rondella larga "
                 f"schiaccia la rete senza tagliarla", n_pts * 0.003)]
    if d.mesh_fix == "autoforanti":
        thin = d.sec_t_mm and d.sec_t_mm < 1.5 and d.sec_kind not in ("tondo pieno", "piatto pieno")
        return [("Viti autoforanti", f"{n_pts} autoforanti inox Ø 4,2 × 13 con testa a rondella (wafer o rondella "
                 f"EPDM)", f"una ogni {p / 10:g} cm, senza preforare"
                 + ("; parete della costola sotto 1,5 mm: la vite tiene poco, meglio la piattina" if thin else ""),
                 n_pts * 0.0025)]
    tie = 2 * (d.sec_b_mm + d.sec_h_mm) + 60.0
    return [("Filo per legature", f"{n_pts * tie / 1000 * 1.1:.0f} m di filo inox Ø 0,8 mm",
             f"{n_pts} legature, una ogni {p / 10:g} cm intorno alla costola (≈ {tie / 10:.0f} cm l'una), "
             f"ritorte con la pinza", n_pts * tie / 1000 * 1.1 * 0.004)]


def fix_note(d) -> str:
    """One line on how the mesh is held on the ribs, for the drawings and the steps."""
    p = FIX_PITCH_MM.get(d.mesh_fix, 150.0) / 10
    if d.mesh_fix == "piattina":
        return f"piattina di spinta {strip_name(d)} su tutta la costola, una vite ogni {p:g} cm"
    if d.mesh_fix == "viti con rondella":
        return f"vite inox Ø 4,2 con rondella larga 20 mm ogni {p:g} cm"
    if d.mesh_fix == "autoforanti":
        return f"autoforante inox Ø 4,2 con testa a rondella ogni {p:g} cm"
    return f"legatura in filo inox Ø 0,8 intorno alla costola ogni {p:g} cm"


STD_FLATS = [(15, 2), (20, 2), (20, 3), (25, 2), (25, 3), (30, 3), (40, 3), (50, 4)]   # aluminium flat bars (mm)


def strip_dims(d) -> tuple[float, float]:
    """Aluminium pressure strip (width, thickness, mm) that holds the mesh on a rib: the standard flat bar at least as
    wide as the rib (15 mm minimum, so a Ø 4.5 hole leaves 5 mm each side); 3 mm thick from 25 mm or on dishes of
    3 m and more, where the strip must stay straight between screws under the pull of a well stretched mesh."""
    b = max(15.0, d.sec_b_mm)
    t_min = 3.0 if (b > 20 or d.D_mm >= 3000) else 2.0
    for w, t in STD_FLATS:
        if w >= b - 0.01 and t >= t_min:
            return float(w), float(t)
    return float(round(b)), 4.0


def strip_w_mm(d) -> float:
    return strip_dims(d)[0]


def strip_name(d) -> str:
    w, t = strip_dims(d)
    return f"{w:g}×{t:g}"


ROLL_WIDTHS = (100, 120, 150, 200)               # cm, common widths of mesh rolls
# widths (cm) of the rolls in DIY stores (Dec 2026): Leroy Merlin, Tecnomat (ex Bricoman), Bricofer, OBI, ManoMano,
# Hornbach, B&Q, Home Depot.
# Sheets also have a length limit (cm).
MESH_STOCK = {
    "rete elettrosaldata zincata (Europa)": {"w": (50, 60, 80, 90, 100, 120, 125, 150, 180, 200), "max_len": None},
    "rete esagonale (tripla torsione)": {"w": (50, 80, 90, 100, 150), "max_len": None},
    "zanzariera in alluminio o fibra (Europa)": {"w": (60, 80, 100, 120, 150, 160), "max_len": None},
    "hardware cloth o screen (USA: 24, 36, 48, 60 pollici)": {"w": (61, 91, 122, 152), "max_len": None},
    "lamiera stirata o forata (fogli)": {"w": (100, 125), "max_len": {100: 200, 125: 250}},
}


def roll_options(d: RibDish, widths=None, max_len=None) -> list[dict]:
    """Mesh to buy and waste for the given roll widths (default: the common ones) plus the one typed, whole gores
    and halves. `max_len` {width: cm}: sheets, a strip longer than the sheet is left out."""
    out = []
    for w in sorted(set(widths or ROLL_WIDTHS) | {round(d.roll_w_mm / 10)}):
        for split in ("interi", "metà"):
            dd = replace(d, roll_w_mm=w * 10.0, gore_split=split)
            whole = _cutting_plan(dd, 20.0, False)
            if split == "interi" and not whole["fits"]:
                continue
            cp = whole if split == "interi" else _cutting_plan(dd, 20.0, True)
            if max_len and w in max_len and cp["strip_len"] > 10 * max_len[w]:
                continue
            out.append({"w_cm": w, "split": split, "roll_m": cp["roll_len"] / 1000, "strip_cm": cp["strip_len"] / 10,
                        "m2": cp["roll_len"] * cp["roll_w"] / 1e6, "waste": cp["waste"], "per_strip": cp["per_strip"],
                        "typed": w == round(d.roll_w_mm / 10) and w not in (widths or ROLL_WIDTHS)})
    return out


def _cutting_plan(d: RibDish, cut_gap_mm: float, halves: bool) -> dict:
    """How the gores come out of a mesh roll of width `roll_w_mm`. The gore length runs along the roll; across it the
    gores lie side by side, one pointing up and the next down, so that a wide end sits beside a narrow one. Centre
    pitch between two neighbours = max over the length of (half width of one + half width of the other, reversed)
    + a cutting gap. If one gore (with its margins) is wider than the roll, it is cut in two halves along its middle
    with a seam (one more margin on the straight edge), and the halves are nested the same way.
    Returns the pieces per strip, the strips, the roll length, the waste and the placed outlines (mm, x across the
    roll, y along it) for the drawing and the DXF."""
    g = gore(d)
    m = d.gore_overlap_mm
    y, hw = g["y"], g["half"] + m
    W = d.roll_w_mm
    fits = 2 * float(hw.max()) + cut_gap_mm <= W
    if halves:                                   # half gore: from the seam line (x = 0, with margin m) to the rib side
        right = hw.copy()
        left = np.full_like(hw, m)
        n_pieces = 2 * d.n_ribs
    else:
        right = hw.copy()
        left = hw.copy()
        n_pieces = d.n_ribs
    L = float(y[-1])
    yy = np.linspace(0, L, 400)
    r_up = np.interp(yy, y, right); l_up = np.interp(yy, y, left)
    if halves:                                   # the next half is turned head to tail AND mirrored: the two slanted
        r_dn = np.interp(L - yy, y, left)        # edges face each other and a pair fills a rectangle about as wide
        l_dn = np.interp(L - yy, y, right)       # as half the rim end plus half the hub end of a gore
    else:
        r_dn = np.interp(L - yy, y, right); l_dn = np.interp(L - yy, y, left)
    # neighbours alternate: up then down. pitch between the centre lines: right of up + left of down (reversed)
    pitch = float((r_up + l_dn).max()) + cut_gap_mm
    pitch2 = float((r_dn + l_up).max()) + cut_gap_mm
    placed, x = [], float(max(l_up.max(), 0))
    k = 0
    while True:
        up = k % 2 == 0
        lw = l_up if up else l_dn
        rw = r_up if up else r_dn
        if k == 0:
            x = float(lw.max()) + 0.5 * cut_gap_mm
        if x + float(rw.max()) + 0.5 * cut_gap_mm > W + 1e-6:
            break
        placed.append((x, up))
        x += pitch if up else pitch2
        k += 1
    k = max(1, len(placed))
    if not placed:                               # even a half gore is wider than the roll: one per strip, it overflows
        placed = [(float(l_up.max()), True)]
    strips = int(math.ceil(n_pieces / k))
    strip_len = L + cut_gap_mm
    roll_len = strips * strip_len
    area_pieces = n_pieces * float(np.trapezoid(r_up + l_up, yy) if hasattr(np, "trapezoid") else np.trapz(r_up + l_up, yy))
    outlines = []
    left_n = n_pieces
    for sidx in range(strips):
        y0 = sidx * strip_len + 0.5 * cut_gap_mm
        for xc, up in placed:
            if left_n <= 0:
                break
            lw, rw = (l_up, r_up) if up else (l_dn, r_dn)
            pts = [(xc + a, y0 + b) for a, b in zip(rw, yy)] + [(xc - a, y0 + b) for a, b in zip(lw[::-1], yy[::-1])]
            outlines.append({"pts": pts, "x": xc, "y0": y0, "up": up, "strip": sidx})
            left_n -= 1
    return {"halves": halves, "pieces": n_pieces, "per_strip": k, "strips": strips, "strip_len": strip_len,
            "roll_len": roll_len, "roll_w": W, "waste": max(0.0, 1 - area_pieces / (W * roll_len)),
            "outlines": outlines, "L": L, "fits": fits}


def cutting_dxf(d: RibDish) -> str:
    """The roll with the gores laid out 1:1 (mm): CUT = the gores, MARKS = the roll edges and the strip cuts."""
    cp = cutting_plan(d)
    x = _Dxf()
    W, Lr = cp["roll_w"], cp["roll_len"]
    x.poly([(0, 0), (W, 0), (W, Lr), (0, Lr)], "MARKS", closed=True)
    for i in range(1, cp["strips"]):
        x.line((0, i * cp["strip_len"]), (W, i * cp["strip_len"]), "MARKS")
    for k, o in enumerate(cp["outlines"]):
        x.poly(o["pts"], "CUT", closed=True)
        x.text((o["x"] - 20, o["y0"] + 0.5 * cp["L"]), f"{k + 1}", h=40)
    x.text((0, -80), f"MESH ROLL {W / 10:g} cm x {Lr / 1000:.2f} m  {cp['pieces']} "
                     f"{'half gores' if cp['halves'] else 'gores'}  waste {100 * cp['waste']:.0f} %", h=30)
    x.designer((0, -130), h=30)
    return x.out()


def cut_options(d: RibDish, stock: str | None = None) -> list[dict]:
    """The cutting options offered to the user, least mesh to buy first (whole gores first on a tie). `stock`: a
    key of MESH_STOCK, whose widths are tried (with the width typed)."""
    st_ = MESH_STOCK.get(stock or "", {})
    return sorted(roll_options(d, st_.get("w"), st_.get("max_len")), key=lambda o: (round(o["m2"], 1), o["split"] != "interi", o["w_cm"]))


def fig_strip(d: RibDish, height: int = 0):
    """Small view of one strip of the roll with its pieces, to compare the cutting options."""
    import plotly.graph_objects as go
    cp = cutting_plan(d)
    W, sl = cp["roll_w"] / 10, cp["strip_len"] / 10
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=[0, sl, sl, 0, 0], y=[0, 0, W, W, 0], mode="lines", fill="toself",
                             fillcolor="rgba(149,165,166,0.18)", line=dict(color="#7f8c8d", width=1.2),
                             hoverinfo="skip", showlegend=False))
    s0 = [o for o in cp["outlines"] if o["strip"] == 0]
    lo = min(min(p[0] for p in o["pts"]) for o in s0)
    hi = max(max(p[0] for p in o["pts"]) for o in s0)
    sh = max(0.0, (cp["roll_w"] - (hi - lo)) / 2 - lo)
    for o in s0:
        fig.add_trace(go.Scatter(x=[p[1] / 10 for p in o["pts"]] + [o["pts"][0][1] / 10],
                                 y=[(p[0] + sh) / 10 for p in o["pts"]] + [(o["pts"][0][0] + sh) / 10],
                                 mode="lines", fill="toself", fillcolor="rgba(39,174,96,0.3)",
                                 line=dict(color="#27ae60", width=1), hoverinfo="skip", showlegend=False))
    fig.update_xaxes(visible=False, range=[-0.03 * sl, 1.03 * sl])
    fig.update_yaxes(visible=False, scaleanchor="x", scaleratio=1, range=[-0.1 * W, 1.1 * W])
    if height <= 0:                              # true proportions at the ~320 px of a column
        height = int(min(320, max(90, 320 * 1.2 * W / (1.06 * sl))))
    fig.update_layout(height=height, margin=dict(l=4, r=4, t=4, b=4), plot_bgcolor="white")
    return fig


def strip_png(d: RibDish, max_w_cm: float = 200.0) -> bytes:
    """One strip of the roll with its pieces (PNG). The picture is always as tall as a `max_w_cm` roll, so the
    options of one dish are drawn at the same scale and the narrower rolls look narrower."""
    plt = _plt()
    from matplotlib.patches import Polygon
    cp = cutting_plan(d)
    W, sl = cp["roll_w"] / 10, cp["strip_len"] / 10
    H = max(max_w_cm, W)
    fig = plt.figure(figsize=(3.2, 3.2 * 1.1 * H / (1.04 * sl)), dpi=110)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.add_patch(Polygon([(0, 0), (sl, 0), (sl, W), (0, W)], closed=True, fc="#e5e8e8", ec="#7f8c8d", lw=1))
    s0 = [o for o in cp["outlines"] if o["strip"] == 0]
    lo = min(min(p[0] for p in o["pts"]) for o in s0)
    hi = max(max(p[0] for p in o["pts"]) for o in s0)
    sh = max(0.0, (cp["roll_w"] - (hi - lo)) / 2 - lo)
    for o in s0:
        ax.add_patch(Polygon([(p[1] / 10, (p[0] + sh) / 10) for p in o["pts"]], closed=True, fc="#b7e4c7",
                             ec="#1e8449", lw=0.8))
    ax.set_xlim(-0.02 * sl, 1.02 * sl); ax.set_ylim(-0.05 * H + (W - H) / 2, 1.05 * H + (W - H) / 2)
    ax.set_aspect("equal"); ax.axis("off")
    buf = io.BytesIO(); fig.savefig(buf, format="png"); plt.close(fig)
    return buf.getvalue()


def cutting_steps(d: RibDish) -> list[str]:
    """The cutting plan in a few steps, for the app and the PDF."""
    cp = cutting_plan(d)
    g = gore(d)
    m = d.gore_overlap_mm
    st = [f"Stendi il rotolo (largo {cp['roll_w'] / 10:g} cm) e segna un taglio dritto ogni {cp['strip_len'] / 10:.1f} cm: "
          f"ottieni {cp['strips']} strisce.",
          (f"Su ogni striscia disegna {cp['per_strip']} metà di spicchio come nel disegno ②: ogni metà è lunga "
           f"{g['len'] / 10:.1f} cm, larga {g['w_in'] / 20 + 2 * m / 10:.1f} cm dal lato del mozzo e "
           f"{g['w_rim'] / 20 + 2 * m / 10:.1f} cm dal lato del bordo (sormonto della cucitura compreso); "
           f"una metà sì e una no è girata testa-coda e a specchio, così i lati obliqui stanno affiancati."
           if cp["halves"] else
           ("Su ogni striscia disegna uno spicchio" if cp["per_strip"] == 1 else
            f"Su ogni striscia disegna {cp['per_strip']} spicchi")
           + f" con le misure dello spicchio: lungo {g['len'] / 10:.1f} cm, largo {g['w_in'] / 10 + 2 * m / 10:.1f} cm "
           f"dal lato del mozzo e {g['w_rim'] / 10 + 2 * m / 10:.1f} cm dal lato del bordo."
           + (" Gli spicchi si alternano: uno con la parte larga in alto e il successivo in basso."
              if cp["per_strip"] > 1 else "")),
          f"Taglia lungo il contorno verde: comprende già {m / 10:g} cm di sormonto per lato, che si appoggia "
          f"sulla costola."]
    if cp["halves"]:
        st.append("Poi cuci le due metà di ogni spicchio lungo la mezzeria, sovrapponendole di un sormonto: così "
                  "si spreca molta meno rete che tagliando gli spicchi interi.")
    st.append((f"Servono {cp['pieces']} metà, cioè {d.n_ribs} spicchi" if cp["halves"] else
               f"Servono {cp['pieces']} spicchi")
              + ", uno per ogni spazio tra due costole. Il DXF 1:1 del piano di taglio e quello dello spicchio sono "
                "nel pacchetto.")
    return st


def fig_cutting(d: RibDish, height: int = 470):
    """① one gore, large and dimensioned; ② how the gores lie on the roll (first strips), with the cuts."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    cp = cutting_plan(d)
    g = gore(d)
    m = d.gore_overlap_mm
    W, sl = cp["roll_w"], cp["strip_len"]
    fig = make_subplots(rows=1, cols=2, column_widths=[0.32, 0.68], horizontal_spacing=0.06,
                        subplot_titles=("① Uno spicchio (misure in cm)",
                                        f"② Sul rotolo largo {W / 10:g} cm: {cp['strips']} strisce da "
                                        f"{sl / 10:.1f} cm"))
    green, red, grey = "#27ae60", "#c0392b", "#7f8c8d"
    y, hw = g["y"] / 10, g["half"] / 10
    mo = m / 10
    xo = list(hw + mo) + list(-(hw + mo))[::-1] + [hw[0] + mo]
    yo = list(y) + list(y)[::-1] + [y[0]]
    fig.add_trace(go.Scatter(x=xo, y=yo, mode="lines", fill="toself", fillcolor="rgba(39,174,96,0.22)",
                             line=dict(color=green, width=2), name="rete da tagliare (con il sormonto)",
                             hoverinfo="skip", legendgroup="a"), row=1, col=1)
    for sg in (1, -1):
        fig.add_trace(go.Scatter(x=list(sg * hw), y=list(y), mode="lines", line=dict(color=red, width=1.5, dash="dash"),
                                 name="linea della costola", showlegend=sg == 1, hoverinfo="skip", legendgroup="b"),
                      row=1, col=1)
    if cp["halves"]:
        fig.add_trace(go.Scatter(x=[0, 0], y=[y[0], y[-1]], mode="lines", line=dict(color="#2c3e50", width=1.5, dash="dot"),
                                 name="cucitura delle due metà", hoverinfo="skip"), row=1, col=1)
    L = float(y[-1])

    def dim(x0, y0, x1, y1, text, col, xshift=0, yshift=0):
        fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref=f"x{col}", yref=f"y{col}", axref=f"x{col}", ayref=f"y{col}",
                           showarrow=True, arrowhead=2, arrowside="end+start", arrowwidth=1.2, text="")
        fig.add_annotation(x=(x0 + x1) / 2, y=(y0 + y1) / 2, xref=f"x{col}", yref=f"y{col}", text=text,
                           showarrow=False, xshift=xshift, yshift=yshift, font=dict(size=12),
                           bgcolor="rgba(255,255,255,0.85)")

    wr = hw[-1] + mo
    dim(-wr, L + 0.06 * L, wr, L + 0.06 * L, f"{2 * wr:.1f}", 1, yshift=10)
    dim(-(hw[0] + mo) - 0.02 * L, -0.05 * L, hw[0] + mo + 0.02 * L, -0.05 * L, f"{2 * (hw[0] + mo):.1f}", 1, yshift=-12)
    dim(wr + 0.12 * L, 0, wr + 0.12 * L, L, f"{L:.1f}", 1, xshift=24)
    for f in (0.25, 0.5, 0.75):                  # widths along the gore, to draw it on the mesh
        yy = f * L
        w = float(np.interp(yy, y, hw)) + mo
        fig.add_trace(go.Scatter(x=[-w, w], y=[yy, yy], mode="lines", line=dict(color=grey, width=0.8, dash="dot"),
                                 showlegend=False, hoverinfo="skip"), row=1, col=1)
        fig.add_annotation(x=-w, y=yy, xref="x1", yref="y1", text=f"{yy:.0f} → {2 * w:.1f}", showarrow=False,
                           xanchor="right", xshift=-4, font=dict(size=11, color=grey))
    fig.add_annotation(x=0, y=L, xref="x1", yref="y1", text="verso il bordo", showarrow=False, yshift=34,
                       font=dict(size=11))
    fig.add_annotation(x=0, y=0, xref="x1", yref="y1", text="verso il mozzo", showarrow=False, yshift=-34,
                       font=dict(size=11))
    wm = float(np.interp(0.62 * L, y, hw)) + mo
    fig.add_annotation(x=wm - 0.5 * mo, y=0.62 * L, xref="x1", yref="y1", ax=wr + 0.12 * L, ay=0.8 * L, axref="x1",
                       ayref="y1", text=f"{mo:g} cm di sormonto<br>per lato, sopra la costola", showarrow=True,
                       arrowhead=2, arrowwidth=1, arrowcolor=green, xanchor="left", font=dict(size=11, color=green),
                       bgcolor="rgba(255,255,255,0.85)")
    fig.update_xaxes(visible=False, row=1, col=1, range=[-1.9 * wr - 0.2 * L, 1.6 * wr + 0.6 * L])
    fig.update_yaxes(visible=False, row=1, col=1, scaleanchor="x", scaleratio=1, range=[-0.18 * L, 1.22 * L])

    # ② the roll lying horizontally: x = along the roll, y = across. First strips only.
    ns = min(cp["strips"], 3)
    Ls = ns * sl / 10
    Wc = W / 10
    fig.add_trace(go.Scatter(x=[0, Ls, Ls, 0, 0], y=[0, 0, Wc, Wc, 0], mode="lines", fill="toself",
                             fillcolor="rgba(149,165,166,0.15)", line=dict(color=grey, width=1.5),
                             name="rotolo (il grigio è lo scarto)", hoverinfo="skip"), row=1, col=2)
    s0 = [o for o in cp["outlines"] if o["strip"] == 0]
    lo = min(min(p[0] for p in o["pts"]) for o in s0)
    hi = max(max(p[0] for p in o["pts"]) for o in s0)
    sh = max(0.0, (W - (hi - lo)) / 2 - lo)      # centre the gores across the roll
    for k, o in enumerate(cp["outlines"]):
        if o["strip"] >= ns:
            break
        px = [p[1] / 10 for p in o["pts"]] + [o["pts"][0][1] / 10]
        py = [(p[0] + sh) / 10 for p in o["pts"]] + [(o["pts"][0][0] + sh) / 10]
        fig.add_trace(go.Scatter(x=px, y=py, mode="lines", fill="toself", fillcolor="rgba(39,174,96,0.22)",
                                 line=dict(color=green, width=1.5), showlegend=False, hoverinfo="skip"), row=1, col=2)
        P = np.array(o["pts"]); Q = np.roll(P, -1, axis=0)          # label at the centroid of the piece
        cr = P[:, 0] * Q[:, 1] - Q[:, 0] * P[:, 1]
        A6 = 3 * cr.sum() or 1e-9
        cx, cy = ((P[:, 0] + Q[:, 0]) * cr).sum() / A6, ((P[:, 1] + Q[:, 1]) * cr).sum() / A6
        fig.add_annotation(x=cy / 10, y=(cx + sh) / 10, xref="x2", yref="y2", text=f"<b>{k + 1}</b>",
                           showarrow=False, font=dict(size=14))
    for i in range(1, ns + 1):
        xc = i * sl / 10
        fig.add_trace(go.Scatter(x=[xc, xc], y=[-0.08 * Wc, 1.08 * Wc], mode="lines",
                                 line=dict(color=red, width=2, dash="dash"), name="taglio della striscia ✂",
                                 showlegend=i == 1, hoverinfo="skip"), row=1, col=2)
        fig.add_annotation(x=xc, y=1.08 * Wc, xref="x2", yref="y2", text=f"✂ {i}", showarrow=False, yshift=10,
                           font=dict(color=red, size=12))
    dim(0, -0.22 * Wc, sl / 10, -0.22 * Wc, f"striscia {sl / 10:.1f}", 2, yshift=-10)
    dim(-0.04 * Ls, 0, -0.04 * Ls, Wc, f"{Wc:g}", 2, xshift=-20)
    more = cp["strips"] - ns
    if more > 0:
        fig.add_annotation(x=Ls, y=0.5 * Wc, xref="x2", yref="y2", xanchor="left", xshift=12, showarrow=False,
                           text=f"… altre {more} strisce uguali<br>rotolo in tutto {cp['roll_len'] / 1000:.1f} m",
                           font=dict(size=12))
    fig.update_xaxes(visible=False, row=1, col=2, range=[-0.1 * Ls, Ls * (1.38 if more > 0 else 1.05)])
    fig.update_yaxes(visible=False, row=1, col=2, scaleanchor="x2", scaleratio=1, range=[-0.45 * Wc, 1.3 * Wc])
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white",
                      legend=dict(orientation="h", y=-0.02, x=0.5, xanchor="center"))
    return fig


def bill_of_materials(d: RibDish) -> list[tuple[str, str, str]]:
    """(part, quantity, size) — lengths with 5 % allowance on the ribs, rings and struts."""
    L = rib_lengths(d)
    rings = ring_table(d)
    struts = strut_table(d)
    legs = feed_legs(d)
    A = mesh_area(d)
    rib = (section_name(d) if d.rib_kind == "tube"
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
    cp = cutting_plan(d)
    out.append(("Rete", f"{d.n_ribs} spicchi", f"{A / 1e6:.2f} m² di superficie (+ sormonti ~{_overlap_pct(d):.0f} %); "
                                               f"rotolo da {d.roll_w_mm / 10:g} cm: {cp['roll_len'] / 1000:.2f} m"))
    out.append(("Fissaggio della rete", "", fix_note(d) + " (le fascette col sole si rompono)"))
    for i, t in enumerate(press_table(d), 1):
        out.append((f"Anello pressore {i}", "1", f"Ø {t['D'] / 10:.1f} cm davanti alla rete, a {t['s'] / 10:.1f} cm "
                                                  f"lungo la costola; tondo Ø {t['rod']:g} mm da tagliare a "
                                                  f"{t['cut'] / 10:.1f} cm; fissaggi: {t['ribs']}"))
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
        h = np.full_like(r, section_props(d.sec_kind, d.sec_b_mm, d.sec_h_mm, d.sec_t_mm)["h"])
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

    def designer(self, p, h):
        """«Progettato da: Mario Rossi IZ0ABC» (feedlab_core.author), nothing when not set."""
        from feedlab_core import author

        from . import i18n
        by = author.dxf_line(i18n.get_lang())
        if by:
            self.text(p, by, h=h)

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
    x.designer((0, -4.6 * h), h=h)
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
    x.designer((-g["w_rim"] / 2, -72), h=20)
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
    x.designer((-d.hub_mm / 2, -d.hub_mm / 2 - 50), h=12)
    return x.out()


def profile_csv(d: RibDish, step_mm: float = 10.0) -> str:
    """Like the spreadsheet: X and Y in cm every cm, plus the length along the rib and the depth below the rim."""
    lines = ["r_cm;z_cm;below_rim_cm;s_from_hub_cm;slope_deg"]
    for row in profile_table(d, step_mm):
        s = "" if row["s"] is None else f"{row['s'] / 10:.2f}"
        lines.append(f"{row['r'] / 10:.1f};{row['z'] / 10:.3f};{row['below_rim'] / 10:.3f};{s};{row['slope']:.2f}")
    return "\n".join(lines) + "\n"


# -------------------------------------------------------------------- figures (plotly)
def fig_3d(d: RibDish, height: int = 680):
    import plotly.graph_objects as go
    fig = go.Figure()
    r = np.linspace(d.r_in, d.R, 60)
    z = d.z(r)

    def add(xs, ys, zs, color, w, name, show):
        fig.add_trace(go.Scatter3d(x=xs, y=ys, z=zs, mode="lines", line=dict(color=color, width=w), name=name,
                                   showlegend=show, legendgroup=name, hoverinfo="skip"))

    for i in range(d.n_ribs):
        a = 2 * math.pi * i / d.n_ribs
        add(r * math.cos(a), r * math.sin(a), z, "#c0392b", 7, "costole", i == 0)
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
    for k, t in enumerate(press_table(d)):
        aa = np.linspace(0, 2 * math.pi, 241)
        add(t["r"] * np.cos(aa), t["r"] * np.sin(aa), np.full(241, t["z"] + 6.0), "#2980b9", 6, "anelli pressori",
            k == 0)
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
                                 zaxis=dict(visible=False), camera=dict(eye=dict(x=1.25, y=-1.35, z=0.35))))
    return fig


def fig_2d(d: RibDish, height: int = 560):
    """Dimensioned 2D sketch of the whole dish: front view (ribs like sun rays, half ribs, rings, hub, feed legs) and
    side section (profile, rim plane, depth, focus, feed legs, back struts to the node on the axis, mast)."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots
    fig = make_subplots(rows=1, cols=2, column_widths=[0.42, 0.58], horizontal_spacing=0.04,
                        subplot_titles=(f"Vista frontale: {d.n_ribs} costole ogni {360 / d.n_ribs:.2f}°"
                                        + (" + mezze costole" if d.half_ribs else ""),
                                        "Sezione laterale (misure in cm)"))
    cm = lambda v: v / 10.0

    def ln(xs, ys, color, w=2, dash=None, col=1, name=None):
        fig.add_trace(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=color, width=w, dash=dash),
                                 hoverinfo="skip", showlegend=False, name=name), row=1, col=col)

    # front view
    for i in range(d.n_ribs):
        a = 2 * math.pi * i / d.n_ribs
        ln([cm(d.r_in * math.cos(a)), cm(d.R * math.cos(a))], [cm(d.r_in * math.sin(a)), cm(d.R * math.sin(a))], "#c0392b", 2)
        if d.half_ribs:
            b = a + math.pi / d.n_ribs
            ln([cm(d.r_half * math.cos(b)), cm(d.R * math.cos(b))], [cm(d.r_half * math.sin(b)), cm(d.R * math.sin(b))],
               "#e67e22", 1.5)
    t = np.linspace(0, 2 * math.pi, 241)
    for g in ring_table(d):
        ln(cm(g["r"] * np.cos(t)), cm(g["r"] * np.sin(t)), "#2c3e50", 1.5)
        fig.add_annotation(x=cm(g["r"] * 0.707), y=cm(g["r"] * 0.707), text=f"Ø {cm(2 * g['r']):.1f}", showarrow=False,
                           font=dict(size=11, color="#2c3e50"), xshift=22, row=1, col=1)
    for k, p_ in enumerate(press_table(d)):
        ln(cm(p_["r"] * np.cos(t)), cm(p_["r"] * np.sin(t)), "#2980b9", 2.5, "dash")
        fig.add_annotation(x=-cm(p_["r"] * 0.866), y=-cm(p_["r"] * 0.5), text=f"pressore Ø {cm(p_['D']):.1f}",
                           showarrow=False, font=dict(size=11, color="#2980b9"), bgcolor="rgba(255,255,255,0.85)",
                           row=1, col=1)
    ln(cm(d.hub_mm / 2 * np.cos(t)), cm(d.hub_mm / 2 * np.sin(t)), "#7f8c8d", 3)
    lg = feed_legs(d)
    for i in range(lg["n"]):
        a = 2 * math.pi * i / lg["n"] + math.pi / 2
        ln([cm(d.R * math.cos(a)), 0], [cm(d.R * math.sin(a)), 0], "#16a085", 1.5, "dash")
    for st_ in strut_table(d):
        fig.add_trace(go.Scatter(x=[cm(st_["r"] * math.cos(2 * math.pi * i / d.n_ribs)) for i in range(d.n_ribs)],
                                 y=[cm(st_["r"] * math.sin(2 * math.pi * i / d.n_ribs)) for i in range(d.n_ribs)],
                                 mode="markers", marker=dict(size=5, color="#7f8c8d"), hoverinfo="skip",
                                 showlegend=False), row=1, col=1)
    fig.add_annotation(x=0, y=-cm(d.R) * 1.08, text=f"D = {cm(d.D_mm):.1f} cm, mozzo Ø {cm(d.hub_mm):.1f} cm",
                       showarrow=False, font=dict(size=12), row=1, col=1)
    # side section
    rr = np.linspace(-d.R, d.R, 301)
    ln(cm(rr), cm(rr ** 2 / (4 * d.F_rib)), "#c0392b", 3, col=2)
    ln([-cm(d.R), cm(d.R)], [cm(d.depth)] * 2, "#95a5a6", 1, "dot", col=2)
    ln([0, 0], [-cm(d.strut_back_mm), cm(d.F_mm)], "#34495e", 2, col=2)
    for sgn in (-1, 1):
        ln([sgn * cm(d.R), 0], [cm(d.depth), cm(d.F_mm)], "#16a085", 1.5, "dash", col=2)
        for st_ in strut_table(d):
            ln([0, sgn * cm(st_["r"])], [-cm(d.strut_back_mm), cm(st_["z"])], "#7f8c8d", 2, col=2)
    pt = press_table(d)
    if pt:
        fig.add_trace(go.Scatter(x=[sg * cm(p_["r"]) for p_ in pt for sg in (-1, 1)],
                                 y=[cm(p_["z"]) for p_ in pt for _ in (0, 1)], mode="markers",
                                 marker=dict(size=9, color="#2980b9", line=dict(color="white", width=1)),
                                 hoverinfo="skip", showlegend=False), row=1, col=2)
    ln([0], [cm(d.F_mm)], "#16a085", col=2)
    fig.add_trace(go.Scatter(x=[0], y=[cm(d.F_mm)], mode="markers", marker=dict(size=10, color="#16a085"),
                             hoverinfo="skip", showlegend=False), row=1, col=2)

    def dim(x0, y0, x1, y1, text, ax=0, ay=0):
        fig.add_annotation(x=x1, y=y1, ax=x0, ay=y0, xref="x2", yref="y2", axref="x2", ayref="y2", showarrow=True,
                           arrowhead=2, arrowside="end+start", arrowwidth=1.2, text="", row=1, col=2)
        fig.add_annotation(x=0.5 * (x0 + x1) + ax, y=0.5 * (y0 + y1) + ay, text=text, showarrow=False,
                           font=dict(size=12), bgcolor="rgba(255,255,255,0.75)", row=1, col=2)

    yb = -cm(d.strut_back_mm) - 0.22 * cm(d.R)
    dim(-cm(d.R), yb, cm(d.R), yb, f"D = {cm(d.D_mm):.1f}")
    xr = cm(d.R) * 1.1
    dim(xr, 0, xr, cm(d.depth), f"profondità {cm(d.depth):.2f}", ax=0.14 * cm(d.R))
    xf = -cm(d.R) * 1.1
    dim(xf, 0, xf, cm(d.F_mm), f"F = {cm(d.F_mm):.1f}", ax=-0.12 * cm(d.R))
    fig.add_annotation(x=0, y=cm(d.F_mm), text=f"fuoco, f/D {d.fD:.3f}, ±{d.rim_angle_deg:.1f}°", showarrow=False,
                       yshift=16, font=dict(size=12), row=1, col=2)
    fig.add_annotation(x=-cm(d.R) * 0.5, y=0.5 * cm(d.depth + d.F_mm), text=f"gamba {cm(lg['L']):.1f}",
                       showarrow=False, xshift=-30, font=dict(size=11, color="#16a085"), row=1, col=2)
    for st_ in strut_table(d):
        fig.add_annotation(x=cm(st_["r"]) * 0.55, y=0.55 * cm(st_["z"]) - 0.45 * cm(d.strut_back_mm),
                           text=f"puntone {cm(st_['L']):.1f}", showarrow=False, xshift=40,
                           font=dict(size=11, color="#7f8c8d"), row=1, col=2)
    if d.strut_fracs:
        fig.add_annotation(x=0, y=-cm(d.strut_back_mm), text=f"nodo {cm(d.strut_back_mm):.1f} dietro il vertice",
                           showarrow=False, yshift=-14, font=dict(size=11), row=1, col=2)
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_yaxes(scaleanchor="x", scaleratio=1, row=1, col=1)
    fig.update_yaxes(scaleanchor="x2", scaleratio=1, row=1, col=2)
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=40, b=10), plot_bgcolor="white")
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
    from feedlab_core import author
    author.stamp(fig, i18n.get_lang())             # «Progettato da», after the translation (a name is never translated)
    pdf.savefig(fig)
    fig.clf()


def _plt():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    return plt


def details_figure(d: RibDish, title: str = ""):
    """A3 page of construction details, dimensioned (mm): A) radial hub («raggiera»): the ribs clamped between two
    plates, two bolts each (K2RIW, IK3GHY); B) ring under the ribs with an angle bracket; C) mesh on the rib: overlap
    and ties, or a pressing strip screwed to the rib; D) strut ends flattened and bolted."""
    plt = _plt()
    from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

    sp = section_props(d.sec_kind, d.sec_b_mm, d.sec_h_mm, d.sec_t_mm)
    h, b = sp["h"], d.sec_b_mm
    tp = d.hub_t_mm
    fig = plt.figure(figsize=(16.54, 11.69))
    fig.text(0.04, 0.95, (title + " — " if title else "") + "DETTAGLI COSTRUTTIVI (misure in mm)", fontsize=15,
             weight="bold")

    def dimh(ax, x0, x1, y, text, fs=8):
        ax.annotate("", (x0, y), (x1, y), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(0.5 * (x0 + x1), y, text, ha="center", va="bottom", fontsize=fs)

    def dimv(ax, x, y0, y1, text, fs=8):
        ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(x, 0.5 * (y0 + y1), " " + text, ha="left", va="center", fontsize=fs)

    # A) hub, top view of the whole raggiera
    ax = fig.add_axes([0.03, 0.47, 0.3, 0.44])
    Rh = d.hub_mm / 2
    ax.add_patch(Circle((0, 0), Rh, fc="#d5d8dc", ec="k", lw=0.8))
    ax.add_patch(Circle((0, 0), d.mast_mm / 2, fc="w", ec="k", lw=0.8))
    for i in range(d.n_ribs):
        a = 2 * math.pi * i / d.n_ribs
        ca, sa = math.cos(a), math.sin(a)
        x0, x1 = d.r_in, Rh * 1.35
        pts = [(x0 * ca - b / 2 * -sa, x0 * sa - b / 2 * ca), (x1 * ca - b / 2 * -sa, x1 * sa - b / 2 * ca),
               (x1 * ca + b / 2 * -sa, x1 * sa + b / 2 * ca), (x0 * ca + b / 2 * -sa, x0 * sa + b / 2 * ca)]
        ax.add_patch(Polygon(pts, closed=True, fc="#e6b0aa", ec="#922b21", lw=0.4))
        for pp in (d.r_in + 0.25 * d.clamp_mm, d.r_in + 0.75 * d.clamp_mm):
            ax.add_patch(Circle((pp * ca, pp * sa), max(d.bolt_mm / 2, 2.5), fc="w", ec="k", lw=0.4))
    dimh(ax, -Rh, Rh, -Rh * 1.25, f"piastre Ø {d.hub_mm:g}")
    ax.text(0, -Rh * 1.45, f"foro palo Ø {d.mast_mm:g} — {d.n_ribs} costole ogni {360 / d.n_ribs:.2f}°", ha="center",
            fontsize=8)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-1.5 * Rh, 1.5 * Rh); ax.set_ylim(-1.6 * Rh, 1.45 * Rh)
    ax.set_title("A) Mozzo a raggiera: vista dall'alto", fontsize=10)

    # A') hub section along one rib (exploded)
    ax = fig.add_axes([0.36, 0.5, 0.6, 0.4])
    L0, L1 = d.r_in, Rh + 0.6 * d.clamp_mm
    gap = 0.9 * h                                       # exploded distance
    # upper plate, rib, lower plate
    ax.add_patch(Rectangle((-Rh, h + gap), 2 * Rh, tp, fc="#d5d8dc", ec="k", lw=0.7))
    ax.add_patch(Rectangle((-Rh, -tp - gap), 2 * Rh, tp, fc="#d5d8dc", ec="k", lw=0.7))
    ax.add_patch(Rectangle((L0, 0), L1 - L0, h, fc="#e6b0aa", ec="#922b21", lw=0.7))
    ax.add_patch(Rectangle((-L1, 0), L1 - L0, h, fc="#e6b0aa", ec="#922b21", lw=0.7))
    ax.add_patch(Rectangle((-d.mast_mm / 2, -tp - gap - 0.8 * Rh), d.mast_mm, 0.8 * Rh + 2 * tp + 2 * gap + h + 0.4 * Rh,
                           fc="none", ec="#34495e", lw=0.6, ls="--"))
    for x in (d.r_in + 0.25 * d.clamp_mm, d.r_in + 0.75 * d.clamp_mm):
        for sg in (1, -1):
            xx = sg * x
            ax.plot([xx, xx], [-tp - gap - 0.35 * h, h + gap + tp + 0.35 * h], color="k", lw=0.6, ls="-.")
            ax.add_patch(Rectangle((xx - 0.9 * d.bolt_mm, h + gap + tp), 1.8 * d.bolt_mm, 0.25 * h, fc="#7f8c8d", ec="k", lw=0.4))
            ax.add_patch(Rectangle((xx - 0.9 * d.bolt_mm, -tp - gap - 0.25 * h), 1.8 * d.bolt_mm, 0.25 * h, fc="#7f8c8d",
                                   ec="k", lw=0.4))
    dimh(ax, L0, L0 + d.clamp_mm, h + gap + tp + 0.55 * h, f"{d.clamp_mm:g} dentro il mozzo")
    dimh(ax, L0 + 0.25 * d.clamp_mm, L0 + 0.75 * d.clamp_mm, -tp - gap - 0.6 * h,
         f"M{d.bolt_mm - 0.5:g}, interasse {0.5 * d.clamp_mm:g}")
    dimv(ax, L1 + 0.02 * Rh, 0, h, f"h {h:g}")
    dimv(ax, Rh + 0.02 * Rh, h + gap, h + gap + tp, f"piastra {tp:g}")
    dimh(ax, -Rh, Rh, -tp - gap - 1.1 * h, f"Ø {d.hub_mm:g}")
    ax.text(0, h + gap + tp + 1.1 * h, "palo Ø %g" % d.mast_mm, ha="center", fontsize=8, color="#34495e")
    ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-L1 * 1.05, L1 * 1.25); ax.set_ylim(-tp - gap - 1.4 * h, h + gap + tp + 1.4 * h)
    ax.set_title(f"A') Sezione lungo due costole opposte, esploso: piastra, costola ({section_name(d)}), piastra. "
                 f"Forare le due piastre insieme.", fontsize=10)

    # B) ring under the rib
    pos = ([0.02, 0.06, 0.22, 0.36], [0.26, 0.06, 0.24, 0.36], [0.52, 0.06, 0.2, 0.36]) if d.press_r else \
        ([0.03, 0.06, 0.3, 0.36], [0.36, 0.06, 0.3, 0.36], [0.69, 0.06, 0.28, 0.36])
    ax = fig.add_axes(pos[0])
    ax.add_patch(Rectangle((-b / 2, 0), b, h, fc="#e6b0aa", ec="#922b21", lw=0.8))
    rd = max(h, 10.0)
    ax.add_patch(Rectangle((-2.5 * b, -rd - 4), 5 * b, rd, fc="#d6eaf8", ec="#1f618d", lw=0.8))
    ax.add_patch(Polygon([(b / 2, h * 0.9), (b / 2 + 3, h * 0.9), (b / 2 + 3, -rd - 4), (b / 2, -rd - 4)], closed=True,
                         fc="#aab7b8", ec="k", lw=0.5))
    ax.plot([b / 2 - 1, b / 2 + 8], [h * 0.5] * 2, color="k", lw=1.2)
    ax.plot([b / 2 - 1, b / 2 + 8], [-rd / 2 - 4] * 2, color="k", lw=1.2)
    ax.plot([-2.5 * b, 2.5 * b], [h + 1.5] * 2, color="#27ae60", lw=2)
    ax.text(0, h + 4, "rete", ha="center", fontsize=8, color="#1e8449")
    dimv(ax, -2.9 * b, -rd - 4, -4, f"anello {rd:g}")
    ax.text(b / 2 + 10, h * 0.5, "M6", fontsize=7, va="center")
    ax.text(b / 2 + 10, -rd / 2 - 4, "M6", fontsize=7, va="center")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-3.6 * b, 3.6 * b); ax.set_ylim(-rd - 12, h + 12)
    ax.set_title("B) Anello sotto le costole: squadretta 20×20×3 e due M6", fontsize=10)

    # C) mesh on the rib
    ax = fig.add_axes(pos[1])
    m = d.gore_overlap_mm
    ax.add_patch(Rectangle((-b / 2, 0), b, h, fc="#e6b0aa", ec="#922b21", lw=0.8))
    ax.plot([-m - b / 2 - 40, b / 2 + m * 0.2], [h + 0.8] * 2, color="#27ae60", lw=1.6)
    ax.plot([-b / 2 - m * 0.2, b / 2 + m + 40], [h + 2.0] * 2, color="#1e8449", lw=1.6)
    if d.mesh_fix == "piattina":
        ax.add_patch(Rectangle((-strip_w_mm(d) / 2, h + 2.8), strip_w_mm(d), strip_dims(d)[1], fc="#aab7b8", ec="k",
                               lw=0.5))
        ax.plot([0, 0], [h + 4.8, h * 0.4], color="k", lw=0.9)
    elif d.mesh_fix in ("viti con rondella", "autoforanti"):
        ax.add_patch(Rectangle((-10, h + 2.8), 20, 1.5, fc="#aab7b8", ec="k", lw=0.5))
        ax.add_patch(Rectangle((-3.5, h + 4.3), 7, 2.5, fc="#7f8c8d", ec="k", lw=0.5))
        ax.plot([0, 0], [h + 2.8, h * 0.35], color="k", lw=1.6)
    else:
        th = np.linspace(0, 2 * np.pi, 60)
        ax.plot(0.5 * b * 1.15 * np.cos(th), h / 2 + (h / 2 + 3) * np.sin(th), color="#7f8c8d", lw=1)
    dimh(ax, -b / 2 - m * 0.2, b / 2 + m * 0.2, h + 9, "sormonto sulla costola")
    ax.text(0, -6, fix_note(d) + "\n(niente fascette: col sole si rompono)", ha="center", va="top", fontsize=8)
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-b / 2 - 45, b / 2 + 45); ax.set_ylim(-20, h + 16)
    ax.set_title("C) Rete sulla costola: i due spicchi si sovrappongono sopra la costola", fontsize=10)

    # D) strut ends
    ax = fig.add_axes(pos[2])
    ax.add_patch(Rectangle((0, 0), 120, h, fc="#e6b0aa", ec="#922b21", lw=0.8))
    ang = math.radians(35)
    x0, y0 = 60, 0
    ax.add_patch(Polygon([(x0 - 6, y0), (x0 + 6, y0), (x0 + 6 - 70 * math.sin(ang), y0 - 70 * math.cos(ang)),
                          (x0 - 6 - 70 * math.sin(ang), y0 - 70 * math.cos(ang))], closed=True, fc="#d5d8dc", ec="k",
                         lw=0.6))
    ax.add_patch(Circle((x0, y0 - 6), 3.2, fc="w", ec="k", lw=0.5))
    ax.text(x0 + 10, -8, "capo del puntone schiacciato,\nun M6 sotto la costola", fontsize=7.5, va="top")
    ax.set_aspect("equal"); ax.axis("off"); ax.set_xlim(-10, 150); ax.set_ylim(-75, h + 15)
    ax.set_title("D) Puntone sulla costola (e sul nodo dietro il mozzo)", fontsize=10)

    # E) pressing ring between two ribs (Ivan 7/12/2026: «anelli pressori»)
    pt = press_table(d)
    if pt:
        t = pt[-1]
        ax = fig.add_axes([0.74, 0.06, 0.24, 0.36])
        al = math.pi / t["ribs"]
        a = t["r"] * math.sin(al)
        sag = a * a / (4 * d.F_rib)                          # mesh in front of the paraboloid in the middle of the gap
        # schematic, not to scale: the gap from −1 to 1, the sag 0.22
        xx = np.linspace(-1, 1, 81)
        yy = -0.22 * (1 - xx * xx)
        for sg in (-1, 1):
            ax.add_patch(Rectangle((sg * 1.0 - 0.05, -0.2), 0.1, 0.2, fc="#e6b0aa", ec="#922b21", lw=0.8))
            ax.plot([sg - 0.08, sg - 0.08, sg + 0.08, sg + 0.08], [-0.16, 0.05, 0.05, -0.16], color="k", lw=1.0)
        ax.plot([-1, 1], [0, 0], color="0.55", lw=1.2, ls="--")
        ax.text(0, 0.03, "rete senza anello: dritta, davanti alla parabola", ha="center", va="bottom", fontsize=7.5,
                color="0.4")
        ax.plot(xx, yy, color="#27ae60", lw=1.8)
        ax.plot(xx, yy + 0.03, color="#2980b9", lw=4, solid_capstyle="round")
        ax.text(-0.3, -0.27, "anello pressore (davanti)", color="#2980b9", fontsize=8, ha="right")
        ax.text(0.3, -0.27, "rete sul cerchio", color="#1e8449", fontsize=8, ha="left")
        ax.annotate("", (0, 0), (0, -0.22), arrowprops=dict(arrowstyle="<->", lw=0.6))
        ax.text(0.03, -0.09, f"{sag:.1f} mm", fontsize=8, va="center")
        ax.text(1.12, 0.08, "cavallotto a U", fontsize=7, ha="right")
        dimh(ax, -1, 1, -0.38, f"varco {2 * a:.0f} mm (corda tra le costole)")
        ax.text(0, -0.45, f"anello Ø {t['D'] / 10:.1f} cm, tondo Ø {t['rod']:g} mm, davanti alla rete,\n"
                          f"fissato a ogni costola: spinge la rete sul cerchio della parabola.\nSchema, non in scala.",
                ha="center", va="top", fontsize=7.5)
        ax.axis("off"); ax.set_xlim(-1.2, 1.2); ax.set_ylim(-0.7, 0.15)
        ax.set_title("E) Anello pressore tra due costole (sezione)", fontsize=10)
    return fig


def drawing_pdf(d: RibDish, title: str | None = None) -> bytes:
    """A3 landscape: 1) data and profile table; 2) template to draw full size; 3) front and side view (rings, struts,
    feed legs, dimensions); 4) mesh gore and hub plate; 5) cutting plan of the mesh; 6) bill of materials."""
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
        for p_ in press_table(d):
            ax.add_patch(Circle((0, 0), p_["r"], fill=False, ec="#2980b9", lw=1.4, ls="--"))
            ax.text(-p_["r"] * 0.71, p_["r"] * 0.71, f"pressore Ø {p_['D'] / 10:.1f}  ", fontsize=7, color="#2980b9",
                    ha="right")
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
        for p_ in press_table(d):
            ax.plot([-p_["r"], p_["r"]], [p_["z"]] * 2, "o", ms=5, color="#2980b9")
        ax.text(-d.R / 2, (d.depth + d.F_mm) / 2, f"gamba {lg['L'] / 10:.1f} cm  ", fontsize=8, ha="right")
        ax.text(0, -d.strut_back_mm, f"  nodo {d.strut_back_mm / 10:.1f} cm dietro il vertice", fontsize=8, va="top")
        yb = -d.strut_back_mm - 0.1 * d.R
        ax.annotate("", (-d.R, yb), (d.R, yb), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(0, yb - 0.04 * d.R, f"D = {d.D_mm / 10:.1f} cm", ha="center", va="top", fontsize=9)
        ax.annotate("", (1.06 * d.R, 0), (1.06 * d.R, d.depth), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(1.08 * d.R, d.depth / 2, f"profondità {d.depth / 10:.2f} cm", fontsize=9, va="center")
        ax.annotate("", (-1.06 * d.R, 0), (-1.06 * d.R, d.F_mm), arrowprops=dict(arrowstyle="<->", lw=0.7))
        ax.text(-1.08 * d.R, d.F_mm / 2, f"F = {d.F_mm / 10:.1f} cm", fontsize=9, va="center", ha="right")
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_title("Vista laterale: puntoni dal nodo sull'asse a ogni costola intera, gambe del feed", fontsize=10)
        ax = fig.add_axes([0.5, 0.06, 0.47, 0.2]); ax.axis("off")
        rows = [[f"{g['r'] / 10:.1f}", f"{g['z'] / 10:.2f}", f"{g['s'] / 10:.1f}", f"{g['circ'] / 10:.1f}",
                 f"{g['ribs']} × {g['chord'] / 10:.1f}"] for g in ring_table(d)]
        rows += [[f"{t['r'] / 10:.1f}", f"{t['z'] / 10:.2f}", f"{t['s'] / 10:.1f}", f"puntone {t['L'] / 10:.1f}",
                  f"{t['ang_axis']:.1f}° dall'asse"] for t in strut_table(d)]
        rows += [[f"{t['r'] / 10:.1f}", f"{t['z'] / 10:.2f}", f"{t['s'] / 10:.1f}",
                  f"pressore Ø {t['D'] / 10:.1f}: {t['circ'] / 10:.1f}", f"tondo Ø {t['rod']:g}, {t['cut'] / 10:.1f}"]
                 for t in press_table(d)]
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
                            "dall'anello: fissarle all'anello e al bordo.\nLa rete, ben tesa, si blocca sulle costole:\n"
                            + fix_note(d) + ".\nIl calcolo dell'errore la considera dritta da costola a costola"
                            + (f".\nVicino agli anelli pressori (tondo Ø {press_rod(d):g} mm, fissato a ogni costola)\n"
                               f"la rete è spinta sul cerchio della parabola." if d.press_r else "."),
                 fontsize=9, va="top")
        _save(pdf, fig); plt.close(fig)

        # ---- details
        fig = details_figure(d, title)
        _save(pdf, fig); plt.close(fig)

        # ---- 5: cutting plan of the mesh
        cp = cutting_plan(d)
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — PIANO DI TAGLIO DELLA RETE", fontsize=15, weight="bold")
        fig.text(0.04, 0.92, f"Rotolo da {cp['roll_w'] / 10:g} cm: {cp['strips']} strisce da {cp['strip_len'] / 10:.1f} cm, "
                              f"{cp['per_strip']} spicchi per striscia, {cp['roll_len'] / 1000:.2f} m di rete, scarto "
                              f"{100 * cp['waste']:.0f} %."
                 + (" Spicchi in due metà lungo la mezzeria (più larghi del rotolo), da cucire con un sormonto."
                    if cp["halves"] else "") + " Il DXF 1:1 è nel pacchetto.", fontsize=9.5)
        fig.text(0.04, 0.895, "\n".join(f"{i}. {t}" for i, t in enumerate(cutting_steps(d), 1)), fontsize=9, va="top")
        ax = fig.add_axes([0.04, 0.06, 0.92, 0.7])
        W, sl = cp["roll_w"], cp["strip_len"]
        for sidx in range(cp["strips"]):
            ox = sidx * 1.08 * W
            ax.add_patch(Polygon([(ox, 0), (ox + W, 0), (ox + W, sl), (ox, sl)], closed=True, fill=False, ec="0.6", lw=0.6))
            ax.text(ox + W / 2, sl * 1.01, f"{sidx + 1}", ha="center", fontsize=8)
            for k, o in enumerate(cp["outlines"]):
                if o["strip"] == sidx:
                    ax.add_patch(Polygon([(px + ox, py - sidx * sl) for px, py in o["pts"]], closed=True,
                                         fc="#d5f5e3", ec="#1e8449", lw=0.6))
        ax.set_aspect("equal"); ax.axis("off")
        ax.set_xlim(-0.02 * W, cp["strips"] * 1.08 * W); ax.set_ylim(-0.03 * sl, 1.05 * sl)
        _save(pdf, fig); plt.close(fig)

        # ---- shopping list, weights, wind
        fig = plt.figure(figsize=A3)
        fig.text(0.04, 0.95, f"{title} — SPESA, PESI E VENTO", fontsize=15, weight="bold")
        sl = shopping_list(d)
        mech = rib_mechanics(d)
        fig.text(0.04, 0.915, f"Peso della parabola ≈ {sl['total_kg']:.1f} kg (rete {sl['mesh_kg']:.1f} kg), senza feed e "
                              f"palo. Costole {section_name(d)} in {d.material}: {mech['kg_m']:.3f} kg/m, freccia della "
                              f"punta {mech['tip_mm']:.1f} mm (ammessa {mech['tol_mm']:.1f} mm).", fontsize=9.5)
        ax = fig.add_axes([0.04, 0.47, 0.92, 0.42]); ax.axis("off")
        rows = [[a, b, c_, f"{k:.2f}"] for a, b, c_, k in sl["rows"]]
        tb = ax.table(cellText=rows, colLabels=["Voce", "Quantità", "Note", "kg"], loc="upper left",
                      colWidths=[0.2, 0.15, 0.57, 0.08], bbox=[0, 1 - 0.075 * (len(rows) + 1), 1, 0.075 * (len(rows) + 1)])
        tb.auto_set_font_size(False); tb.set_fontsize(8.5)
        for (_, col), cl in tb.get_celld().items():
            cl.set_text_props(ha="left")
        top = 0.47 + 0.42 * (1 - 0.075 * (len(rows) + 1)) - 0.04          # wind table right under the list
        ax = fig.add_axes([0.04, top - 0.22, 0.6, 0.22]); ax.axis("off")
        wl = wind_load(d)
        tb = ax.table(cellText=[[f"{w['v']}", f"{w['q']:.0f}", f"{w['F_mesh_N']:.0f}", f"{w['kgf']:.0f}",
                                 f"{w['F_solid_N']:.0f}"] for w in wl],
                      colLabels=["vento (km/h)", "pressione (Pa)", "forza sulla parabola a rete (N)", "kgf", "parabola piena (N)"],
                      loc="upper left", bbox=[0, 0, 1, 1])
        tb.auto_set_font_size(False); tb.set_fontsize(8.5)
        import textwrap
        fig.text(0.04, top - 0.26, "\n".join(textwrap.wrap(i18n.tr(DISCLAIMER.replace("⚠️ ", "ATTENZIONE: ")), 150)),
                 fontsize=10, va="top", color="#922b21", weight="bold")
        _save(pdf, fig); plt.close(fig)

        # ---- 6: BOM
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
        "mesh_cutting_plan.dxf   gores laid out on the mesh roll 1:1, mm",
        "profile.csv             profile every 1 cm, as the spreadsheet (cm)",
        "drawings.pdf            data, tables, template, views, gore, hub, cutting plan, bill of materials",
    ]) + "\n"


def bom_csv(d: RibDish) -> str:
    """Bill of materials: what to buy (with weights) and the pieces to cut, semicolon separated (Excel, LibreOffice)."""
    from . import i18n
    t = i18n.tr
    sl = shopping_list(d)
    q = lambda v: '"' + str(t(v) if isinstance(v, str) else v).replace('"', "'") + '"'
    out = [f"{q('Parabola a rete')};{q(f'D {d.D_mm / 10:.1f} cm, f/D {d.fD:.3f}, {d.n_ribs} costole')}", "",
           ";".join(q(x) for x in ("Voce", "Quantità", "Note", "kg"))]
    out += [";".join([q(a), q(b), q(c)]) + f";{k:.2f}" for a, b, c, k in sl["rows"]]
    out += [";".join([q("Peso della parabola"), "", "", f"{sl['total_kg']:.2f}"]), "",
            ";".join(q(x) for x in ("Pezzo", "Quantità", "Dimensioni"))]
    out += [";".join(q(x) for x in r) for r in bill_of_materials(d)]
    return "\n".join(out) + "\n"


def bom_pdf(d: RibDish, title: str | None = None) -> bytes:
    """The bill of materials alone, on A4 landscape: shopping list with weights, then the pieces to cut."""
    plt = _plt()
    from matplotlib.backends.backend_pdf import PdfPages
    import textwrap
    title = title or f"Parabola a rete Ø {d.D_mm / 10:.0f} cm, f/D {d.fD:.2f} — cm-FeedLab"
    A4 = (11.69, 8.27)
    buf = io.BytesIO()
    sl = shopping_list(d)
    with PdfPages(buf) as pdf:
        for kind in ("spesa", "pezzi"):
            fig = plt.figure(figsize=A4)
            if kind == "spesa":
                fig.text(0.04, 0.95, f"{title} — DISTINTA MATERIALI: SPESA", fontsize=13, weight="bold")
                fig.text(0.04, 0.915, f"Peso della parabola ≈ {sl['total_kg']:.1f} kg (rete {sl['mesh_kg']:.1f} kg), "
                                      f"senza feed e palo. Costole {section_name(d)} in {d.material}.", fontsize=9)
                rows = [[a, "\n".join(textwrap.wrap(b, 28)), "\n".join(textwrap.wrap(c, 70)), f"{k:.2f}"]
                        for a, b, c, k in sl["rows"]]
                cols, cw = ["Voce", "Quantità", "Note", "kg"], [0.2, 0.2, 0.52, 0.08]
            else:
                fig.text(0.04, 0.95, f"{title} — DISTINTA MATERIALI: PEZZI DA TAGLIARE", fontsize=13, weight="bold")
                rows = [[a, b, "\n".join(textwrap.wrap(c, 95))] for a, b, c in bill_of_materials(d)]
                cols, cw = ["Pezzo", "Quantità", "Dimensioni"], [0.2, 0.1, 0.7]
            ax = fig.add_axes([0.04, 0.05, 0.92, 0.84]); ax.axis("off")
            hgt = [1 + max(str(x).count("\n") for x in r) for r in rows]
            unit = min(0.075, 0.98 / (sum(hgt) + 1))
            tb = ax.table(cellText=rows, colLabels=cols, colWidths=cw, loc="upper left",
                          bbox=[0, 1 - unit * (sum(hgt) + 1), 1, unit * (sum(hgt) + 1)])
            tb.auto_set_font_size(False); tb.set_fontsize(8)
            for (r, c), cl in tb.get_celld().items():
                cl.set_text_props(ha="left", va="center")
                if r > 0:
                    cl.set_height(unit * hgt[r - 1])
                else:
                    cl.set_height(unit)
                    cl.set_text_props(weight="bold")
            _save(pdf, fig); plt.close(fig)
    return buf.getvalue()


def package_zip(d: RibDish) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("README.txt", readme_txt(d))
        z.writestr("rib_1to1.dxf", rib_dxf(d))
        z.writestr("gore_1to1.dxf", gore_dxf(d))
        z.writestr("hub_plate.dxf", hub_dxf(d))
        z.writestr("mesh_cutting_plan.dxf", cutting_dxf(d))
        z.writestr("profile.csv", profile_csv(d))
        z.writestr("bom.csv", bom_csv(d))
        z.writestr("bom.pdf", bom_pdf(d))
        z.writestr("drawings.pdf", drawing_pdf(d))
        if d.D_mm <= A4_MAX_D:
            z.writestr("rib_template_A4.pdf", template_pdf_a4(d))
    return buf.getvalue()
