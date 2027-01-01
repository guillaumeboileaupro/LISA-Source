# SPDX-License-Identifier: GPL-3.0-only
"""Analytic heliocentric orbits, first order in eccentricity."""
from dataclasses import asdict, dataclass
import hashlib
import json
from math import isfinite, pi, sqrt

from gw_constants import AU_M, LISA_NOMINAL_ARM_M
import numpy as np

MODEL_ID = "heliocentric-cartwheel-first-order-v1"


@dataclass(frozen=True)
class CartwheelOrbit:
    """Three spacecraft with constant equal arms, in heliocentric ecliptic axes.

    With a = 2 pi t/period + longitude, b_i = 2 pi i/3 + phase (i = 0, 1, 2),
    radius R and eccentricity e = arm/(2 sqrt(3) R):

        x = R cos a + e R/2 (cos(2a - b) - 3 cos b)
        y = R sin a + e R/2 (sin(2a - b) - 3 sin b)
        z = -sqrt(3) e R cos(a - b)

    This is an idealized geometry, not a mission orbit.
    """
    arm_m: float = LISA_NOMINAL_ARM_M
    radius_m: float = AU_M
    period_s: float = 365.25*86400  # Julian year, exact by definition
    longitude_rad: float = 0.
    phase_rad: float = 0.

    def __post_init__(self):
        if (not all(isfinite(x) for x in asdict(self).values())
                or min(self.arm_m, self.radius_m, self.period_s) <= 0 or self.arm_m > .1*self.radius_m):
            raise ValueError("finite angles, positive sizes and an arm below 0.1 radius are required")

    def state(self, spacecraft, times_s):
        """Position [m] and velocity [m/s] of spacecraft 1, 2 or 3."""
        if spacecraft not in (1, 2, 3):
            raise ValueError("spacecraft must be 1, 2 or 3")
        rate = 2*pi/self.period_s
        a = rate*np.asarray(times_s, dtype=float)+self.longitude_rad
        b = 2*pi*(spacecraft-1)/3+self.phase_rad
        r, d = self.radius_m, self.arm_m/(4*sqrt(3))  # d = e R/2
        position = np.stack((r*np.cos(a)+d*(np.cos(2*a-b)-3*np.cos(b)),
                             r*np.sin(a)+d*(np.sin(2*a-b)-3*np.sin(b)),
                             -2*sqrt(3)*d*np.cos(a-b)), axis=-1)
        velocity = rate*np.stack((-r*np.sin(a)-2*d*np.sin(2*a-b),
                                  r*np.cos(a)+2*d*np.cos(2*a-b),
                                  2*sqrt(3)*d*np.sin(a-b)), axis=-1)
        return position, velocity

    def table(self, first_s, last_s, *, step_s=5000.):
        """States covering [first, last], as LISA-TDI geometries expect them."""
        count = max(4, int(np.ceil((last_s-first_s)/step_s))+1)
        t = np.linspace(first_s, last_s, count)
        return [(t, *self.state(i, t)) for i in (1, 2, 3)]

    def identity(self):
        text = json.dumps([MODEL_ID, asdict(self)], sort_keys=True, separators=(",", ":"))
        return hashlib.sha256(text.encode("ascii")).hexdigest()

    def provenance(self):
        return {"model": MODEL_ID, **asdict(self), "identity_sha256": self.identity(),
                "frame": "idealized heliocentric ecliptic, Cartesian, metres",
                "time_origin": "t = 0 when the constellation longitude equals longitude_rad"}
