# SPDX-License-Identifier: GPL-3.0-only
"""Single circular binary in the LISA links and TDI channels.

The source model comes from GW-Sources; light times, link response and TDI
come from LISA-TDI. This module fixes the phase, polarization and sky
conventions between them and records the domain of validity.
"""
from dataclasses import asdict, dataclass
from math import ceil, cos, isfinite, pi, sin

from gw_constants import C_M_S, CATALOG_SHA256
from gw_sources.circular_binary import chirp_mass_kg, source_frequency_derivative_hz_s
from gw_sources.frames import CircularBinary, observed_polarization_amplitudes, rotate_polarization
from lisa_tdi.broadband import SampledStrain, link_strain_response, xyz_strain_response
from lisa_tdi.ephemeris import GeometricDelays, HermiteOrbit
from lisa_tdi.optical_links import LINKS
from lisa_tdi.plane_wave import PolarizationFrame
import numpy as np

from .orbits import CartwheelOrbit

SCHEMA = "lisa-source/projection/1"
BACKENDS = ("rust", "reference")
TDI_CHANNELS = ("X", "Y", "Z")
MAX_SAMPLES = 2**20
STRAIN_SAMPLES_PER_PERIOD = 200


def propagation_frame(longitude_rad, latitude_rad):
    """Right-handed (k, u, v) for a source at ecliptic longitude and latitude.

    The wave travels along k = -n, with n the source direction. u points to
    decreasing latitude and v to decreasing longitude.
    """
    lon, lat = float(longitude_rad), float(latitude_rad)
    if not (isfinite(lon) and isfinite(lat) and abs(lat) <= pi/2):
        raise ValueError("finite longitude and latitude in [-pi/2, pi/2] are required")
    k = -np.array([cos(lat)*cos(lon), cos(lat)*sin(lon), sin(lat)])
    u = np.array([sin(lat)*cos(lon), sin(lat)*sin(lon), -cos(lat)])
    v = np.array([sin(lon), -cos(lon), 0.])
    return k, u, v


@dataclass(frozen=True, eq=False)
class Projection:
    """Fractional frequency (sample, channel); unsupported samples are NaN."""
    time_s: np.ndarray
    links: np.ndarray
    links_valid: np.ndarray
    tdi: np.ndarray
    tdi_valid: np.ndarray
    manifest: dict


def _kernels(backend, states, strain, workers):
    """Link and TDI response functions of the requested backend only."""
    if backend == "reference":
        geometry = GeometricDelays(tuple(HermiteOrbit(*s) for s in states))
        sampled = SampledStrain(strain["values"], start_s=strain["start_s"], cadence_s=strain["cadence_s"],
                                derivatives=strain["derivatives"])
        return (lambda t, frame: link_strain_response(t, geometry=geometry, frame=frame, strain=sampled),
                lambda t, frame, generation: xyz_strain_response(
                    t, geometry=geometry, frame=frame, strain=sampled, generation=generation))
    try:
        import lisa_tdi_native  # noqa: F401
    except ImportError as exc:
        raise RuntimeError("Rust response unavailable; install the native extra explicitly") from exc
    from lisa_tdi.native_broadband import (
        NativeGeometry, NativeStrain, link_strain_response_native, xyz_strain_response_native)
    geometry = NativeGeometry(states)
    sampled = NativeStrain(strain["values"], start_s=strain["start_s"], cadence_s=strain["cadence_s"],
                           derivatives=strain["derivatives"])
    return (lambda t, frame: link_strain_response_native(
                t, geometry=geometry, frame=frame, strain=sampled, workers=workers),
            lambda t, frame, generation: xyz_strain_response_native(
                t, geometry=geometry, frame=frame, strain=sampled, generation=generation, workers=workers))


