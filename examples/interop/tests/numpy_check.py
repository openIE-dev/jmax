import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))
import numpy as np
import jmax as jm

if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
a = np.arange(36, dtype=np.float32).reshape(6,6)
for raw in (a[::-2, ::2], np.asfortranarray(a), np.array(2.), np.empty((0,4))):
    expected = raw.copy()
    with jm.Array.from_numpy(raw) as v:
        raw[...] = 0
        got = v.numpy()
        assert got.dtype == np.float64 and got.shape == expected.shape
        got[...] = -1
        owned = v.numpy()
    np.testing.assert_array_equal(owned, expected)
assert jm.live_handles() == 0
print("PASS NumPy independent copies, strides, Fortran order, scalar, empty, 0 live handles")
