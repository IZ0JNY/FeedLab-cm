"""Windows package: python.org's interpreters stay untouched (signed), so antivirus heuristics have nothing to
flag; the FeedLab icon comes from the shortcuts (same AppUserModelID as the process) and the window."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _iss(**edition) -> str:
    """feedlab.iss as Inno Setup compiles it: {#MyApp...} replaced by the #define defaults (cm-FeedLab) or by the values
    build.ps1 passes for an edition."""
    import re
    iss = (ROOT / "windows" / "feedlab.iss").read_text(encoding="utf-8-sig")
    defs = {**dict(re.findall(r'^\s*#define\s+(\w+)\s+"([^"]*)"', iss, re.M)), **edition}
    defs.pop("MyAppVersion", None)
    iss = "\n".join(l for l in iss.splitlines() if not l.lstrip().startswith("#define MyApp"))
    return re.sub(r"\{#(\w+)\}", lambda m: defs.get(m.group(1), m.group(0)), iss)


def test_no_modified_interpreter():
    build = (ROOT / "windows" / "build.ps1").read_text(encoding="utf-8")
    iss = _iss()
    assert "rcedit-x64.exe" not in build and "& $rcedit" not in build and 'Copy-Item "$build\\python\\pythonw.exe"' not in build
    for line in iss.splitlines():
        if line.startswith(("Name:", "Filename:")) and "Filename:" in line:
            assert "FeedLab.exe" not in line
    assert 'Type: files; Name: "{app}\\python\\FeedLab.exe"' in iss       # removed on upgrade from 0.4.10


def test_shortcuts_share_the_app_id():
    """Each shortcut carries the AppUserModelID of the program it starts (FeedLab or EMELab)."""
    from feedlab import desktop
    iss = _iss()
    shortcuts = [l for l in iss.splitlines() if l.startswith('Name: "{auto')]
    assert shortcuts
    for l in shortcuts:
        app = desktop.APPS["feedlab"]
        assert f'AppUserModelID: "{app["app_id"]}"' in l and 'IconFilename: "{app}\\cm-FeedLab-{#MyAppVersion}.ico"' in l


def test_icon_file_name_changes_with_the_version():
    """Windows caches icons by file name: the 0.9 kept showing the 0.8 icon after an upgrade."""
    iss = _iss()
    ps = (ROOT / "windows" / "build.ps1").read_text(encoding="utf-8")
    assert '"$build\\$stem-$Version.ico"' in ps
    assert 'UninstallDisplayIcon={app}\\cm-FeedLab-{#MyAppVersion}.ico' in iss
    assert 'Type: files; Name: "{app}\\feedlab.ico"' in iss and 'Type: files; Name: "{app}\\cm-FeedLab-*.ico"' in iss
    assert "ie4uinit.exe" in iss and "ChangesAssociations=yes" in iss
    assert "feedlab.ico\"" not in iss.split("[Icons]")[1].split("[Run]")[0]



def test_checksums_published():
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text()
    assert "SHA256SUMS.txt" in (ROOT / "windows" / "build.ps1").read_text(encoding="utf-8")
    assert "SHA256SUMS.txt" in wf and "Get-AuthenticodeSignature" in wf


def test_installer_does_not_download_openems():
    """openEMS is installed from inside the app (tab Full-wave openEMS), never by the setup."""
    iss = _iss()
    assert "openems" not in iss.lower()


def test_signing_is_optional():
    """SignPath signing runs only with its secret, never blocks the release, and checksums follow the signed file."""
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text(encoding="utf-8")
    assert "signpath/github-action-submit-signing-request@v1" in wf
    assert "if: env.SIGNPATH_API_TOKEN != ''" in wf and "continue-on-error: true" in wf
    i_sign, i_sums, i_install = wf.index("Sign the installer"), wf.index("Use the signed installer"), \
        wf.index("Silent install")
    assert i_sign < i_sums < i_install
    assert (ROOT / "windows" / "signpath" / "artifact-configuration.xml").exists()
    assert "SignPath Foundation" in (ROOT / "docs" / "CODE_SIGNING.md").read_text(encoding="utf-8")


def test_existing_folder_is_reported_and_output_kept():
    """Installing over an existing FeedLab says so (IT/EN) and asks; only python\\ and app\\ are wiped, never output\\."""
    iss = _iss()
    assert "italian.AlreadyThere=" in iss and "english.AlreadyThere=" in iss
    assert "CustomMessage('AlreadyThere')" in iss and "function InitializeSetup" in iss and "wpReady" in iss
    assert "WizardSilent" in iss                      # silent installs/updates never stop on the question
    assert "{38C267A2-E8A0-4EB4-BDF2-197896FACF35}_is1" in iss and "AppId={{38C267A2-E8A0-4EB4-BDF2-197896FACF35}" in iss
    wiped = [l for l in iss.splitlines() if l.startswith("Type: filesandordirs")]
    assert wiped and all("output" not in l for l in wiped)


def test_own_identity_next_to_feedlab():
    """cm-FeedLab installs next to FeedLab: another AppId, folder, registry key and taskbar id."""
    iss = _iss()
    assert "6E3F2A41-9B0C-4E5D-A7C2-2F1E0D5B8C47" not in iss          # FeedLab's AppId
    assert "DefaultDirName={localappdata}\Programs\cm-FeedLab" in iss and 'Subkey: "Software\cm-FeedLab"' in iss
    assert 'AppUserModelID: "IZ0JNY.FeedLabCm"' in iss and "OutputBaseFilename=cm-FeedLab-Setup-" in iss


def test_pro_installs_next_to_cm_feedlab():
    """build.ps1 -Edition PRO: another AppId, folder, registry key, icon and taskbar id; Gmsh and SSH only there."""
    import re
    build = (ROOT / "windows" / "build.ps1").read_text(encoding="utf-8")
    d = dict(re.findall(r'"/D(MyApp\w+)=([^"]*)"', build))
    pro = _iss(MyAppName="cm-FeedLab PRO", MyAppDir="cm-FeedLab-PRO", MyAppIdGuid=d["MyAppIdGuid"],
               MyAppUserModelID=d["MyAppUserModelID"].replace("$Edition", "PRO"))
    free = _iss()
    assert "38C267A2" in free and "38C267A2" not in pro and d["MyAppIdGuid"] not in free
    assert "Programs\\cm-FeedLab-PRO" in pro and 'Subkey: "Software\\cm-FeedLab PRO"' in pro
    assert 'AppUserModelID: "IZ0JNY.FeedLabCmPRO"' in pro and "OutputBaseFilename=cm-FeedLab-PRO-Setup-" in pro
    assert 'Name: "{autodesktop}\\cm-FeedLab PRO"' in pro
    req = (ROOT / "requirements-desktop.txt").read_text(encoding="utf-8").lower()
    assert "gmsh" not in req and "paramiko" not in req and '"gmsh>=' in build
