# LISA-Source - Backlog

- [ ] **LS-01 - Specify source and detector projection interfaces**: Define source parameter identifiers, polarization, reference frames, time and frequency axes and instrument channels.
- [ ] **LS-02 - Develop LISA response adapters**: Compose qualified detector-independent waveform models with LISA response and TDI observables using documented assumptions.
- [ ] **LS-03 - Integrate source populations**: Provide optional DWD and EMRI adapters and catalogue interfaces with explicitly versioned schemas.
- [ ] **LS-04 - Build simulated injection workflows**: Generate reproducible source and noise configurations with independent realizations and traceable model parameters.
- [ ] **LS-05 - Qualify source observations**: Test response limits, waveform alignment, channel consistency, units and reference numerical comparisons.
- [ ] **LS-06 - Provide user-facing workflows**: Deliver independent CLI, Python API and notebook examples with small authorized synthetic datasets.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [x] **LS-02.1 - Project source waveforms with orbital response**: Validate time origin, frame, polarization and channel conventions on single-source fixtures; compare with an identified independent response.
- **LS-02.1**: One monochromatic binary is projected into links and TDI-2 channels on an analytic equal-arm orbit. The six links agree with LISA GW Response 4.0.0 within 1e-6; the TDI channels agree with a separate sum over paths. A mission orbit remains open. See [notebook interface](docs/NOTEBOOK_INTERFACE.md).
- [ ] **LS-03.1 - Connect DWD and EMRI catalogue adapters**: Validate required fields, rates versus counts, weights, units and model identifiers; keep dependency extras optional.
- [ ] **LS-03.2 - Develop time-dependent foreground projection**: Construct segment-dependent Galactic foreground observations with explicit source directions and orbit configuration; compare averaged and segmented spectra.
- [ ] **LS-04.1 - Develop controlled overlapping-source injections**: Keep truth, noise and estimated outputs separate; generate deterministic single-source, two-source and population fixtures.

## Observation and spectral qualification checkpoints

- [ ] First project a single independently validated waveform into explicitly calibrated fractional-frequency links, then XYZ/AET with a named TDI generation. Compare an independent response for fixed sky, polarization and time origin.
- [ ] Add independent short DWD/EMRI injections and no-injection controls only after noise/response qualification; compare component truth and summed samples.

## Next integrated scientific milestones (2026-12-29)

- [ ] **LS-02.2**: Connect a detector-independent complex harmonic to the LISA-TDI finite-arm plane-wave API using explicit propagation sign, phase origin and polarization basis. Compare emitted and projected phase, TDI-1/TDI-2 sample support, and independent reference after frame/label conversion.
- [ ] **LS-03.3 / LS-04.2**: Once broadband response is qualified, project separately generated DWD and EMRI components into a common valid time grid, preserve independent noise seeds and GW-Core provenance, verify sample and complex CSD closure, then compute segmented population spectra without assuming stationary detector response.

## Native-first architecture correction

- [ ] **Native production gate**: Consume native GW-Sources/DWDs/EMRIs model contracts; implement detector-side source scheduling and projections in Rust without duplicating TDI response or population models. Record owned native API, shared data schema, independent scientific parity, Linux build, parallel CPU and bounded-memory measurements. Qualify CUDA/ROCm and distributed execution by workload; do not close this gate on documentation or Python-only tests.
- [ ] **Constants and configuration gate**: Audit all physical literals and consume versioned GW-Constants where applicable; retain explicit configuration, reference fixtures and historical parameter sets; test unit and binary64 parity.
