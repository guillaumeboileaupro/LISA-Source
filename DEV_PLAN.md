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

## Implementation sequence and acceptance

Own LISA observation adapters of detector-independent signals, population catalogs and injection datasets. Use LISA-TDI for response and DWDs/EMRIs for physical source models.

Start with contracts and independently runnable synthetic fixtures. Implement model families in isolation; integrate only compatible interfaces. Run scientific reference comparisons separately from software checks.

| Checkpoint | Parent | Work | Acceptance evidence |
| --- | --- | --- | --- |
| LS-02.1 | LS-02 | Project source waveforms with orbital response | Validate time origin, frame, polarization and channel conventions on single-source fixtures; compare with an identified independent response. |
| LS-03.1 | LS-03 | Connect DWD and EMRI catalogue adapters | Validate required fields, rates versus counts, weights, units and model identifiers; keep dependency extras optional. |
| LS-03.2 | LS-03 | Develop time-dependent foreground projection | Construct segment-dependent Galactic foreground observations with explicit source directions and orbit configuration; compare averaged and segmented spectra. |
| LS-04.1 | LS-04 | Develop controlled overlapping-source injections | Keep truth, noise and estimated outputs separate; generate deterministic single-source, two-source and population fixtures. |

Record the exact test command, input/model versions, expected quantities and tolerance rationale in the validation documentation. Mark a checkpoint complete only when its required evidence exists.

## Native production gate

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Consume native GW-Sources/DWDs/EMRIs model contracts; implement detector-side source scheduling and projections in Rust without duplicating TDI response or population models.

1. Inventory validated reference kernels and boundary contracts.
2. Implement independent Rust production libraries and C++ scientific/GPU kernels by demonstrated need; expose safe PyO3/pybind11 adapters.
3. Compare against Python/reference physics using versioned constants, data, seeds and tolerances.
4. Measure parallel scaling, memory, deterministic CPU behavior and supported GPU/HPC execution through GW-Compute; preserve Linux-only qualification.

Python-only implementation is not production completion.
