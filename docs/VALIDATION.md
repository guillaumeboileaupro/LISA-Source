# Validation

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- LS-01: Define source parameter identifiers, polarization, reference frames, time and frequency axes and instrument channels.
- LS-02: Compose qualified detector-independent waveform models with LISA response and TDI observables using documented assumptions.
- LS-03: Provide optional DWD and EMRI adapters and catalogue interfaces with explicitly versioned schemas.
- LS-04: Generate reproducible source and noise configurations with independent realizations and traceable model parameters.
- LS-05: Test response limits, waveform alignment, channel consistency, units and reference numerical comparisons.
- LS-06: Deliver independent CLI, Python API and notebook examples with small authorized synthetic datasets.

Scientific results and performance targets are not established by documentation or contract tests alone.
