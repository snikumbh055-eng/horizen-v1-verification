# HORIZEN V1 — VP-05 Attention and KV Cache Verification Evidence

- Document ID: HZN-TECH-002-VP-EV-005
- Version: 0.1
- Date: 2026-12-31
- Parent: HZN-TECH-002-VP
- Test Group: VP-05
- Status: PASS — CPU Synthetic Prototype Scope Only
- Workspace: horizen-v1-verification

## 1. Objective

Verify selected attention and KV cache mathematical behaviors
using independent PyTorch CPU reference prototypes.

The verification covers:
- Scaled Dot-Product Attention (SDPA) execution.
- Manual causal attention versus PyTorch SDPA.
- Full-sequence versus incremental KV cache equivalence.
- GQA expansion and incremental cache equivalence.
- KV cache append and preservation integrity.
- Causal masking and future-information isolation.
- Multiple sequence lengths.
- Chunked prefill and explicit causal masks.
- RoPE position handling with chunked KV cache.

This verification workspace is separate from Native Model source code.

## 2. Verification Environment

- Python: 3.12.3
- PyTorch: 2.16.0+cpu
- Device: CPU
- CUDA Available: False
- CPU Threads: 1
- SDPA API Available: True
- Numerical dtype for attention prototypes: FP32
- Numerical comparison tolerance: atol=1e-5, rtol=1e-5

No new dependency was installed for these tests.

## 3. Environment and SDPA Checks

| Test ID | Description | Observed Result |
|---|---|---|
| VP05-ENV-01 | Python/PyTorch/CPU environment | PASS |
| VP05-ENV-02 | SDPA API availability | PASS |
| VP05-ENV-03 | SDPA CPU execution and finite output | PASS |

SDPA smoke-test output shape:
(1, 4, 8, 16)

The output was finite and executed on CPU.

## 4. Manual Attention Equivalence

Test ID: VP05-ATTN-01

Compared an independently calculated manual causal attention
reference against PyTorch scaled_dot_product_attention.

Configuration:
- Batch: 2
- Query heads: 4
- Sequence length: 16
- Head dimension: 32
- Dtype: FP32
- Tolerance: atol=1e-5, rtol=1e-5

Observed results:
- Maximum Absolute Error: approximately 3.5763e-07
- RMSE: approximately 5.4536e-08
- Relative L2 Error: approximately 1.0205e-07
- Output shape: (2, 4, 16, 32)

Result: PASS

## 5. Incremental KV Cache Equivalence

Test ID: VP05-KVC-01

Compared full-sequence causal attention against token-by-token
incremental attention using a growing KV cache.

Configuration:
- Batch: 2
- Query heads: 4
- Sequence length: 16
- Head dimension: 32
- Dtype: FP32

Observed results:
- Maximum Absolute Error: approximately 5.3644e-07
- RMSE: approximately 7.5946e-08
- Relative L2 Error: approximately 1.4211e-07
- Full and incremental output shapes: (2, 4, 16, 32)
- Final KV cache length: 16

Result: PASS

## 6. GQA KV Cache Equivalence

Test ID: VP05-GQA-01

Compared explicit GQA head expansion in full attention against
incremental KV cache attention for the three candidate head ratios.

| Candidate | Query Heads | KV Heads | Group Size | Result |
|---|---:|---:|---:|---|
| A | 32 | 8 | 4 | PASS |
| B | 24 | 8 | 3 | PASS |
| C | 28 | 7 | 4 | PASS |

Observed maximum absolute errors:
- Candidate A: approximately 3.5763e-07
- Candidate B: approximately 3.5763e-07
- Candidate C: approximately 2.3842e-07

The tested synthetic head dimension was 16.

Result: PASS within the tested prototype scope.

## 7. KV Cache Integrity

Test ID: VP05-KVC-02

Checks performed:
- New K/V entries were appended at the expected positions.
- Cache sequence length increased by exactly one per token.
- Previously cached K/V entries remained unchanged.
- Original input K/V tensors remained unchanged.
- Final cache length was 8 for each candidate test.

| Candidate | KV Heads | Final Cache Length | Result |
|---|---:|---:|---|
| A | 8 | 8 | PASS |
| B | 8 | 8 | PASS |
| C | 7 | 8 | PASS |

Result: PASS

## 8. Causal Mask and Future Leakage

Test ID: VP05-MASK-01

