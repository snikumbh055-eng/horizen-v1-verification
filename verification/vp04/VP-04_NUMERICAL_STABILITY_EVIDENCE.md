# HORIZEN V1 — VP-04 Numerical Stability Evidence

- Document ID: HZN-TECH-002-VP-EV-004
- Version: 0.1
- Parent: HZN-TECH-002-VP
- Test Group: VP-04
- Status: PASS — CPU Prototype Scope Only

## 1. Objective

Verify RMSNorm and SwiGLU numerical behavior using an
independent PyTorch verification prototype.

The tests cover forward outputs, finite gradients,
independent reference comparisons and BF16 numerical error.

This prototype is separate from Native Model source code.

## 2. Environment

- Workspace: horizen-v1-verification
- Python: 3.12.3
- PyTorch: 2.16.0+cpu
- NumPy: 2.6.0
- Device: CPU
- CUDA: Unavailable
- BF16 CPU operations: Executed successfully

## 3. RMSNorm Tests

Test cases:
- Zero input
- Small input
- Large input
- Mixed input
- Epsilon comparison: 1e-6 and 1e-5
- Independent FP32 reference comparison
- Learnable scale parameter gradient
- Numerical gradient check

Observed result:
- Core RMSNorm tests: PASS
- Independent gradient audit: PASS

## 4. SwiGLU Tests

Test cases:
- Positive input
- Negative input
- Near-zero input
- Mixed input
- Independent FP32 reference comparison
- Input gradient
- Gate weight gradient
- Up weight gradient
- Down weight gradient
- Numerical gradient check

Observed result:
- Core SwiGLU tests: PASS
- Independent gradient audit: PASS

## 5. BF16 Numerical Error Audit

Acceptance screening thresholds:
- Maximum absolute error <= 0.03
- Relative L2 error <= 0.03

| Test | Maximum Absolute Error | RMSE | Relative L2 Error | Result |
|---|---:|---:|---:|---|
| RN-BF16-VS-FP32 | 8.42416286e-03 | 2.16573454e-03 | 2.16574688e-03 | PASS |
| RN-BF16-COMPUTE-ERROR | 7.72476196e-03 | 1.67704513e-03 | 1.67705468e-03 | PASS |
| SW-BF16-VS-FP32 | 1.37142837e-04 | 3.04367295e-05 | 4.57346253e-05 | PASS |
| SW-BF16-COMPUTE-ERROR | 6.07185066e-05 | 1.72983000e-05 | 2.60025030e-05 | PASS |

BF16 audit summary:
- PASS: 4
- FAIL: 0

All four comparisons met the defined screening thresholds.

## 6. Evidence Summary

Observed test-suite results:

- Main RMSNorm/SwiGLU validation script: 22 PASS.
  This includes gradient and BF16 comparison checks.
- Independent gradient audit: 3 PASS.
- Standalone BF16 numerical error audit: 4 PASS.

Some test objectives overlap across these suites.
The counts must not be interpreted as 29 unique test cases.

These results are limited to the documented CPU prototype scope.

## 7. Limitations

This evidence does not establish:

- Full Transformer runtime correctness.
- Full attention correctness.
- Complete model integration.
- Numerical stability during long training runs.
- Stability across all sequence lengths and distributions.
- CUDA or GPU kernel compatibility.
- Multi-GPU or distributed training compatibility.
- Full 7B model training feasibility.
- Final architecture approval.

The tests use small synthetic tensors on CPU.

The BF16 thresholds are initial screening thresholds,
not final production or training acceptance criteria.

## 8. Final Assessment

VP-04 RMSNorm and SwiGLU Numerical Stability Verification:
PASS — within the tested CPU prototype scope.

Architecture approval and Native Model coding authorization
remain separate and blocked.

This report records observed prototype evidence only.
