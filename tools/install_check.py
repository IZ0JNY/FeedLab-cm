"""Checks of the packaged cm-FeedLab (workflow windows.yml, linux/build.sh): Palace's mesh and the server tab. Run with its own Python from its app folder."""
import os
import sys
import tempfile

sys.path.insert(0, os.getcwd())

if __name__ == "__main__":
    import paramiko  # noqa: F401  servers over SSH
    import segno  # noqa: F401     QR code of the phone notifications
    import feedlab
    from feedlab import geometry, openems_sim, openems_local
    from feedlab_core import palace_sim, product
    assert feedlab.APP_NAME == "cm-FeedLab" and product.FULL_WAVE
    print(feedlab.APP_NAME, feedlab.__version__, openems_local.config_dir())
    g = geometry.build("w2imu", 5.76, fD=0.4)
    with tempfile.TemporaryDirectory() as td:            # Gmsh works in the packaged Python
        info = palace_sim.mesh_isolated(palace_sim.plain_feed(g), td, fn="mesh_coax", coax=openems_sim.coax_payload(g),
                                        div_air=4, div_metal=8)
        print("maglia:", info["n_tets"], "tetraedri, porte:", [p["type"] for p in info["ports"]])
        assert info["n_tets"] > 1000 and info["ports"]
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_file(os.path.join(os.getcwd(), "feedlab_main.py"), default_timeout=600)
    at.run()
    errs = [e.value for e in at.exception]
    tabs = [t.label for t in at.tabs]
    print("eccezioni:", errs, "schede:", tabs)
    assert not errs and any("Server" in t for t in tabs)
    print("OK")
