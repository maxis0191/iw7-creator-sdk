"""Indirect-radiance reduction tests, with CUDA optional."""
import os
from pathlib import Path
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bake"))
try:
    import numpy as np
    import rt
except ImportError as err:
    raise unittest.SkipTest(f"bake environment missing: {err}")


class GatherRadianceMean(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.radiance = rng.random((127, 3), dtype=np.float32)
        self.radiance[-3:] = [[0.15, 0.4, 0.8], [0, 0, 0], [1.5, 0.5, 0.25]]
        self.indices = rng.integers(0, len(self.radiance), (19, 512), dtype=np.int32)

    def test_cpu_uses_numpy_without_loading_cuda(self):
        expected = self.radiance[self.indices].mean(axis=1)
        with patch.dict(os.environ, IWZ_RT_BACKEND="cpu"), patch.object(rt, "_load_gpu") as load:
            result = rt.gather_radiance_mean(self.radiance, self.indices)
        load.assert_not_called()
        np.testing.assert_array_equal(result, expected)

    def test_auto_falls_back_when_cupy_is_missing(self):
        expected = self.radiance[self.indices].mean(axis=1)
        with patch.dict(os.environ, IWZ_RT_BACKEND="auto"), patch.object(
            rt, "_load_gpu", return_value=(None, ImportError("No module named cupy"))
        ):
            np.testing.assert_array_equal(rt.gather_radiance_mean(self.radiance, self.indices), expected)

    def test_gpu_matches_numpy_across_chunks_and_partial_warps(self):
        gpu, err = rt._load_gpu()
        if gpu is None:
            self.skipTest(f"CUDA unavailable: {err}")
        with patch.dict(os.environ, IWZ_RT_BACKEND="gpu"), patch.object(gpu, "MAX_ROWS", 7):
            for rays in (1, 17, 33, 512):
                with self.subTest(rays=rays):
                    indices = np.ascontiguousarray(self.indices[:, :rays])
                    result = rt.gather_radiance_mean(self.radiance, indices)
                    self.assertEqual(result.dtype, np.float32)
                    self.assertLess(float(np.max(np.abs(result - self.radiance[indices].mean(axis=1)))), 1e-5)
            self.assertEqual(rt.gather_radiance_mean(self.radiance, self.indices[:0]).shape, (0, 3))


if __name__ == "__main__":
    unittest.main()
