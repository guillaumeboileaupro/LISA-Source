# SPDX-License-Identifier: GPL-3.0-only
"""Six links compared with LISA GW Response 4.0.0, a separate simulator.

Convention map, from LISA GW Response to LISA-Source:

- link "12" is received on 1 and emitted from 2; here it is sent from 1 to 2;
- its basis (u', v') equals (v, -u), which changes the sign of both polarizations
  and cancels the minus signs of its binary waveform;
- its initial phase has the opposite sign; its polarization angle is the same.

The orbit is the analytic LISA-Source model in both codes. Light times and
amplitudes are calculated here, without LISA-TDI or GW-Sources.
"""
from dataclasses import replace
import importlib.util
import math
import os
import unittest
import warnings

import numpy as np

from lisa_source import CartwheelOrbit, project_binary
from lisa_source.projection_evidence import _sources
from lisa_tdi.optical_links import LINKS

EXTERNAL = importlib.util.find_spec("lisagwresponse") is not None
NATIVE = importlib.util.find_spec("lisa_tdi_native") is not None
C = 299792458.
# The sampled strain has 200 points per period. This limit is the one already
# used for the links in lisa_source.projection_evidence.
LIMIT = 1e-6


def light_time(orbit, sender, receiver, t):
    """Solve c L = |x_receiver(t) - x_sender(t - L)| by fixed-point iteration."""
    arrival = orbit.state(receiver, t)[0]
    delay = np.zeros_like(t)
    for _ in range(12):
        delay = np.linalg.norm(arrival-orbit.state(sender, t-delay)[0], axis=-1)/C
    return delay


def external_links(binary, sky, orbit, times, phase_time_s, **changes):
    """Links of the external code in LISA-Source order."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        from lisagwresponse import GalacticBinary
    gm = 6.67430e-11*(binary.mass1_kg*binary.mass2_kg)**.6/(binary.mass1_kg+binary.mass2_kg)**.2
    f = binary.gw_frequency_hz
    amplitude = 2*(gm/C**3)**(5/3)*(math.pi*f)**(2/3)*C/binary.distance_m
    options = dict(A=amplitude, f=f, phi0=-sky["phase_rad"], iota=binary.inclination_rad,
                   psi=binary.polarization_rad, t_init=phase_time_s,
                   ra=sky["longitude_rad"], dec=sky["latitude_rad"])
    code = [int(link[1]+link[0]) for link in LINKS]  # Receiver first.
    position = [{s: (lambda t, s=s, i=i: orbit.state(s, t)[0][..., i]) for s in (1, 2, 3)}
                for i in range(3)]
    delays = {n: (lambda t, n=n: light_time(orbit, n % 10, n//10, t)) for n in code}
    model = GalacticBinary(**{**options, **changes}, orbits="unused", x=position[0],
                           y=position[1], z=position[2], ltt=delays)
    return model.compute_gw_response(times, code)


@unittest.skipUnless(EXTERNAL or os.environ.get("LISA_REQUIRE_EXTERNAL") == "1",
                     "LISA GW Response is not installed")
class ExternalResponseTests(unittest.TestCase):
    def compare(self, binary, sky, *, orbit=CartwheelOrbit(longitude_rad=.7, phase_rad=.4),
                start=0., phase_time=0., **changes):
        result = project_binary(
            binary, **sky, orbit=orbit, phase_time_s=phase_time, start_s=start, cadence_s=20.,
            samples=200, waveform_interval_s=(start-1500., start+5500.),
            backend="rust" if NATIVE else "reference")
        self.assertTrue(result.links_valid.all())
        other = external_links(binary, sky, orbit, result.time_s, phase_time, **changes)
        return np.max(abs(result.links-other))/np.max(abs(other))

    def test_sources_positions_and_epochs(self):
        for seed in range(6):
            for _, binary, sky in _sources(seed):
                for start in (0., 1.1e7):
                    with self.subTest(seed=seed, start=start):
                        self.assertLess(self.compare(binary, sky, start=start,
                                                     phase_time=start+300.), LIMIT)

    def test_inclination_and_polarization_limits(self):
        _, binary, sky = next(iter(_sources(1)))
        for inclination in (0., math.pi/2, math.pi):
            for angle in (0., math.pi/4, 1.1):
                with self.subTest(inclination=inclination, angle=angle):
                    source = replace(binary, inclination_rad=inclination, polarization_rad=angle)
                    self.assertLess(self.compare(source, sky), LIMIT)

    def test_convention_mistakes_are_detected(self):
        _, binary, sky = next(iter(_sources(1)))
        for changes in ({"phi0": sky["phase_rad"]}, {"psi": -binary.polarization_rad},
                        {"iota": math.pi-binary.inclination_rad},
                        {"ra": sky["longitude_rad"]+.01}, {"t_init": 20.}):
            with self.subTest(changes):
                self.assertGreater(self.compare(binary, sky, **changes), 1e3*LIMIT)


if __name__ == "__main__":
    unittest.main()
