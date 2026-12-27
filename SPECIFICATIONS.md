# LISA-Source - Requirements

## Purpose

LISA adapters projecting detector-independent astrophysical models into instrument observations.

## Deliverables

LISA source and population adapters, detector-projected waveforms, injection datasets and reproducible source-observation manifests.

## Functional requirements

### LS-01 - Specify source and detector projection interfaces

Define source parameter identifiers, polarization, reference frames, time and frequency axes and instrument channels.

### LS-02 - Develop LISA response adapters

Compose qualified detector-independent waveform models with LISA response and TDI observables using documented assumptions.

### LS-03 - Integrate source populations

Provide optional DWD and EMRI adapters and catalogue interfaces with explicitly versioned schemas.

### LS-04 - Build simulated injection workflows

Generate reproducible source and noise configurations with independent realizations and traceable model parameters.

### LS-05 - Qualify source observations

Test response limits, waveform alignment, channel consistency, units and reference numerical comparisons.

### LS-06 - Provide user-facing workflows

Deliver independent CLI, Python API and notebook examples with small authorized synthetic datasets.

## Quality requirements

- Inputs, units, conventions and supported parameter domains are documented.
- Invalid inputs fail explicitly rather than producing ambiguous results.
- Public interfaces, configuration schemas and release compatibility are tested.
- Numerical claims require reproducible reference calculations and documented tolerances.
- Performance evidence includes elapsed time, memory use, data size and numerical agreement.
- Linux releases include installation and direct-use examples.

## Operational acceptance

The [implementation sequence](DEV_PLAN.md#implementation-sequence-and-acceptance) defines concrete, independently testable checkpoints for the functional requirements. The [backlog](TODO.md#implementation-checkpoints) tracks the corresponding implementation status.
