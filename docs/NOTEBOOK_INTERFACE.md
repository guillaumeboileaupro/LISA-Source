# Notebook interface

This page lists the LISA-Source interfaces that scientific notebooks can use, the evidence available for them and what remains unqualified. Notebooks call these functions; they do not reimplement them.

## Installation

LISA-Source has no published release. Pin a full commit SHA and record it with the notebook output:

```bash
python -m pip install "lisa-source[native] @ git+https://github.com/guillaumeboileaupro/LISA-Source.git@<commit>"
```

Python 3.10 or later is required. `pyproject.toml` pins GW-Sources, LISA-TDI, GW-Core and GW-Constants to commits. The `native` extra builds the Rust response of LISA-TDI and needs a Rust toolchain. Without it, only `--backend reference` works; there is no silent fallback.

## Reproducible evidence

```bash
python -m lisa_source.projection_evidence results/lisa-source --seed 20270101
```

The command creates a new directory, prints the evidence and exits with status 1 if a check fails. It needs no network, no orbit file and about five seconds.

| File | Content |
| --- | --- |
| `projections.npz` | For each record (source and epoch): `time_s`; `links` and `links_valid` (record, sample, link); `tdi` and `tdi_valid` (record, sample, channel); `direct_tdi`, the independent result |
| `manifest.json` | For each record: source parameters with frames and units, sky position and polarization vectors, orbit model with parameters and SHA-256 identity, channels, TDI generation, sampling, valid samples and validity limits; schema `lisa-source/projection-set/1` |
| `evidence.json` | Configuration, seed, package versions, check values with limits, A, E and T amplitudes, file digests; schema `lisa-source/projection-evidence/1` |

| Check | Limit | Meaning |
| --- | --- | --- |
| Orbit position, arm, velocity | 1 cm, 1e-11, 1e-9 | The orbit equals a second form of the same model, its three arms are equal and constant, and its velocity is the derivative of its position |
| Links | 1e-6 relative | The links equal a separate evaluation of the analytic wave at the emission and reception events |
| TDI | 1e-6 relative | X, Y, Z equal an explicit sum over the second-generation paths with separate light times |
| Support mismatches | 0 | The valid samples are those whose events all lie inside the waveform interval |
| Backend | 1e-9 relative | Rust and Python responses agree |

The limit of 1e-6 covers the interpolation of the sampled strain (200 samples per period). Repeated runs in the same environment give identical files. Other library or CPU versions can change the last digits, so compare values with tolerances and digests only within one environment.

## Supported interfaces

| Interface | Input | Output |
| --- | --- | --- |
| `lisa_source.project_binary` | GW-Sources `CircularBinary` in the observer frame with luminosity distance, orbit, sky angles, phase and its reference time, time grid, waveform interval, TDI generation, backend | `Projection`: `time_s`, `links`, `links_valid`, `tdi`, `tdi_valid`, `manifest` |
| `lisa_source.CartwheelOrbit` | Arm and radius in m, period in s, two angles in rad | `state`, `table`, `identity`, `provenance` |
| `lisa_source.propagation_frame` | Ecliptic longitude and latitude in rad | Propagation vector k and polarization vectors u, v |

Conventions: links are ordered `12, 21, 13, 31, 23, 32`, sender then receiver. TDI channels are X, Y, Z of the second generation by default; `lisa_tdi.channel_basis.xyz_to_aet_matrix` gives A, E, T. Values are dimensionless fractional frequency. In the principal basis, h_plus = A_plus cos(2 pi f s + phase) and h_cross = A_cross sin(2 pi f s + phase) at the heliocentre, with s = t - `phase_time_s`. The polarization angle turns u towards v about k. Samples without waveform support are NaN and marked as invalid.

**Orbit provenance.** The constellation is an analytic model, first order in eccentricity, with constant equal arms. It is not an ESA mission orbit. Its time origin is a model origin, not a calendar date. The manifest records all parameters and an identity hash.

**Validity.** The model is one leading-order quadrupole harmonic with constant frequency. `project_binary` rejects a waveform interval if the neglected frequency drift changes the phase by more than 0.1 rad. Response terms of order v/c and relativistic light times are neglected.

## External comparison

`tests/test_external_response.py` compares the six links with [LISA GW Response](https://pypi.org/project/lisagwresponse/) 4.0.0 (BSD 3-Clause), a separate simulator. It covers 12 source and sky settings at two epochs and nine inclination and polarization cases. The limit is 1e-6 relative to the largest link value; the largest difference measured over 40 cases is 3.3e-8.

| Convention | LISA GW Response | LISA-Source |
| --- | --- | --- |
| Link label | Receiver, then emitter | Sender, then receiver |
| Polarization basis | (u', v') = (v, -u) | (u, v) |
| Initial phase | phi0 | -`phase_rad` |
| Polarization angle, sky angles | Same | Same |

Wrong signs of the phase, polarization angle or inclination, a sky error of 0.01 rad and a time error of 20 s are all detected. Both codes use the same analytic orbit and neglect terms of order v/c. To run the test, install the `external-test` extra.

## Source families

| Family | Status |
| --- | --- |
| Double white dwarfs and other slowly evolving circular binaries | Supported, one source at a time |
| Double-white-dwarf populations and Galactic foreground | Not supported here; DWDs gives counts and LISA-TDI has its own foreground study |
| EMRIs, including a population or stochastic background | Not supported; no waveform interface |
| Massive black-hole binaries | Not supported; no chirp, merger or ringdown |
| Stochastic backgrounds | Not supported here; see LISA-Cosmology |

## Qualification status and blockers

The evidence level is **numerical fixture**. The two binaries are illustrative parameter sets, not verification binaries, and the signals contain no noise. The independent result shares the orbit model and the leading-order response equation with LISA-TDI; the external comparison below does not use LISA-TDI. All content is generated under GPL-3.0-only; no external data are used.

| Open item | Consequence for notebooks |
| --- | --- |
| Mission orbit | The external comparison uses the same analytic orbit; no ESA orbit is tested |
| LS-03.1, LS-03.2, populations and foreground | No DWD or EMRI catalogue adapter |
| LS-04.1, injections | No noise and no overlapping sources; truth and noise are not combined |
| Native production gate | The response is native; the composition in this package is Python |
