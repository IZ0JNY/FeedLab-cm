"""3D of the «🖨️ LNB holder ring» tab: the whole feed and ring always in the frame (Ivan 9/12/2026: on the 6 cm
W2IMU the long feed came out cut at the top and bottom). The ring's figure (feedlab_core.lnb_ring.figure) uses
plotly's default camera; here the same view direction gets view3d.fit (orthographic, true proportions, part at 90 %
of a frame assumed narrower than tall, so it also fits the narrow column)."""

EYE = (1.5, -1.3, 0.7)
RATIO = 0.6        # frame width / height assumed: the part fits both a narrow column and the full width


def install() -> None:
    from feedlab_core import lnb_ring, view3d
    if getattr(lnb_ring.figure, "_fl_fit", False):
        return
    orig = lnb_ring.figure

    def figure(*a, **k):
        fig = orig(*a, **k)
        try:
            view3d.fit(fig, EYE, ratio=RATIO, fill=0.90)
        except Exception:
            pass
        return fig
    figure._fl_fit = True
    lnb_ring.figure = figure
