# HORIZEN V1 — VP-02 Tensor Shape Validation Evidence

- Document ID: HZN-TECH-002-VP-EV-002
- Version: 0.1
- Date: 2026-12-31
- Parent: HZN-TECH-002-VP
- Test Group: VP-02
- Status: PASS

## 1. Objective

Verify tensor dimensions for Transformer Candidates A, B and C using an independent PyTorch verification prototype.

## 2. Verification Environment

- Workspace: horizen-v1-verification
- Python: 3.12.3
- PyTorch: 2.16.0+cpu
- NumPy: 2.6.0
- Device: CPU
- CUDA: Unavailable

## 3. Test Configuration

- Batch size: 2
- Sequence length: 16
- Head dimension: 128

## 4. Candidate Configuration

| Candidate | Hidden | Q Heads | KV Heads | Head Dim | FFN |
|---|---:|---:|---:|---:|---:|
| A | 4096 | 32 | 8 | 128 | 13824 |
| B | 3072 | 24 | 8 | 128 | 8192 |
| C | 3584 | 28 | 7 | 128 | 13312 |

## 5. GQA Verification

| Candidate | Q Heads | KV Heads | Group Size | Result |
|---|---:|---:|---:|---|
| A | 32 | 8 | 4 | PASS |
| B | 24 | 8 | 3 | PASS |
| C | 28 | 7 | 4 | PASS |

## 6. Tensor Shape Results

The following tensors were checked:

- Input
- Query
- Key
- Value
- Expanded Key
- Expanded Value
- Attention Output
- FFN Gate
- FFN Up
- FFN Down

All observed tensor shapes matched the expected dimensions for all three candidates.

## 7. Execution Commands

Syntax compilation:

    ~/.venvs/horizen-vp02/bin/python -m py_compile verification/vp02/tensor_shape_validation.py

Runtime verification:

    ~/.venvs/horizen-vp02/bin/python verification/vp02/tensor_shape_validation.py

## 8. Observed Results

- Candidate A: PASS
- Candidate B: PASS
- Candidate C: PASS

Overall result:

VP-02 TENSOR SHAPE VALIDATION: PASS

## 9. Evidence Limitations

This test establishes tensor shape consistency for the tested synthetic configurations.

It does not establish:

- Full Transformer runtime correctness.
- Attention mathematical correctness.
- RoPE correctness.
- Numerical stability.
- GPU kernel compatibility.
- Training feasibility.
- Final architecture approval.

## 10. Final Assessment

VP-02 Tensor Shape Validation: PASS.

Architecture approval and Native Model coding authorization remain separate and blocked.

This report records the observed verification result.
