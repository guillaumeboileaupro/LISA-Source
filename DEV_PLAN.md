# LISA-Source - Development plan

## 1. LS-01 - Specify source and detector projection interfaces

Define source parameter identifiers, polarization, reference frames, time and frequency axes and instrument channels.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 2. LS-02 - Develop LISA response adapters

Compose qualified detector-independent waveform models with LISA response and TDI observables using documented assumptions.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 3. LS-03 - Integrate source populations

Provide optional DWD and EMRI adapters and catalogue interfaces with explicitly versioned schemas.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 4. LS-04 - Build simulated injection workflows

Generate reproducible source and noise configurations with independent realizations and traceable model parameters.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 5. LS-05 - Qualify source observations

Test response limits, waveform alignment, channel consistency, units and reference numerical comparisons.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 6. LS-06 - Provide user-facing workflows

Deliver independent CLI, Python API and notebook examples with small authorized synthetic datasets.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## Release sequence

1. Qualify the initial interface and independent synthetic fixtures.
2. Implement the domain-specific functionality and compare against documented references.
3. Integrate compatible dependency releases with contract tests.
4. Qualify Linux distribution artifacts and document limitations.