def project_binary(binary, *, orbit, longitude_rad, latitude_rad, phase_rad, phase_time_s, start_s,
                   cadence_s, samples, waveform_interval_s, generation=2, backend="rust", workers=1,
                   max_drift_phase_rad=.1):
    """Project a monochromatic circular binary into six links and X, Y, Z.

    In the principal basis (p, q) of GW-Sources, at the heliocentre and with
    s = t - phase_time_s, h_plus = A_plus cos(2 pi f s + phase) and h_cross =
    A_cross sin(2 pi f s + phase). p is u rotated right-handedly about k by the
    polarization angle. The waveform exists for heliocentre times inside
    waveform_interval_s; there is no extrapolation or taper.

    The output is the fractional frequency of the received minus the local
    beam. Terms of order v/c in the gravitational-wave response are neglected.
    Segments whose frequency drift changes the phase by more than
    max_drift_phase_rad are rejected.
    """
    if not isinstance(binary, CircularBinary) or not isinstance(orbit, CartwheelOrbit):
        raise ValueError("expected a GW-Sources CircularBinary and a CartwheelOrbit")
    if backend not in BACKENDS:
        raise ValueError("backend must be 'rust' or 'reference'")
    if type(generation) is not int or generation not in (1, 2):
        raise ValueError("generation must be 1 or 2")
    if type(samples) is not int or not 2 <= samples <= MAX_SAMPLES:
        raise ValueError("samples outside [2, 2^20]")
    first, last = (float(x) for x in waveform_interval_s)
    if (not all(isfinite(x) for x in (phase_rad, phase_time_s, start_s, cadence_s, first, last,
                                      max_drift_phase_rad))
            or cadence_s <= 0 or first >= last or max_drift_phase_rad <= 0):
        raise ValueError("invalid time grid, phase or waveform interval")
    plus_amplitude, cross_amplitude = observed_polarization_amplitudes(binary)  # checks the frame
    f = binary.gw_frequency_hz
    if f*cadence_s >= .5:
        raise ValueError("signal frequency must be below Nyquist")
    drift = pi*max(abs(first-phase_time_s), abs(last-phase_time_s))**2*source_frequency_derivative_hz_s(
        chirp_mass_kg(binary.mass1_kg, binary.mass2_kg), f)
    if drift > max_drift_phase_rad:
        raise ValueError(f"frequency drift changes the phase by {drift:.3g} rad; shorten the segment")
    intervals = max(8, ceil((last-first)*f*STRAIN_SAMPLES_PER_PERIOD))
    if intervals >= MAX_SAMPLES:
        raise ValueError("the waveform interval needs more than 2^20 strain samples")

    k, u, v = propagation_frame(longitude_rad, latitude_rad)
    amplitude = np.array(rotate_polarization(plus_amplitude, -1j*cross_amplitude, -binary.polarization_rad))
    grid = np.linspace(first, last, intervals+1)
    phasor = np.exp(1j*(2*pi*f*(grid-phase_time_s)+phase_rad))[:, None]*amplitude
    strain = {"values": np.ascontiguousarray(phasor.real),
              "derivatives": np.ascontiguousarray((2j*pi*f*phasor).real),
              "start_s": first, "cadence_s": (last-first)/intervals}
    time = start_s+cadence_s*np.arange(samples)
    margin = 20*orbit.arm_m/C_M_S
    links, tdi = _kernels(backend, orbit.table(time[0]-margin, time[-1]+margin), strain, workers)
    frame = PolarizationFrame(u, v, k)
    y, x = links(time, frame), tdi(time, frame, generation)
    manifest = {
        "schema": SCHEMA, "qualification": "numerical fixture", "backend": backend,
        "source": {"family": "circular point-mass binary, leading quadrupole, constant frequency",
                   **asdict(binary)},
        "sky": {"longitude_rad": float(longitude_rad), "latitude_rad": float(latitude_rad),
                "propagation": k.tolist(), "u": u.tolist(), "v": v.tolist()},
        "phase_rad": float(phase_rad), "phase_time_s": float(phase_time_s),
        "phase_origin": "heliocentre", "orbit": orbit.provenance(),
        "channels": {"links": list(LINKS), "link_label": "sender then receiver",
                     "tdi": list(TDI_CHANNELS), "tdi_generation": generation},
        "observable": "fractional frequency, dimensionless",
        "calibration": "none; gravitational-wave signal only, without noise or clock terms",
        "sampling": {"start_s": float(start_s), "cadence_s": float(cadence_s), "samples": samples,
                     "waveform_interval_s": [first, last], "strain_cadence_s": strain["cadence_s"],
                     "valid_link_samples": y.valid.sum(axis=0).tolist(),
                     "valid_tdi_samples": x.valid.sum(axis=0).tolist()},
        "validity": {"neglected_drift_phase_rad": drift,
                     "maximum_drift_phase_rad": float(max_drift_phase_rad),
                     "neglected_response_terms": "order v/c, relativistic light time"},
        "constants_sha256": CATALOG_SHA256,
    }
    arrays = [np.array(a) for a in (time, y.values, y.valid, x.values, x.valid)]
    for a in arrays:
        a.setflags(write=False)
    return Projection(*arrays, manifest)
