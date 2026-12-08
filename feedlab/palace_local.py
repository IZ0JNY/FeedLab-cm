"""Palace (frequency-domain FEM) on this PC: guided installation and runs, for feedlab.palace_sim.

Palace exists for Linux only. cm-FeedLab installs a ready-made archive (built by .github/workflows/palace.yml, no
packages to install: MPICH, OpenBLAS, ... are inside):
  * Linux: unpacked in ~/.local/share/cm-FeedLab/palace, run natively;
  * Windows: run inside WSL2 (the Linux of Windows 10/11). The only manual step is enabling WSL2 once
    (`wsl --install`, administrator + restart): cm-FeedLab starts it for the user and checks the result.
    The archive is unpacked in the WSL home (~/.cm-feedlab/palace) and jobs read/write the Windows job folder
    through /mnt/c/...

Command line:
    python -m feedlab.palace_local status
    python -m feedlab.palace_local install [--tar FILE]
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

from . import openems_local as oel

IS_WIN = os.name == "nt"
NO_WINDOW = oel.NO_WINDOW
REPO_API = "https://api.github.com/repos/IZ0JNY/FeedLab-cm/releases"
ASSET_RE = re.compile(r"^palace-.*-linux-x86_64\.tar\.gz$")
WSL_DIR = ".cm-feedlab/palace"                   # inside the WSL home


def native_dir() -> Path:
    base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "cm-FeedLab" / "palace"


# ------------------------------------------------------------------ WSL (Windows)
def _wsl(args: list[str], timeout: float = 60, input_: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["wsl.exe", *args], capture_output=True, timeout=timeout, input=input_,
                          creationflags=NO_WINDOW)


def _dec(b: bytes) -> str:
    """wsl.exe writes UTF-16 for its own messages and UTF-8 for the commands it runs."""
    if b[:2] in (b"\xff\xfe", b"\xfe\xff") or (len(b) > 1 and b[1:2] == b"\x00"):
        return b.decode("utf-16-le", "ignore").replace("\x00", "")
    return b.decode("utf-8", "ignore")


def wsl_state() -> dict:
    """{'present': wsl.exe found, 'distro': default distribution ready (WSL2), 'message': text for the user}."""
    if not IS_WIN:
        return {"present": False, "distro": False, "message": ""}
    if not shutil.which("wsl.exe"):
        return {"present": False, "distro": False, "message": "WSL non è installato"}
    try:
        r = _wsl(["-e", "sh", "-c", "uname -m && cat /etc/os-release | head -1"], timeout=120)
        out = _dec(r.stdout)
        if r.returncode == 0 and "x86_64" in out:
            return {"present": True, "distro": True, "message": out.strip().splitlines()[-1]}
        return {"present": True, "distro": False, "message": (_dec(r.stdout) + _dec(r.stderr)).strip()[:300]}
    except Exception as e:                         # noqa: BLE001
        return {"present": True, "distro": False, "message": str(e)}


def start_wsl_install() -> bool:
    """Starts `wsl --install -d Ubuntu` as administrator (Windows asks for confirmation). A restart follows."""
    if not IS_WIN:
        return False
    ps = ("Start-Process -Verb RunAs -FilePath wsl.exe -ArgumentList "
          "'--install','-d','Ubuntu','--no-launch'")
    try:
        subprocess.Popen(["powershell.exe", "-NoProfile", "-Command", ps], creationflags=NO_WINDOW)
        return True
    except Exception:                              # noqa: BLE001
        return False


def to_wsl_path(p: str | Path) -> str:
    """C:\\Users\\x\\job -> /mnt/c/Users/x/job"""
    s = str(Path(p).resolve())
    m = re.match(r"^([A-Za-z]):[\\/](.*)$", s)
    if not m:
        raise ValueError("percorso non su un disco Windows: " + s)
    return "/mnt/%s/%s" % (m.group(1).lower(), m.group(2).replace("\\", "/"))


# ------------------------------------------------------------------ detection
def find() -> dict:
    """{'ok', 'where': 'native'|'wsl'|'', 'version', 'root', 'message'}"""
    if IS_WIN:
        st = wsl_state()
        if not st["distro"]:
            return {"ok": False, "where": "", "version": "", "root": "", "wsl": st,
                    "message": "Serve WSL2 (Linux di Windows): " + st["message"]}
        r = _wsl(["-e", "sh", "-c", f"cat ~/{WSL_DIR}/VERSION 2>/dev/null && test -x ~/{WSL_DIR}/bin/palace-x86_64.bin"
                  " && echo $HOME"], timeout=60)
        out = _dec(r.stdout).split()
        if r.returncode == 0 and len(out) >= 2:
            return {"ok": True, "where": "wsl", "version": out[0], "root": f"{out[1]}/{WSL_DIR}", "wsl": st,
                    "message": "Palace %s in WSL2 (%s)" % (out[0], st["message"])}
        return {"ok": False, "where": "", "version": "", "root": "", "wsl": st,
                "message": "WSL2 pronto, Palace non ancora installato"}
    d = Path(os.environ.get("FEEDLAB_PALACE_DIR", native_dir()))
    exe = d / "bin" / "palace-x86_64.bin"
    if exe.exists():
        v = (d / "VERSION").read_text().strip() if (d / "VERSION").exists() else "?"
        return {"ok": True, "where": "native", "version": v, "root": str(d), "message": f"Palace {v} in {d}"}
    return {"ok": False, "where": "", "version": "", "root": str(d), "message": "Palace non installato"}


# ------------------------------------------------------------------ installation
def latest_asset(timeout: float = 30) -> dict:
    """The newest release of cm-FeedLab that carries the Palace archive."""
    rels = oel._http_json(REPO_API, timeout=timeout)
    for rel in rels:
        for a in rel.get("assets", []):
            if ASSET_RE.match(a.get("name", "")):
                return {"tag": rel["tag_name"], "name": a["name"], "url": a["browser_download_url"],
                        "size": a.get("size", 0)}
    raise RuntimeError("nessuna release di cm-FeedLab con l'archivio di Palace")


def install(tar_path: str | Path | None = None, log=print, progress=None) -> dict:
    """Downloads (or takes) the archive and unpacks it natively (Linux) or inside WSL2 (Windows), then tests it."""
    if tar_path is None:
        a = latest_asset()
        log("Scarico %s (%.0f MB) da %s" % (a["name"], a["size"] / 1e6, a["tag"]))
        tmp = Path(tempfile.gettempdir()) / a["name"]
        oel.download(a["url"], tmp, progress=progress)
        tar_path = tmp
    tar_path = Path(tar_path)
    if IS_WIN:
        st = wsl_state()
        if not st["distro"]:
            raise RuntimeError("Serve WSL2: premi «Attiva WSL2», conferma, riavvia il PC e riprova")
        src = to_wsl_path(tar_path)
        cmd = f"mkdir -p ~/.cm-feedlab && rm -rf ~/{WSL_DIR} && tar -xzf '{src}' -C ~/.cm-feedlab && cat ~/{WSL_DIR}/VERSION"
        r = _wsl(["-e", "sh", "-c", cmd], timeout=600)
        if r.returncode != 0:
            raise RuntimeError("installazione in WSL2 non riuscita: " + (_dec(r.stdout) + _dec(r.stderr))[:400])
    else:
        d = native_dir()
        if d.exists():
            shutil.rmtree(d)
        d.parent.mkdir(parents=True, exist_ok=True)
        with tarfile.open(tar_path) as tf:
            tf.extractall(d.parent, filter="data")
    f = find()
    log(f["message"])
    if f["ok"]:
        t = self_test()
        log("Prova: " + t["message"])
        f["test"] = t
    return f


def self_test() -> dict:
    """Palace starts and its MPI works (no simulation)."""
    try:
        r = _run_shell("bin/mpiexec -n 1 bin/palace-x86_64.bin --help", timeout=120)
        txt = _dec(r.stdout) + _dec(r.stderr)
        ok = "palace" in txt.lower() or "usage" in txt.lower()
        return {"ok": ok, "message": "Palace parte" if ok else txt[-400:]}
    except Exception as e:                         # noqa: BLE001
        return {"ok": False, "message": str(e)}


def _run_shell(cmd: str, timeout: float = 120) -> subprocess.CompletedProcess:
    f = find()
    if not f["ok"]:
        raise RuntimeError(f["message"])
    if f["where"] == "wsl":
        return _wsl(["-e", "sh", "-c", f"cd ~/{WSL_DIR} && {cmd}"], timeout=timeout)
    return subprocess.run(["sh", "-c", cmd], cwd=f["root"], capture_output=True, timeout=timeout)


# ------------------------------------------------------------------ runs
def cpu_layout(np_: int = 0, threads: int = 0) -> tuple[int, int]:
    """MPI processes x OpenMP threads: by default one process per 2 cores, up to 8, 2 threads each... simply
    all physical-ish cores as MPI processes (what Palace prefers), threads 1."""
    n = os.cpu_count() or 2
    return (np_ or max(1, min(16, n // 2 if n >= 8 else n)), threads or 1)


def run_palace(jd: str | Path, np_: int = 0, threads: int = 0) -> int:
    """Runs Palace in the job folder (blocking): log in palace.log, time and peak memory in palace_stats.json."""
    jd = Path(jd)
    f = find()
    if not f["ok"]:
        raise RuntimeError(f["message"])
    n, t = cpu_layout(np_, threads)
    root = f["root"]
    inner = (f"export OMP_NUM_THREADS={t}; cd '{{dir}}' && '{root}/bin/mpiexec' -n {n} "
             f"'{root}/bin/palace-x86_64.bin' palace.json > palace.log 2>&1")
    t0 = time.time()
    if f["where"] == "wsl":
        cmd = ["wsl.exe", "-e", "sh", "-c", inner.format(dir=to_wsl_path(jd))]
        p = subprocess.Popen(cmd, cwd=str(jd), creationflags=NO_WINDOW)
    else:
        p = subprocess.Popen(["sh", "-c", inner.format(dir=str(jd))], cwd=str(jd))
    (jd / "palace_pid.json").write_text(json.dumps({"pid": p.pid, "start": t0, "np": n, "threads": t}))
    rc = p.wait()
    peak = None
    try:
        m = re.search(r"^Total\s+\S+\s+\S+\s+(\S+)\s*$", (jd / "palace.log").read_text(errors="ignore"), re.M)
        peak = m.group(1) if m else None
    except Exception:                              # noqa: BLE001
        pass
    (jd / "palace_stats.json").write_text(json.dumps({"palace_s": time.time() - t0, "np": n, "threads": t,
                                                      "peak_memory": peak, "where": f["where"]}))
    return rc


def create_job(label: str, mesh_fn, f0_ghz: float, band=None, kind: str = "", project: dict | None = None,
               order: int = 2, excite: int = 1) -> Path:
    """A job folder next to the openEMS ones (same queue and job list): mesh_fn(job_dir) makes mesh.msh +
    mesh_info.json, then palace.json and the job script are written."""
    from . import palace_sim
    stamp = time.strftime("%Y%m%d-%H%M%S")
    jd = oel.work_dir() / oel._slug(f"{stamp}_palace_{kind}_{f0_ghz:g}GHz_{label}")
    jd.mkdir(parents=True, exist_ok=False)
    info = mesh_fn(jd)
    palace_sim.write_config(jd, f0_ghz, band=band, order=order, excite=excite)
    app = str(Path(__file__).resolve().parents[1])
    (jd / "palace_run.py").write_text(palace_sim.JOB_SCRIPT.replace("@@APP@@", app))
    meta = {"label": label or kind, "study": "Palace", "kind": kind, "f_ghz": f0_ghz, "created": time.time(),
            "script": "palace_run.py", "solver": "palace", "params": {}, "cells_per_lambda": None,
            "project": project or {}, "mesh": {k: info.get(k) for k in ("n_tets", "unknowns_est", "ram_gb_est")}}
    (jd / "job.json").write_text(json.dumps(meta, indent=1, default=str))
    return jd


def start(job_dirs: list[Path]) -> str:
    """Queue the jobs in the same background runner as openEMS (they survive closing cm-FeedLab)."""
    py = oel.own_python() or sys.executable
    return oel.start_batch(job_dirs, py, oel.OpenEMSInstall())


def main(argv=None):
    ap = argparse.ArgumentParser(prog="feedlab.palace_local")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    i = sub.add_parser("install")
    i.add_argument("--tar")
    a = ap.parse_args(argv)
    if a.cmd == "status":
        print(json.dumps(find(), indent=1))
    else:
        print(json.dumps(install(a.tar), indent=1, default=str))


if __name__ == "__main__":
    main()
