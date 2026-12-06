"""openEMS (cm-FeedLab) vs CST (Bill KB2SA): KB2SA 1.9 m septum feed + dish."""
import sys, json, math, numpy as np
sys.path.insert(0, "/home/claude/feedlab-cm")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from feedlab import deep_analysis, dish_fullwave, noise

RES = sys.argv[1]            # results dir
TAG = sys.argv[2]            # e.g. step_kb2sa_1p9m_100cpl_a24_e40
OUT = sys.argv[3]
BILL = sys.argv[4] if len(sys.argv) > 4 else "bill_cst"
CST, OEM, GRID, INK, INK2 = "#f47230", "#257de0", "#e6e6e6", "#191919", "#666666"
plt.rcParams.update({"font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2})
TRX = 300.0 * (10 ** (0.25 / 10) - 1)       # Bill: NF 0.25 dB, Tref 300 K -> 17.78 K
summ = {}

def fig(title, xl, yl):
    f, ax = plt.subplots(figsize=(10, 5.2), dpi=150)
    ax.set_title(title, loc="left", fontsize=13, color=INK)
    ax.set_xlabel(xl); ax.set_ylabel(yl)
    return f, ax

def save(f, ax, name, note=None):
    ax.legend(frameon=False, loc="best")
    if note:
        f.text(0.01, 0.01, note, fontsize=8.5, color=INK2)
    f.tight_layout(rect=(0, 0.03 if note else 0, 1, 1))
    f.savefig(f"{OUT}/{name}", dpi=150); plt.close(f)

# ---------------- ours
R = {p: json.load(open(f"{RES}/{TAG}_p{p}_results.json")) for p in (1, 2)}
fq = np.array(R[1]["freq_ghz"])
db = lambda re, im: 20 * np.log10(np.abs(np.array(re) + 1j * np.array(im)))
s11, s21 = db(R[1]["s11_re"], R[1]["s11_im"]), db(R[1]["s21_re"], R[1]["s21_im"])
s22, s12 = db(R[2]["s11_re"], R[2]["s11_im"]), db(R[2]["s21_re"], R[2]["s21_im"])
B = np.load("bill_s.npz")
band = f"{fq.min():.3f}–{fq.max():.3f} GHz"

for name, ttl, rng, ours, bill in (
        ("compare_S11_S22.png", "Return loss |S11|, |S22|", (-35, 0), ((s11, "openEMS S11 (port 1)", "-"), (s22, "openEMS S22 (port 2)", "--")), ("S11", "CST S11 = S22")),
        ("compare_S12_S21.png", "Port isolation |S12|, |S21|", (-40, 0), ((s21, "openEMS S21", "-"), (s12, "openEMS S12", "--")), ("S12", "CST S12 = S21"))):
    f, ax = fig(ttl, "Frequency (GHz)", "dB")
    b = B[bill[0]]
    ax.plot(b[:, 0], b[:, 1], color=CST, label=bill[1] + " (read from Bill's plot)")
    for y, lab, ls in ours:
        ax.plot(fq, y, color=OEM, ls=ls, label=lab)
    ax.set_xlim(1.2, 1.4); ax.set_ylim(*rng)
    save(f, ax, name, f"openEMS band {band}." if fq.min() > 1.21 else None)
    i0 = int(np.argmin(abs(fq - 1.2961)))
    summ[name] = {"oem_1296": [float(o[0][i0]) for o in ours],
                  "cst_1296": float(np.interp(1.2961, b[:, 0], b[:, 1]))}

# ---------------- far fields at f0: ours in the dish frame, Bill's CST file
dfs = {}
for p in (1, 2):
    r = deep_analysis.load(f"{RES}/{TAG}_p{p}_results.json")
    dfs[p] = dish_fullwave.dish_frame(r.sphere, r.sphere.Pacc)
df = dfs[1]
D = df.directivity()
th, ph = df.theta, df.phi
# CST frame = dish frame turned 180° about z (STEP read rotated 180° about y, dish frame 180° about x)
j = int(np.argmin(abs(((ph - 180) + 180) % 360 - 180)))
Dcut = 10 * np.log10(D[:, j])
L = np.loadtxt(f"{BILL}/Farfield_Power.txt", skiprows=2)
bt, bp, bD, bAR = L[:, 0], L[:, 1], L[:, 2], L[:, 7]
m = bp == 0
f, ax = fig("Directivity, Phi = 0 cut, 1.2961 GHz", "Theta (deg)", "dBi")
ax.plot(bt[m], bD[m], color=CST, label=f"CST (max {bD.max():.2f} dBi)")
ax.plot(th, Dcut, color=OEM, label=f"openEMS (max {10*np.log10(D.max()):.2f} dBi)")
ax.set_xlim(0, 180); ax.set_ylim(-40, 30)
save(f, ax, "compare_farfield_phi0.png", "openEMS: 1.296 GHz, port 1 fed, total (abs) directivity, CST axes.")
f, ax = fig("Directivity, Phi = 0 cut, main beam", "Theta (deg)", "dBi")
ax.plot(bt[m], bD[m], color=CST, label="CST"); ax.plot(th, Dcut, color=OEM, label="openEMS")
ax.set_xlim(0, 30); ax.set_ylim(-10, 30)
save(f, ax, "compare_farfield_phi0_zoom.png")

def ar_db(Et, Ep):
    eR = (Et + 1j * Ep) / math.sqrt(2); eL = (Et - 1j * Ep) / math.sqrt(2)
    a, b = np.abs(eR), np.abs(eL)
    return 20 * np.log10((a + b) / np.maximum(abs(a - b), 1e-30))
AR = ar_db(df.Et[:, j], df.Ep[:, j])
f, ax = fig("Axial ratio, Phi = 0 cut, 1.2961 GHz", "Theta (deg)", "dB")
ax.plot(bt[m], bAR[m], color=CST, label=f"CST (on axis {bAR[m][0]:.2f} dB)")
ax.plot(th, np.minimum(AR, 40), color=OEM, label=f"openEMS port 1 (on axis {AR[0]:.2f} dB)")
ax.set_xlim(0, 180); ax.set_ylim(0, 40)
save(f, ax, "compare_axial_ratio_phi0.png")
f, ax = fig("Axial ratio, Phi = 0 cut, main beam", "Theta (deg)", "dB")
ax.plot(bt[m], bAR[m], color=CST, label="CST"); ax.plot(th, np.minimum(AR, 40), color=OEM, label="openEMS port 1")
ax.set_xlim(0, 30); ax.set_ylim(0, 25)
save(f, ax, "compare_axial_ratio_phi0_zoom.png")

# ---------------- antenna noise and G/T (ANTC sky/ground table, tilt in the phi = 90 plane, like ANTC)
prof = noise.brightness_profile("antc", 1.296)
el = np.arange(0, 91)
ta = {p: np.array([noise.antenna_temp_pattern(th, ph, dfs[p].power(), e, prof, 90.0) for e in el]) for p in (1, 2)}
# Bill's CST pattern through the same ANTC code (method check)
bth, bph = np.unique(bt), np.unique(bp)
P = np.zeros((len(bth), len(bph)))
P[np.searchsorted(bth, bt), np.searchsorted(bph, bp)] = 10 ** (bD / 10)
if bph[-1] == 360: P, bph = P[:, :-1], bph[:-1]
ta_b = np.array([noise.antenna_temp_pattern(bth, bph, P, e, prof, 90.0) for e in el])
an = np.loadtxt(f"{BILL}/ANTC_Noise.txt", skiprows=1)
f, ax = fig("Antenna noise temperature vs elevation (ANTC)", "Elevation (deg)", "K")
ax.plot(an[:, 0], an[:, 1], color=CST, label="CST + ANTC (Bill)")
ax.plot(el, ta_b, color=CST, ls=":", label="CST pattern, cm-FeedLab ANTC code")
ax.plot(el, ta[1], color=OEM, label="openEMS port 1")
ax.plot(el, ta[2], color=OEM, ls="--", label="openEMS port 2")
ax.set_yscale("log"); ax.set_xlim(0, 90)
save(f, ax, "compare_antenna_noise.png")
Gd = {p: 10 * np.log10(dfs[p].directivity().max()) for p in (1, 2)}
gt = {p: Gd[p] - 10 * np.log10(ta[p] + TRX) for p in (1, 2)}
import openpyxl
ws = openpyxl.load_workbook(f"{BILL}/GT_Graph.xlsx", data_only=True)["1M"]
bg = np.array([(r[0], r[2]) for r in ws.iter_rows(min_row=2, max_col=3, values_only=True) if r[0] is not None], float)
f, ax = fig("G/T vs elevation  (LNA NF 0.25 dB, Tref 300 K, no mesh loss)", "Elevation (deg)", "dB/K")
ax.plot(bg[:, 0], bg[:, 1], color=CST, label="CST + ANTC (Bill), G = 26.6 dBi")
ax.plot(el, gt[1], color=OEM, label=f"openEMS port 1, G = {Gd[1]:.2f} dBi")
ax.plot(el, gt[2], color=OEM, ls="--", label=f"openEMS port 2, G = {Gd[2]:.2f} dBi")
ax.set_xlim(0, 90)
save(f, ax, "compare_GT.png", "G/T = G − 10·log10(T_ant + T_LNA), T_LNA = 300·(10^0.025 − 1) = 17.8 K, as in Bill's sheet.")

rows = []
for e in (0, 5, 10, 15, 20, 30, 45, 60, 90):
    rows.append({"elev": e, "cst_tant": float(np.interp(e, an[:, 0], an[:, 1])), "cst_tant_ourcode": float(ta_b[e]),
                 "oem_tant_p1": float(ta[1][e]), "oem_tant_p2": float(ta[2][e]),
                 "cst_gt": float(np.interp(e, bg[:, 0], bg[:, 1])), "oem_gt_p1": float(gt[1][e]), "oem_gt_p2": float(gt[2][e])})
summ.update(gain_dir=Gd, cst_dmax=float(bD.max()), ar_axis=float(AR[0]), cst_ar_axis=float(bAR[m][0]), rows=rows)
# sidelobe on the cut
def first_sl(t, d):
    k = np.argmax(np.diff(np.sign(np.diff(d))) > 0) + 1   # first minimum
    return float(t[k + np.argmax(d[k:k + 200 if len(t) > 400 else k + 40])]), float(d[k:].max() if False else d[k + np.argmax(d[k:k + (200 if len(t) > 400 else 40)])])
summ["sl_oem"] = first_sl(th, Dcut); summ["sl_cst"] = first_sl(bt[m], bD[m])
json.dump(summ, open(f"{OUT}/summary.json", "w"), indent=1, default=float)
print(json.dumps(summ, indent=1, default=float))

# ---------------- openEMS data as CSV for Bill
import csv
with open(f"{OUT}/openEMS_S_parameters.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["f_GHz", "S11_dB", "S21_dB", "S22_dB", "S12_dB"])
    for i in range(len(fq)):
        w.writerow([f"{fq[i]:.5f}", f"{s11[i]:.3f}", f"{s21[i]:.3f}", f"{s22[i]:.3f}", f"{s12[i]:.3f}"])
with open(f"{OUT}/openEMS_phi0_directivity_AR_1296MHz.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["theta_deg", "abs_directivity_dBi", "axial_ratio_dB"])
    for i in range(len(th)):
        w.writerow([f"{th[i]:.2f}", f"{Dcut[i]:.3f}", f"{min(AR[i], 99):.3f}"])
with open(f"{OUT}/openEMS_Tant_GT_vs_elevation.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["elevation_deg", "Tant_port1_K", "Tant_port2_K", "GT_port1_dB_K", "GT_port2_dB_K"])
    for e in el:
        w.writerow([int(e), f"{ta[1][e]:.2f}", f"{ta[2][e]:.2f}", f"{gt[1][e]:.3f}", f"{gt[2][e]:.3f}"])