Future K/V positions beginning at position 6 were perturbed.
Outputs at the earlier six positions were compared.

Observed:
- Protected earlier positions: 6
- Maximum earlier output difference: 0.0
- Future leakage: NOT DETECTED

Result: PASS for the tested causal attention case.

## 9. Multiple Sequence Length Equivalence

Test ID: VP05-SEQ-01

Full causal attention was compared against incremental KV cache
attention for sequence lengths:

1, 2, 7, 16, 31

| Candidate | Test Cases | Result |
|---|---:|---|
| A | 5 | 5 PASS |
| B | 5 | 5 PASS |
| C | 5 | 5 PASS |

Total: 15 PASS, 0 FAIL.

Observed maximum absolute error was approximately
7.15e-07 or lower.

Result: PASS

## 10. Chunked Prefill, Causal Mask and RoPE Batch

A single inline Python batch execution was performed.

Batch configuration:
- Candidates: A, B, C
- Batch size: 1
- Synthetic head dimension: 16
- FP32
- Tolerance: atol=1e-5, rtol=1e-5

Seven chunk layouts were tested:

| Sequence Length | Chunk Layout |
|---:|---|
| 16 | [4, 3, 1, 5, 3] |
| 16 | [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1] |
| 16 | [4, 4, 4, 4] |
| 16 | [3, 5, 1, 7] |
| 1 | [1] |
| 2 | [1, 1] |
| 2 | [2] |

For each candidate and chunk layout, two comparisons were run:
- Chunked attention with explicit absolute-position causal mask.
- RoPE-positioned Q/K with chunked KV cache.

RoPE prototype convention:
- Split-half rotation.
- Base: 10000.
- Absolute token positions used for each chunk.
- Rotated K stored in cache once.
- No second rotation applied to cached K.

Observed batch result:

- Total test cases: 42
- PASS: 42
- FAIL: 0
- Overall batch result: PASS
- Observed maximum absolute error: approximately 5.96e-07 or lower.

The 42 cases represent:
7 chunk layouts × 3 candidates × 2 comparison modes.

Important evidence provenance note:

The 42-case batch was executed as an inline Python command
in the Codespaces terminal. Its source was not saved as a
standalone .py file, and no raw machine-readable execution
log was retained in the repository.

The recorded batch result is based on the observed terminal
output supplied during this verification session.
The batch was not rerun solely to create a source artifact.

## 11. Evidence Reconciliation

The preceding individual checks and the 42-case batch are
reported as separate evidence groups.

The 42 batch cases are not added to the number of preceding
test groups to claim a combined unique test count.

Observed status:
- Environment and SDPA checks: PASS
- Manual attention equivalence: PASS
- Incremental KV cache equivalence: PASS
- GQA cache equivalence: PASS
- KV cache integrity: PASS
- Causal future leakage check: PASS
- Multiple sequence length equivalence: PASS
- Chunked prefill and RoPE batch: 42 PASS, 0 FAIL

## 12. Limitations and Evidence Gaps

This evidence is limited to synthetic CPU prototypes.

The following limitations remain:

1. The batch used synthetic head dimension 16.
   The proposed Candidate A, B and C configurations have
   head dimension 128. Actual head-dimension-128 verification
   is not established by this batch.

2. The tests do not execute a complete HORIZEN Transformer.

3. GQA was tested using explicit repeat_interleave expansion.
   This does not verify an optimized native GQA kernel.

4. The tests do not establish GPU or CUDA compatibility.

5. The tests do not establish long-context behavior or
   production-scale memory performance.

6. No full model integration or training workload was tested.

7. The 42-case inline batch source was not retained as a
   standalone executable artifact.

8. RoPE testing establishes only the documented synthetic
   split-half convention and tested position cases.
   It does not approve a final Native Model RoPE design.

9. No production performance or throughput claims are made.

## 13. Final Assessment

VP-05 Attention and KV Cache Verification:

PASS — within the documented CPU synthetic prototype scope.

The observed reference comparisons met the specified
numerical tolerances, and the recorded batch reported
42 PASS and 0 FAIL.

The evidence does not establish full Transformer correctness,
actual Candidate head-dimension-128 integration, GPU compatibility,
production performance, or full model training feasibility.

HZN-TECH-002 remains subject to its separate technical review.

Architecture approval and Native Model coding authorization
remain separate and are not granted by this report.

This report records observed prototype evidence only.
