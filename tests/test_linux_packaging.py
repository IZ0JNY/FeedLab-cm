"""Linux package: built by linux/build.sh in the same workflow as Windows and published in the same release."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_build_script_and_package_files():
    build = (ROOT / "linux" / "build.sh").read_text(encoding="utf-8")
    assert "requirements-desktop.txt" in build and "appimagetool" in build and "SHA256SUMS-linux.txt" in build and "--selftest" in build
    control = (ROOT / "linux" / "control.in").read_text(encoding="utf-8")
    assert "Package: feedlab-cm" in control and "@VERSION@" in control and "@SIZE@" in control
    assert "gir1.2-webkit2-4.1" in control                      # native window, else the browser
    desktop = (ROOT / "linux" / "feedlab-cm.desktop").read_text(encoding="utf-8")
    assert "Exec=feedlab-cm" in desktop and "Icon=feedlab-cm" in desktop


def test_release_has_windows_and_linux():
    wf = (ROOT / ".github" / "workflows" / "windows.yml").read_text()
    assert "linux/build.sh" in wf and "needs: [build, linux]" in wf
    assert "cm-FeedLab-*-x86_64.AppImage" in wf and "cm-FeedLab-Setup-*.exe" in wf
    assert "amd64.deb" not in wf and "--no-deb" in wf             # Ivan (0.4.30): AppImage + Windows only
    assert "gh release upload" in wf                            # adds missing files, never overwrites


def test_lives_next_to_feedlab():
    """cm-FeedLab and FeedLab on the same PC: own package, launcher, install folder and AppImage name."""
    build = (ROOT / "linux" / "build.sh").read_text(encoding="utf-8")
    assert "/opt/feedlab-cm" in build and 'NAME="cm-FeedLab-' in build
    assert "opt/feedlab\"" not in build and "/opt/feedlab/" not in build
