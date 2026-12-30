HORIZEN V1 — Independent Verification Workspace

Repository: "horizen-v1-verification"
Project: HORIZEN V1 — Native Teacher Model
Work Package: HZN-TECH-002-VP
Status: Verification Environment Setup

1. Purpose

This repository provides an independent workspace for verifying the technical specifications and mathematical foundations of HORIZEN V1.

It is maintained separately from the future Native Model source repository.

2. Core Separation Principle

Verification Code ≠ Native Model Code

This repository is exclusively intended for verification utilities, controlled experiments, test automation, and technical evidence.

It is not the Native Model implementation repository.

3. Verification Scope

The planned verification work includes:

- VP-01: Parameter Arithmetic Verification
- VP-02: Tensor Shape Validation
- VP-03: Grouped Query Attention (GQA) and RoPE
- VP-04: RMSNorm and SwiGLU Numerical Stability
- VP-05: Attention and KV Cache Equivalence
- VP-06: Framework and Kernel Compatibility
- VP-07: Integrated Verification

4. Candidate Configurations

The verification process will examine three proposed Transformer configurations:

- Candidate A
- Candidate B
- Candidate C

These candidates are under technical verification and are not approved Native Model architecture decisions.

5. Repository Structure

Planned structure:

horizen-v1-verification/
│
├── README.md
├── .gitignore
├── docs/
│   ├── verification-plan/
│   ├── specifications/
│   └── reports/
│
├── verification/
│   ├── parameter_calculator/
│   ├── tensor_validator/
│   ├── numerical_tests/
│   ├── attention_tests/
│   └── compatibility_tests/
│
├── tests/
├── evidence/
└── scripts/

6. Verification Rules

- No PASS status without actual test evidence.
- Every test must record its configuration and results.
- Defects must be documented and retested.
- Verification prototypes must remain independent of Native Model source code.
- No paid GPU or cloud resources without explicit authorization.
- No secrets, credentials, or sensitive information in this public repository.

7. Verification Status

Area| Current Status
Repository Creation| PASS
Verification Environment| NOT STARTED
Parameter Calculator| NOT STARTED
Tensor Validator| NOT STARTED
Numerical Test Utilities| NOT STARTED
Candidate A/B/C Testing| NOT STARTED
Integrated Verification| NOT STARTED

8. Important Project Boundary

HZN-TECH-002 remains OPEN.

Verification completion does not automatically authorize Native Model architecture approval, Native Model coding, or production training.

All such decisions require separate review and explicit authorization.

---

HORIZEN V1 — Independent Verification Workspace
Evidence First. Independent Verification. Controlled Development.
