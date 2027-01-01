# LISA-Source

LISA adapters projecting detector-independent astrophysical models into instrument observations.

## Scope

LISA source and population adapters, detector-projected waveforms, injection datasets and reproducible source-observation manifests.

## Development status

`lisa_source.project_binary` projects one monochromatic circular binary into the six links and the X, Y, Z channels on an analytic orbit, with validity masks and a manifest. It is a numerical fixture. Chirping waveforms, populations, mission orbits and physical validation are planned.

## Technology

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Consume native GW-Sources/DWDs/EMRIs model contracts; implement detector-side source scheduling and projections in Rust without duplicating TDI response or population models.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Required, pinned to a commit in `pyproject.toml` |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Required, pinned to a commit in `pyproject.toml` |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Required, pinned to a commit in `pyproject.toml` |
| [DWDs](https://github.com/guillaumeboileaupro/DWDs) | Optional adapter or integration |
| [EMRIs](https://github.com/guillaumeboileaupro/EMRIs) | Optional adapter or integration |
| [CATpyLISA](https://github.com/guillaumeboileaupro/CATpyLISA) | Optional adapter or integration |
| [LISA-Noise](https://github.com/guillaumeboileaupro/LISA-Noise) | Optional adapter or integration |

## Development

```bash
python3 scripts/check_specification.py
python -m pip install -e ".[native]"
python -m unittest discover -s tests -v
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)
- [Notebook interface](docs/NOTEBOOK_INTERFACE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).
