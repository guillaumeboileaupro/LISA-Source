---
name: lisa-source-domain-development
description: Develop and qualify LISA-Source interfaces and domain functionality.
---

# Domain development

LISA adapters projecting detector-independent astrophysical models into instrument observations.

Read SPECIFICATIONS.md and ARCHITECTURE.md. Identify the interface and fixture affected by the task, implement the smallest complete change, test valid inputs and invalid boundaries, then document numerical or resource evidence when relevant. Run the repository checks in AGENTS.md.

## Domain workflow

Own LISA observation adapters of detector-independent signals, population catalogs and injection datasets. Use LISA-TDI for response and DWDs/EMRIs for physical source models.

Use the implementation checkpoint in TODO.md and its acceptance evidence in DEV_PLAN.md. Establish a minimal independent fixture, then implement the selected capability. For computational changes, measure precision, memory and runtime on representative inputs. Keep documentation and test status synchronized.
