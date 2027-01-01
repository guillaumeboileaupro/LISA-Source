# Dependency contracts

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Required, pinned to a commit in `pyproject.toml` |
| [GW-Sources](https://github.com/guillaumeboileaupro/GW-Sources) | Required, pinned to a commit in `pyproject.toml` |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Required, pinned to a commit in `pyproject.toml` |
| [DWDs](https://github.com/guillaumeboileaupro/DWDs) | Optional adapter or integration |
| [EMRIs](https://github.com/guillaumeboileaupro/EMRIs) | Optional adapter or integration |
| [CATpyLISA](https://github.com/guillaumeboileaupro/CATpyLISA) | Optional adapter or integration |
| [LISA-Noise](https://github.com/guillaumeboileaupro/LISA-Noise) | Optional adapter or integration |

Each integration records the compatible release and shared schema version in its manifest. Package dependency constraints are added only after the referenced artifacts and their interfaces are available. Optional GPU, scheduler, model and framework adapters do not prevent basic independent installation.
