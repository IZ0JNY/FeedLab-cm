# Feed of the splash: Chaparral 3 rings, 3.4 GHz (9 cm), f/D 0.4, from the shared geometry (FeedLab-core).
# python tools/splash/make_feed_stl.py chaparral.stl   then render_feed.py and make_splash_img.py
import sys; sys.path[:0] = [str(__import__("pathlib").Path(__file__).resolve().parents[2] / "core")]
from feedlab_core import geometry, cad
g = geometry.build("chaparral", 3.4, fD=0.4)
print(g.params)
cad.export_stl(g, sys.argv[1] if len(sys.argv) > 1 else "chaparral.stl", tol=0.05)
