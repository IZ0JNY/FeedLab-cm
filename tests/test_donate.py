"""«Buy me a coffee»: PayPal sponsor buttons in Credits and in the release notes."""
import importlib.util
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from feedlab import donate, i18n

_spec = importlib.util.spec_from_file_location(
    "release_notes_donate", Path(__file__).resolve().parent.parent / "tools" / "release_notes_donate.py")
rn = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rn)
ACC = "sponsor@example.com"


def test_box_is_the_core_one():
    from feedlab_core import donate as core
    assert donate.TIERS is core.TIERS and donate.PAYPAL_ME == core.PAYPAL_ME
    assert donate.TEXT_IT.startswith("cm-FeedLab è il frutto") and donate.TITLE_EN == "Support cm-FeedLab"
    assert rn.donate.__file__.endswith(str(Path("core", "feedlab_core", "donate.py")))
    assert "Sostieni cm-FeedLab / Support cm-FeedLab" in rn.with_donate("# Note", ACC)


def test_tiers():
    assert [(it, en, a) for it, en, _c, a in donate.TIERS] == [
        ("Alluminio", "Aluminium", 5), ("Ottone", "Brass", 10), ("Rame", "Copper", 20),
        ("Argento", "Silver", 50), ("Oro", "Gold", 100), ("Platino", "Platinum", None)]
    assert donate.account() == "https://paypal.me/IZ0JNY"                 # Ivan, 2026-12-06
    assert donate.url(20) == "https://paypal.me/IZ0JNY/20EUR" and donate.url(None) == "https://paypal.me/IZ0JNY"
    assert donate.url(5, ACC) == "https://paypal.me/IZ0JNY/5EUR"           # an e-mail account is ignored


def test_no_account_nothing_shown(monkeypatch):
    monkeypatch.delenv("FEEDLAB_PAYPAL", raising=False)
    monkeypatch.setattr(donate, "account", lambda: "")
    assert donate.buttons_html(acc="") == ""
    assert rn.with_donate("# Note\n", "") == "# Note\n"


def test_credits_buttons_amounts_hidden():
    for lang in ("it", "en"):
        h = donate.buttons_html(lang, ACC)
        assert h.count("<a ") == 6 and ">☕ " in h
    assert "Platinum (any amount)" in donate.buttons_html("en", ACC) and "Platino (importo libero)" in donate.buttons_html("it", ACC)
    assert "Aluminium €5" in donate.buttons_html("en", ACC) and "Oro 100 €" in donate.buttons_html("it", ACC)
    assert i18n.tr(donate.TEXT_IT, "en") == donate.TEXT_EN


def test_release_notes():
    out = rn.with_donate("# Note", ACC)
    for it, en, _c, _a in donate.TIERS:
        assert f"[![Sponsor {it} · {en}" in out
    assert out.count("](https://paypal.me/IZ0JNY") == 6 and "Oro · Gold 100 €" in out
    twice = rn.with_donate(rn.with_donate(out, "a@example.com"), "b@example.com")
    assert twice.count(rn.MARK) == 1 and "a@example.com" not in twice


def test_section_after_newest_version():
    notes = "## FeedLab 2\n\nnew\n\n---\n\n## FeedLab 1\n\nold\n"
    out = rn.with_donate(notes, ACC)
    assert out.index(rn.MARK) < out.index("## FeedLab 1") and out.index("new") < out.index(rn.MARK)
    again = rn.with_donate(out, "b@example.com")
    assert again.count(rn.MARK) == 1 and again.count("## FeedLab 1") == 1 and "old" in again
    assert rn.with_donate(out, "").count(rn.MARK) == 0



def test_sponsors_only_on_github():
    from feedlab import credits
    assert not hasattr(credits, "SPONSORS")
    assert (Path(__file__).resolve().parent.parent / "SPONSORS.md").exists()
    assert "SPONSORS" not in rn.with_donate("# Note", ACC)          # no mention of donors (Ivan, 1.1.0)


def test_credits_levels_and_button():
    for lang in ("it", "en"):
        lv = donate.levels(lang)
        assert [a for *_x, a in lv] == [5, 10, 20, 50, 100, None]      # Platinum = free amount (last, default)
        assert [m for m, *_x in lv] == [it for it, _e, _c, _a in donate.TIERS]
        for m, *_x in lv:
            assert "<svg" in donate.feed_svg(m) and donate.METAL[m][0] in donate.feed_svg(m)
            assert "Gradient" not in donate.feed_svg(m)                 # dropped by the Streamlit sanitizer
    assert donate.levels("it")[-1][1:3] == ("Platino", "offerta libera")
    assert donate.levels("en")[-1][1:3] == ("Platinum", "any amount") and donate.levels("en")[2][1:3] == ("Copper", "€20")
    assert donate.button_label("Oro", "100 €") == "💳 Dona con PayPal (Oro, 100 €)"
    assert donate.url(donate.levels()[-1][3], ACC) == donate.PAYPAL_ME
    for it, en in ((donate.BUTTON_IT, donate.BUTTON_EN), (donate.TITLE_IT, donate.TITLE_EN),
                   (donate.TIERS_IT, donate.TIERS_EN), (donate.FREE_LEVEL_IT, donate.FREE_LEVEL_EN)):
        assert i18n.tr(it, "en") == en
