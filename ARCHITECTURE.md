# LISA-Source - Architecture

## Responsibilities

LISA adapters projecting detector-independent astrophysical models into instrument observations.

LISA source and population adapters, detector-projected waveforms, injection datasets and reproducible source-observation manifests.

## Component boundary

Own LISA observation adapters of detector-independent signals, population catalogs and injection datasets. Use LISA-TDI for response and DWDs/EMRIs for physical source models.

The implementation owns domain interfaces and scientific validation. Data formats may vary by workload but shared schema versions, units, axes and provenance remain explicit. Native implementations use stable data interfaces and are independently validated. Release dependencies are versioned only when compatible artifacts exist; the initial integration contracts do not imply that dependencies have already been released.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Planned required integration dependency |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Planned required integration dependency |
| [DWDs](https://github.com/guillaumeboileaupro/DWDs) | Optional adapter or integration |
| [EMRIs](https://github.com/guillaumeboileaupro/EMRIs) | Optional adapter or integration |
| [CATpyLISA](https://github.com/guillaumeboileaupro/CATpyLISA) | Optional adapter or integration |
| [LISA-Noise](https://github.com/guillaumeboileaupro/LISA-Noise) | Optional adapter or integration |

```mermaid
flowchart TD
  USER[User workflow] --> API[Public interface]
  API --> IMPL[LISA-Source implementation]
  IMPL --> OUT[LISA-Source results and diagnostics]
  IMPL --> DEP0[GW-Core]
  IMPL --> DEP1[GW-Sources]
  IMPL --> DEP2[LISA-TDI]
  IMPL -. optional .-> OPT0[DWDs]
  IMPL -. optional .-> OPT1[EMRIs]
  IMPL -. optional .-> OPT2[CATpyLISA]
  IMPL -. optional .-> OPT3[LISA-Noise]
```

## Execution

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Consume native GW-Sources/DWDs/EMRIs model contracts; implement detector-side source scheduling and projections in Rust without duplicating TDI response or population models.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.


## Shared physical constants

Consume [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) at a pinned compatible catalog version when physical or detector reference values are needed. Do not introduce local duplicates. Keep explicit model parameters, actual orbits, and historical reproduction fixtures distinct from the universal catalog.
