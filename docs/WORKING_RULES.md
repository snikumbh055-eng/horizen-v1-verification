
# HORIZEN V1 — Working Rules

**Document ID:** HZN-WR-001  
**Version:** 1.0  
**Status:** Active  
**Repository:** snikumbh055-eng/horizen-v1-verification  
**Parent Work Package:** HZN-TECH-002-VP

---

## 1. Project Boundary

HORIZEN V1 is the Native Teacher Model project.

This repository is exclusively an independent verification workspace. It is not the Native Model source repository.

**Core Rule: Verification Code ≠ Native Model Code**

- Only verification utilities, controlled experiments, test automation, specifications and technical evidence are permitted here.
- Native Model implementation and production training code must remain separate.
- Do not mix HORIZEN with GTOS or the B2B Cross-Border Marketplace.
- Verification completion does not automatically authorize Native Model architecture approval, coding or training.

## 2. Codespaces Compute and Cost Control

**Core Rule: No unnecessary Compute Usage — Stop Codespace after work.**

- Explicitly select Stop codespace from the GitHub Codespaces dashboard after finishing work.
- Closing the browser or editor does not reliably stop a Codespace.
- Save all required changes before stopping.
- Start Codespaces only when work is ready.
- Maintain the approved machine configuration: 2 cores, 8 GB RAM, 32 GB storage.
- Do not upgrade machine resources without explicit user approval.
- Do not use paid GPU, cloud compute or paid services without explicit user approval.
- Check GitHub Billing and Codespaces usage periodically.
- A displayed $0 usage is a current usage snapshot, not a guarantee of zero future charges.
- Stopping a Codespace stops its active compute usage. Stored Codespace data may still consume storage quota.
- Current observed settings at setup: 30-minute idle timeout and 30-day retention period. Recheck if settings change.

## 3. Verification and Evidence Rules

Never mark a test PASS without actual execution and recorded evidence.

Use these status definitions:

- PASS — Test executed and all acceptance criteria met.
- FAIL — Test executed but one or more criteria failed.
- BLOCKED — Execution prevented by missing resources, dependencies or permissions.
- NOT RUN — Test has not been executed.
- PARTIAL — Only some test criteria have been completed.

Every test record should include:

- Test ID and objective.
- Environment and dependency versions.
- Input configuration.
- Expected result.
- Actual result.
- Numerical error, where relevant.
- Test status.
- Evidence location.
- Defect and retest reference, where applicable.

Analytical calculations, prototype results, GPU benchmarks and external reviews must be reported separately.

## 4. Verification Scope

HZN-TECH-002 verification includes:

- VP-01: Parameter Arithmetic Verification.
- VP-02: Tensor Shape Validation.
- VP-03: GQA and RoPE.
- VP-04: RMSNorm and SwiGLU Numerical Stability.
- VP-05: Attention and KV Cache Equivalence.
- VP-06: Framework and Kernel Compatibility.
- VP-07: Integrated Verification.

Candidate A, B and C remain under technical verification. They are not approved Native Model architecture decisions.

## 5. Security and Repository Practices

- Never commit passwords, API keys, access tokens, private keys or credentials.
- Do not upload sensitive personal or billing information.
- Review files before committing.
- Keep dependencies limited to verified requirements.
- Do not execute unreviewed scripts from unknown sources.
- Keep the repository independent from the future Native Model source repository.

## 6. Work Package and Change Control

- Work on one coherent Work Package at a time.
- Preserve existing work and evidence.
- Do not repeat completed work without a documented reason.
- Record the reason and supporting evidence for significant changes.
- Document risks and old-versus-new comparisons before changing baselined specifications.
- Maintain clear checkpoints, blockers and next actions.
- HZN-TECH-002 remains OPEN until all acceptance criteria are met and closure is separately authorized.

## 7. Environment Management

- Keep the Verification Environment isolated.
- Use reproducible Python environments.
- Record Python and dependency versions.
- Run verification prototypes only inside the approved workspace.
- Do not assume a dependency or hardware capability is available until it has been checked.
- No Native Model implementation or training is authorized by this document.

---

**HORIZEN V1 — Evidence First. Independent Verification. Controlled Development.**
