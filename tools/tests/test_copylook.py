"""copylook: colour maths round-trips, LUT format, and a measured match on a synthetic grade."""
import subprocess

import numpy as np
import pytest

from pastiche import copylook as cl

FFMPEG = "/opt/homebrew/bin/ffmpeg"


def test_lab_roundtrip():
    rng = np.random.default_rng(1)
    rgb = rng.random((500, 3))
    assert cl.lab_to_srgb(cl.srgb_to_lab(rgb)) == pytest.approx(rgb, abs=1e-5)
    assert cl.srgb_to_lab(np.array([1.0, 1.0, 1.0]))[0] == pytest.approx(100, abs=1e-3)


def test_identity_transfer_and_cube(tmp_path):
    rgb = np.random.default_rng(2).random((200, 3))
    assert cl.transfer(rgb, cl.NEUTRAL, cl.NEUTRAL) == pytest.approx(rgb, abs=2e-3)
    cube = cl.write_cube(tmp_path / "id.cube", cl.NEUTRAL, cl.NEUTRAL, size=9)
    size, rows = cl.read_cube(cube)
    assert size == 9 and rows.shape == (729, 3)
    assert rows[1] == pytest.approx([1 / 8, 0, 0], abs=3e-3)  # red varies fastest


def test_zone_weights_partition():
    w = cl.zone_weights(np.linspace(0, 100, 11))
    assert w.sum(axis=1) == pytest.approx(np.ones(11)) and (w >= 0).all()


@pytest.fixture()
def graded_pair(tmp_path):
    src = tmp_path / "src.mp4"
    ref = tmp_path / "ref.mp4"
    subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc2=s=320x180:r=12:d=3", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", str(src)], check=True)
    # the "reference look": crushed contrast, warm highlights / cool shadows, less saturation
    subprocess.run([FFMPEG, "-v", "error", "-y", "-i", str(src), "-vf",
                    "curves=all='0/0.06 0.3/0.18 0.7/0.78 1/0.92',colorbalance=rs=-0.1:bs=0.12:rh=0.12:bh=-0.1,"
                    "hue=s=0.6", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(ref)], check=True)
    return src, ref


def test_make_and_apply_moves_clip_onto_look(sandbox_root, graded_pair, tmp_path):
    src, ref = graded_pair
    look = cl.make(str(ref), "Test Look", frames=8)
    folder = sandbox_root / "style/looks/test-look"
    assert (folder / "look.json").exists() and (folder / "generic.cube").exists() and (folder / "reference.jpg").exists()
    assert look["highlights" if False else "tint"]["highlights"][1] > look["tint"]["shadows"][1]  # warm top, cool bottom
    res = cl.apply("Test Look", str(src), str(tmp_path / "out.mp4"), grain=0, vignette=False)
    before, after = res["error_before"], res["error_after"]
    assert after["tone_rmse_L"] < before["tone_rmse_L"] * 0.5
    assert after["tint_delta_ab"] < before["tint_delta_ab"]
    assert abs(after["chroma_ratio"] - 1) < abs(before["chroma_ratio"] - 1)
    still = cl.split_still(str(src), "Test Look", str(tmp_path / "split.jpg"))
    assert still.exists()
    assert [l["name"] for l in cl.list_looks()] == ["Test Look"]
