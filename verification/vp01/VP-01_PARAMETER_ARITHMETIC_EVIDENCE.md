# HORIZEN V1 — VP-01 Parameter Arithmetic Evidence

- Document ID: HZN-TECH-002-VP-EV-001
- Version: 0.1
- Date: 2026-12-31
- Parent: HZN-TECH-002-VP
- Test Group: VP-01
- Status: PASS

## 1. Objective

Independently verify the analytical parameter counts
for Transformer Candidates A, B and C using Python.

## 2. Verification Environment

- Workspace: horizon-v1-verification
- Python Version: 3.14.2
- Operating Environment: GitHub Codespaces
- Source:
  verification/vp01/parameter_calculator.py

## 3. Mathematical Assumptions

- No linear biases.
- Tied input/output embeddings.
- Two RMSNorm vectors per Transformer layer.
- One final RMSNorm vector.
- Cognitive component parameters excluded.

## 4. Parameter Formulas

Attention:

P_attention = 2*d^2 + 2*d*H_kv*d_head

Feed-forward:

P_ffn = 3*d*d_ff

Normalization:

P_norm = 2*d

Total:

P_total = L*(P_attention + P_ffn + P_norm)
          + V*d + d

## 5. Verification Results

| Component | Candidate A | Candidate B | Candidate C |
|---|---:|---:|---:|
| Attention/layer | 41,943,040 | 25,165,824 | 32,112,640 |
| FFN/layer | 169,869,312 | 75,497,472 | 143,130,624 |
| Norm/layer | 8,192 | 6,144 | 7,168 |
| Layer total | 211,820,544 | 100,669,440 | 175,250,432 |
| Embeddings | 196,608,000 | 147,456,000 | 172,032,000 |
| Final norm | 4,096 | 3,072 | 3,584 |
| Calculated total | 6,974,869,504 | 2,563,525,632 | 7,182,052,864 |
| Expected total | 6,974,869,504 | 2,563,525,632 | 7,182,052,864 |
| Result | PASS | PASS | PASS |

## 6. Execution Commands

Syntax compilation:

python -m py_compile verification/vp01/parameter_calculator.py

Runtime verification:

python verification/vp01/parameter_calculator.py

Repeat verification without generating bytecode:

python -B verification/vp01/parameter_calculator.py

Observed final result:

VP-01 PARAMETER ARITHMETIC: PASS

All three calculated totals matched their expected values.

## 7. Evidence Limitations

This evidence establishes parameter arithmetic
under the assumptions listed in this document.

It does not establish:

- Transformer runtime correctness.
- Tensor or kernel correctness.
- Training feasibility.
- GPU performance.
- Final architecture approval.

## 8. Final Assessment

VP-01 Parameter Arithmetic: PASS.

Architecture approval and Native Model coding
authorization remain separate and blocked.

This report records the observed verification result.
