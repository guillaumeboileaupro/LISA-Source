# SPDX-License-Identifier: GPL-3.0-only
"""Example LISA projections with machine-readable evidence.

    python -m lisa_source.projection_evidence OUTPUT_DIRECTORY [--seed SEED] [--backend rust]

Two illustrative white-dwarf binaries are projected at two orbital epochs and
compared with a separate evaluation of light times, links and TDI paths.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from math import cos, pi, sin, sqrt
from pathlib import Path
import platform

import numpy as np
from gw_sources.frames import CircularBinary
from lisa_tdi.channel_basis import xyz_to_aet_matrix

from .orbits import CartwheelOrbit
from .projection import BACKENDS, project_binary

SCHEMA = "lisa-source/projection-evidence/1"
# Entered separately from GW-Constants (exact, CODATA 2018, IAU 2015).
C, G, SUN, KPC = 299792458., 6.67430e-11, 1.3271244e20/6.67430e-11, 3.0856775814913673e19
AU, YEAR, ARM = 149597870700., 31557600., 2.5e9
CADENCE, SAMPLES, WAVEFORM = 10., 600, (400., 5600.)
EPOCHS = (0., 120*86400.)
# name, masses [Msun], GW frequency [Hz], distance [kpc]
SOURCES = (("white_dwarf_binary_3mHz", .6, .5, 3e-3, 8.), ("white_dwarf_binary_8mHz", .6, .25, 8e-3, 5.))
LINKS = ("12", "21", "13", "31", "23", "32")
# Second-generation X, spacecraft from the final reception backwards.
PATHS = (("131212131", 1), ("121313121", -1))


def _sources(seed):
    rng = np.random.default_rng(seed)
    for name, m1, m2, f, distance in SOURCES:
        binary = CircularBinary(m1*SUN, m2*SUN, "observer", f, "observer", 0., distance*KPC, "luminosity",
                                float(np.arccos(rng.uniform(-1, 1))), float(rng.uniform(0, pi)))
        yield name, binary, {"longitude_rad": float(rng.uniform(0, 2*pi)),
                             "latitude_rad": float(np.arcsin(rng.uniform(-1, 1))),
                             "phase_rad": float(rng.uniform(0, 2*pi))}


def _position(spacecraft, t):
    """Cartwheel position, written with guiding-centre and breathing terms."""
    a, b = 2*pi*t/YEAR, 2*pi*(spacecraft-1)/3
    e = ARM/(2*sqrt(3)*AU)
    return AU*np.stack((np.cos(a)+e*(np.sin(a)*np.cos(a)*sin(b)-(1+np.sin(a)**2)*cos(b)),
                        np.sin(a)+e*(np.sin(a)*np.cos(a)*cos(b)-(1+np.cos(a)**2)*sin(b)),
                        -sqrt(3)*e*(np.cos(a)*cos(b)+np.sin(a)*sin(b))), axis=-1)


def _light_time(link, t):
    """Solve c tau = |x_receiver(t) - x_sender(t - tau)|."""
    receiver, tau = _position(int(link[1]), t), np.full_like(t, ARM/C)
    for _ in range(8):
        tau = np.linalg.norm(receiver-_position(int(link[0]), t-tau), axis=-1)/C
    return tau


class DirectResponse:
    """Analytic wave, endpoint link response and explicit TDI-2 paths."""
    def __init__(self, binary, sky, phase_time, interval):
        lon, lat, psi = sky["longitude_rad"], sky["latitude_rad"], binary.polarization_rad
        n = np.array([cos(lat)*cos(lon), cos(lat)*sin(lon), sin(lat)])
        u = np.array([sin(lat)*cos(lon), sin(lat)*sin(lon), -cos(lat)])
        v = np.cross(-n, u)
        p, q = u*cos(psi)+v*sin(psi), v*cos(psi)-u*sin(psi)
        m1, m2, self.f = binary.mass1_kg, binary.mass2_kg, binary.gw_frequency_hz
        h0 = 4*(G*(m1*m2)**.6/(m1+m2)**.2/C**2)**(5/3)*(pi*self.f/C)**(2/3)/binary.distance_m
        ci = cos(binary.inclination_rad)
        self.plus = h0*(1+ci**2)/2*(np.outer(p, p)-np.outer(q, q))
        self.cross = h0*ci*(np.outer(p, q)+np.outer(q, p))
        self.k, self.phase, self.zero, self.interval = -n, sky["phase_rad"], phase_time, interval

    def _wave(self, t, position, n):
        """n_a n_b h_ab at an event, and whether the waveform covers it."""
        origin = t-position@self.k/C
        angle = 2*pi*self.f*(origin-self.zero)+self.phase
        value = (np.cos(angle)*np.einsum("ta,ab,tb->t", n, self.plus, n)
                 + np.sin(angle)*np.einsum("ta,ab,tb->t", n, self.cross, n))
        return value, (origin >= self.interval[0]) & (origin <= self.interval[1])

    def link(self, link, t):
        tau = _light_time(link, t)
        receiver, sender = _position(int(link[1]), t), _position(int(link[0]), t-tau)
        n = (receiver-sender)/(C*tau)[:, None]
        emitted, a = self._wave(t-tau, sender, n)
        received, b = self._wave(t, receiver, n)
        return (emitted-received)/2/(1-n@self.k), a & b

    def tdi(self, t):
        out, valid = np.zeros((len(t), 3)), np.ones((len(t), 3), dtype=bool)
        for i in range(3):
            for path, sign in PATHS:
                path = [(int(x)-1+i) % 3+1 for x in path]

                def reception(time, steps):
                    for receiver, sender in zip(path[:steps], path[1:]):
                        time = time-_light_time(f"{sender}{receiver}", time)
                    return time

                for step, (receiver, sender) in enumerate(zip(path, path[1:])):
                    y, covered = self.link(f"{sender}{receiver}", reception(t, step))
                    # A delayed fractional frequency carries d(t - delay)/dt.
                    rate = (reception(t+50, step)-reception(t-50, step))/100
                    out[:, i] += sign*rate*y
                    valid[:, i] &= covered
        return out, valid


def build(seed=20270101, backend="rust"):
    """Return (arrays, manifests, evidence dictionary)."""
    orbit = CartwheelOrbit()
    probe = np.linspace(0, YEAR, 97)
    positions = [orbit.state(i, probe)[0] for i in (1, 2, 3)]
    step = 100.
    velocity_error = max(np.max(np.linalg.norm(
        (orbit.state(i, probe+step)[0]-orbit.state(i, probe-step)[0])/(2*step)-orbit.state(i, probe)[1],
        axis=-1))/(2*pi*AU/YEAR) for i in (1, 2, 3))
    values = {
        "orbit_position_error_m": [max(float(np.max(np.linalg.norm(x-_position(i+1, probe), axis=-1)))
                                       for i, x in enumerate(positions))],
        "orbit_arm_relative_error": [max(float(np.max(np.abs(np.linalg.norm(
            positions[i]-positions[j], axis=-1)/ARM-1))) for i, j in ((0, 1), (1, 2), (2, 0)))],
        "orbit_velocity_relative_error": [velocity_error],
        "link_relative_error": [], "tdi_relative_error": [], "support_mismatches": [],
        "backend_relative_error": [],
    }
    limits = {"orbit_position_error_m": 1e-2, "orbit_arm_relative_error": 1e-11,
              "orbit_velocity_relative_error": 1e-9, "link_relative_error": 1e-6, "tdi_relative_error": 1e-6,
              "support_mismatches": 0, "backend_relative_error": 1e-9}
    fields = {k: [] for k in ("time_s", "links", "links_valid", "tdi", "tdi_valid", "direct_tdi")}
    manifests, names, measurements = {}, [], {}
    for name, binary, sky in _sources(seed):
        for epoch in EPOCHS:
            interval = tuple(epoch+x for x in WAVEFORM)
            options = {**sky, "orbit": orbit, "phase_time_s": epoch, "start_s": epoch, "cadence_s": CADENCE,
                       "samples": SAMPLES, "waveform_interval_s": interval}
            result = project_binary(binary, backend=backend, **options)
            direct = DirectResponse(binary, sky, epoch, interval)
            pairs = [direct.link(link, result.time_s) for link in LINKS]
            links, links_valid = (np.stack(x, axis=1) for x in zip(*pairs))
            tdi, tdi_valid = direct.tdi(result.time_s)
            values["support_mismatches"].append(
                int(np.sum(links_valid != result.links_valid)+np.sum(tdi_valid != result.tdi_valid)))

            def error(a, b, valid):
                return float(np.max(np.abs(a-b)[valid])/np.max(np.abs(b[valid])))
            values["link_relative_error"].append(error(result.links, links, links_valid & result.links_valid))
            values["tdi_relative_error"].append(error(result.tdi, tdi, tdi_valid & result.tdi_valid))
            if backend == "rust":
                other = project_binary(binary, backend="reference", **options)
                values["backend_relative_error"] += [
                    error(result.links, other.links, result.links_valid & other.links_valid),
                    error(result.tdi, other.tdi, result.tdi_valid & other.tdi_valid)]
            label = f"{name}_day_{int(epoch/86400)}"
            rows = result.tdi_valid.all(axis=1)
            rms = np.sqrt(np.mean((result.tdi[rows]@xyz_to_aet_matrix().T)**2, axis=0))
            measurements[label] = {f"{c}_rms": float(x) for c, x in zip("AET", rms)}
            names.append(label)
            manifests[label] = result.manifest
            for key, a in zip(fields, (result.time_s, result.links, result.links_valid, result.tdi,
                                       result.tdi_valid, np.where(tdi_valid, tdi, np.nan))):
                fields[key].append(a)
    checks = {k: {"value": float(max(v)), "limit": limits[k], "passed": bool(max(v) <= limits[k])}
              for k, v in values.items() if v}
    configuration = {"seed": seed, "backend": backend, "cadence_s": CADENCE, "samples": SAMPLES,
                     "waveform_interval_s": WAVEFORM, "epochs_s": EPOCHS, "tdi_generation": 2,
                     "sources": SOURCES, "orbit_sha256": orbit.identity()}

    def installed(name):
        try:
            return version(name)
        except PackageNotFoundError:
            return None
    evidence = {
        "schema": SCHEMA, "qualification": "numerical fixture", "configuration": configuration,
        "configuration_sha256": hashlib.sha256(json.dumps(configuration, sort_keys=True).encode()).hexdigest(),
        "environment": {"python": platform.python_version(), "machine": platform.machine(),
                        **{n: installed(n) for n in ("numpy", "lisa-source", "gw-sources", "lisa-tdi",
                                                     "lisa-tdi-native", "gw-core", "gw-constants")}},
        "checks": checks, "measurements": measurements, "passed": all(c["passed"] for c in checks.values()),
    }
    return {k: np.array(v) for k, v in fields.items()}, (names, manifests), evidence


def write(directory, seed=20270101, backend="rust"):
    """Write into a new directory; an existing one is never modified."""
    arrays, (names, manifests), evidence = build(seed, backend)
    directory = Path(directory)
    directory.mkdir(parents=True)
    np.savez(directory/"projections.npz", **arrays)
    (directory/"manifest.json").write_text(json.dumps(
        {"schema": "lisa-source/projection-set/1", "data": "projections.npz",
         "axes": {"links": ["record", "sample", "link"], "tdi": ["record", "sample", "channel"]},
         "records": names, "projections": manifests}, indent=2, sort_keys=True, allow_nan=False)+"\n",
        encoding="ascii")
    evidence["files_sha256"] = {name: hashlib.sha256((directory/name).read_bytes()).hexdigest()
                                for name in ("manifest.json", "projections.npz")}
    text = json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False)+"\n"
    (directory/"evidence.json").write_text(text, encoding="ascii")
    return json.loads(text)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--backend", choices=BACKENDS, default="rust")
    args = parser.parse_args(argv)
    evidence = write(args.directory, args.seed, args.backend)
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
