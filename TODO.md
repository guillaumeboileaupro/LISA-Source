# LISA-Source - Backlog

- [ ] **LS-01 - Specify source and detector projection interfaces**: Define source parameter identifiers, polarization, reference frames, time and frequency axes and instrument channels.
- [ ] **LS-02 - Develop LISA response adapters**: Compose qualified detector-independent waveform models with LISA response and TDI observables using documented assumptions.
- [ ] **LS-03 - Integrate source populations**: Provide optional DWD and EMRI adapters and catalogue interfaces with explicitly versioned schemas.
- [ ] **LS-04 - Build simulated injection workflows**: Generate reproducible source and noise configurations with independent realizations and traceable model parameters.
- [ ] **LS-05 - Qualify source observations**: Test response limits, waveform alignment, channel consistency, units and reference numerical comparisons.
- [ ] **LS-06 - Provide user-facing workflows**: Deliver independent CLI, Python API and notebook examples with small authorized synthetic datasets.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [ ] **LS-02.1 - Project source waveforms with orbital response**: Validate time origin, frame, polarization and channel conventions on single-source fixtures; compare with an identified independent response.
- [ ] **LS-03.1 - Connect DWD and EMRI catalogue adapters**: Validate required fields, rates versus counts, weights, units and model identifiers; keep dependency extras optional.
- [ ] **LS-03.2 - Develop time-dependent foreground projection**: Construct segment-dependent Galactic foreground observations with explicit source directions and orbit configuration; compare averaged and segmented spectra.
- [ ] **LS-04.1 - Develop controlled overlapping-source injections**: Keep truth, noise and estimated outputs separate; generate deterministic single-source, two-source and population fixtures.

## Observation and spectral qualification checkpoints

- [ ] First project a single independently validated waveform into explicitly calibrated fractional-frequency links, then XYZ/AET with a named TDI generation. Compare an independent response for fixed sky, polarization and time origin.
- [ ] Add independent short DWD/EMRI injections and no-injection controls only after noise/response qualification; compare component truth and summed samples.
