# HORIZEN V1 — VP-07 Evidence Register

- Document ID: HZN-TECH-002-VP-EV-007
- Version: 1.0
- Generated UTC: 2027-01-01T05:11:04.419298+00:00
- Overall Audit Status: PASS_WITH_BLOCKERS

## VP-01 to VP-06 Report Register

| Package | Report Path | Document ID | Recorded Status |
| --- | --- | --- | --- |
| VP-01 | verification/vp01/VP-01_PARAMETER_ARITHMETIC_EVIDENCE.md | HZN-TECH-002-VP-EV-001 | PASS |
| VP-02 | verification/vp02/VP-02_TENSOR_SHAPE_EVIDENCE.md | HZN-TECH-002-VP-EV-002 | PASS |
| VP-03 | verification/vp03/VP-03_GQA_ROPE_EVIDENCE.md | HZN-TECH-002-VP-EV-003 | PASS |
| VP-04 | verification/vp04/VP-04_NUMERICAL_STABILITY_EVIDENCE.md | HZN-TECH-002-VP-EV-004 | PASS — CPU Prototype Scope Only |
| VP-05 | verification/vp05/VP-05_ATTENTION_KV_CACHE_EVIDENCE.md | HZN-TECH-002-VP-EV-005 | PASS — CPU Synthetic Prototype Scope Only |
| VP-06 | verification/vp06/VP-06_EVIDENCE_REPORT.md | HZN-TECH-002-VP-EV-006 | PASS |

## Source Traceability Register

| Package | Source Path | Present | AST Syntax | SHA-256 |
| --- | --- | --- | --- | --- |
| VP-01 | verification/vp01/parameter_calculator.py | True | PASS | 182d83e9754b17b806d1058cc22cd06cfebcbee401988182e7d959629165298b |
| VP-02 | verification/vp02/tensor_shape_validation.py | True | PASS | 54cc792839c3e1c3c1c26a995e8a7222b88c1c3a8577efbe3268b40ddb889ddf |
| VP-03 | verification/vp03/gqa_rope_validation.py | True | PASS | 6aa9bfaef21a7b9ceaae4116b504c079908b95a39da87cd97b997f7bc12caf63 |
| VP-04 | verification/vp04/rmsnorm_swiglu_validation.py | True | PASS | 9a671167bc042f10a37fb902326e4d9c8429f070a25806ea179aaa3556754c8d |
| VP-04 | verification/vp04/gradient_audit.py | True | PASS | b0cf3c627bbf28288816d7f90368b903330b297c48696c5ce54760518b6c12fd |
| VP-04 | verification/vp04/bf16_error_audit.py | True | PASS | c79db2405651ea0714946d90620554e65bbebc363909ad39af39c3125cc397c6 |
| VP-06 | verification/vp06/vp06_framework_kernel_audit.py | True | PASS | 62ff3d0574aa1acad57e248bb5d0b9faffb28d010b21d814dbef5d085699af30 |

AST syntax parsing does not execute source files and does not independently reproduce their historical runtime results.
