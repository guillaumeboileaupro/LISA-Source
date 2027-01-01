# SPDX-License-Identifier: GPL-3.0-only
import contextlib
from dataclasses import replace
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np

from lisa_source import CartwheelOrbit, project_binary, projection, propagation_frame
from lisa_source.projection_evidence import _sources, build, main, write

NATIVE = importlib.util.find_spec("lisa_tdi_native") is not None
BACKEND = "rust" if NATIVE else "reference"


class ProjectionTests(unittest.TestCase):
    def setUp(self):
        _, self.binary, self.sky = next(_sources(1))
        self.options = {"orbit": CartwheelOrbit(), "phase_time_s": 0., "start_s": 0., "cadence_s": 20.,
                        "samples": 50, "waveform_interval_s": (-1000., 2000.), "backend": BACKEND}

    def project(self, binary=None, **changes):
        return project_binary(binary or self.binary, **{**self.sky, **self.options, **changes})

    def test_native_backend_is_present_when_required(self):
        if os.environ.get("LISA_REQUIRE_NATIVE") == "1":
            self.assertTrue(NATIVE)

    def test_propagation_frame(self):
        for lon, lat in ((0., 0.), (4., -1.1), (2., np.pi/2)):
            k, u, v = propagation_frame(lon, lat)
            np.testing.assert_allclose(np.cross(u, v), k, atol=1e-15)
            np.testing.assert_allclose(np.stack((k, u, v))@np.stack((k, u, v)).T, np.eye(3), atol=1e-15)

    def test_amplitude_and_phase_origin(self):
        near = self.project(replace(self.binary, distance_m=self.binary.distance_m/2))
        base = self.project()
        np.testing.assert_allclose(near.tdi, 2*base.tdi, rtol=1e-9)
        shifted = self.project(phase_time_s=-100., phase_rad=self.sky["phase_rad"]
                               - 2*np.pi*self.binary.gw_frequency_hz*100)
        np.testing.assert_allclose(shifted.links, base.links, rtol=0, atol=1e-11*np.abs(base.links).max())

    def test_support_mask_and_immutability(self):
        result = self.project(waveform_interval_s=(0., 800.))
        self.assertTrue(0 < result.tdi_valid.sum() < result.links_valid.sum() < result.links_valid.size)
        np.testing.assert_array_equal(np.isnan(result.links), ~result.links_valid)
        np.testing.assert_array_equal(np.isnan(result.tdi), ~result.tdi_valid)
        json.dumps(result.manifest, allow_nan=False)
        with self.assertRaises(ValueError):
            result.tdi[0] = 0

    def test_invalid_requests(self):
        for changes in ({"samples": 1}, {"cadence_s": 500.}, {"backend": "auto"}, {"latitude_rad": 2.},
                        {"waveform_interval_s": (1., 0.)}, {"phase_time_s": 1e9}, {"orbit": None},
                        {"generation": 3}, {"waveform_interval_s": (0., 1e7)}):
            with self.subTest(changes), self.assertRaises(ValueError):
                self.project(**changes)
        with self.assertRaises(ValueError):
            self.project(self.binary.to_frame("source").to_distance("transverse_comoving"))
        with self.assertRaises(ValueError):
            CartwheelOrbit(arm_m=-1.)

    def test_missing_rust_is_an_error(self):
        with mock.patch.dict("sys.modules", {"lisa_tdi_native": None}):
            with self.assertRaises(RuntimeError):
                self.project(backend="rust")


class EvidenceTests(unittest.TestCase):
    def test_command_files_and_determinism(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"a"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(main([str(out), "--backend", BACKEND]), 0)
            evidence = json.loads((out/"evidence.json").read_text())
            self.assertEqual(json.loads(stdout.getvalue()), evidence)
            for name, digest in evidence["files_sha256"].items():
                self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
            self.assertEqual(write(Path(root)/"b", backend=BACKEND), evidence)
            with np.load(out/"projections.npz") as data:
                self.assertEqual((data["links"].shape, data["tdi"].shape), ((4, 600, 6), (4, 600, 3)))
            with self.assertRaises(FileExistsError):
                write(out, backend=BACKEND)
        self.assertTrue(build(7, BACKEND)[2]["passed"])

    def test_wrong_conventions_are_reported(self):
        rotate, kernels = projection.rotate_polarization, projection._kernels

        def first_generation(*args):
            links, tdi = kernels(*args)
            return links, lambda t, frame, generation: tdi(t, frame, 1)

        for name, target, function, check in (
                ("polarization sign", "rotate_polarization", lambda p, c, a: rotate(p, c, -a),
                 "link_relative_error"),
                ("cross sign", "rotate_polarization", lambda p, c, a: rotate(p, -c, a), "link_relative_error"),
                ("TDI generation", "_kernels", first_generation, "tdi_relative_error")):
            with self.subTest(name), mock.patch.object(projection, target, function):
                checks = build(backend="reference")[2]["checks"]
                self.assertFalse(checks[check]["passed"])


if __name__ == "__main__":
    unittest.main()
