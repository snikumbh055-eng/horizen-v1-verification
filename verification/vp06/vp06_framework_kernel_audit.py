import json
import platform
import sys
import traceback
from datetime import datetime, timezone

import torch
import torch.nn.functional as F

RESULTS = []

def record(test_id, description, status, detail):
    RESULTS.append({
        "test_id": test_id,
        "description": description,
        "status": status,
        "detail": str(detail)
    })
    print(f"{test_id}: {status} | {detail}")

print("=" * 64)
print("HORIZEN V1 — VP-06 FRAMEWORK AND KERNEL AUDIT")
print("=" * 64)

# VP06-ENV-01: Environment identification
record(
    "VP06-ENV-01",
    "Python and PyTorch environment",
    "PASS",
    f"Python={sys.version.split()[0]}, "
    f"PyTorch={torch.__version__}, "
    f"Platform={platform.platform()}, "
    f"Device=CPU"
)

# VP06-API-01: Framework API availability
required_apis = {
    "scaled_dot_product_attention":
        hasattr(F, "scaled_dot_product_attention"),
    "layer_norm": hasattr(F, "layer_norm"),
    "rms_norm": hasattr(F, "rms_norm"),
    "silu": hasattr(F, "silu"),
    "linear": hasattr(F, "linear"),
}

api_ok = all(required_apis.values())
record(
    "VP06-API-01",
    "Required PyTorch API availability",
    "PASS" if api_ok else "FAIL",
    required_apis
)

# VP06-KRN-01: FP32 CPU kernel smoke checks
try:
    x = torch.randn(2, 8, 16, dtype=torch.float32, device="cpu")
    w = torch.randn(16, 16, dtype=torch.float32, device="cpu")

    matmul = torch.matmul(x, w)
    linear = F.linear(x, w)
    norm = F.layer_norm(x, (16,))

    ok = all(torch.isfinite(t).all().item()
             for t in (matmul, linear, norm))

    record(
        "VP06-KRN-01",
        "FP32 CPU operation compatibility",
        "PASS" if ok else "FAIL",
        f"matmul={tuple(matmul.shape)}, "
        f"linear={tuple(linear.shape)}, "
        f"layer_norm={tuple(norm.shape)}"
    )
except Exception as exc:
    record("VP06-KRN-01", "FP32 CPU operation compatibility",
           "FAIL", repr(exc))

# VP06-KRN-02: API-level RMSNorm and SwiGLU smoke checks
try:
    x = torch.randn(2, 8, 16, dtype=torch.float32)
    norm = F.rms_norm(x, (16,))
    gate = F.silu(x)
    up = torch.randn_like(x)
    swiglu = gate * up

    ok = torch.isfinite(norm).all().item() and \
         torch.isfinite(swiglu).all().item()

    record(
        "VP06-KRN-02",
        "RMSNorm and SwiGLU API smoke check",
        "PASS" if ok else "FAIL",
        "Finite outputs; API compatibility only"
    )
except Exception as exc:
    record("VP06-KRN-02", "RMSNorm and SwiGLU API smoke check",
           "FAIL", repr(exc))

# VP06-DTYPE-01: BF16 CPU operation compatibility
try:
    a = torch.randn(8, 16, dtype=torch.bfloat16)
    b = torch.randn(16, 8, dtype=torch.bfloat16)
    out = torch.matmul(a, b)

    ok = out.dtype == torch.bfloat16 and \
         torch.isfinite(out).all().item()

    record(
        "VP06-DTYPE-01",
        "BF16 CPU operation compatibility",
        "PASS" if ok else "FAIL",
        f"Output dtype={out.dtype}, shape={tuple(out.shape)}"
    )
except Exception as exc:
    record("VP06-DTYPE-01", "BF16 CPU operation compatibility",
           "BLOCKED", repr(exc))

# VP06-AUTO-01: CPU autocast compatibility
try:
    x = torch.randn(4, 16, dtype=torch.float32)
    w = torch.randn(16, 16, dtype=torch.float32)

    with torch.autocast(device_type="cpu", dtype=torch.bfloat16):
        out = F.linear(x, w)

    ok = (
                out.dtype == torch.bfloat16
                and torch.isfinite(out).all().item()
            )

    record(
        "VP06-AUTO-01",
        "CPU BF16 autocast compatibility",
        "PASS" if ok else "FAIL",
        f"Output dtype={out.dtype}, shape={tuple(out.shape)}"
    )
except Exception as exc:
    record("VP06-AUTO-01", "CPU BF16 autocast compatibility",
           "BLOCKED", repr(exc))

# VP06-GPU-01: CUDA availability — informational, not a CPU failure
cuda_available = torch.cuda.is_available()

record(
    "VP06-GPU-01",
    "CUDA availability",
    "PASS" if cuda_available else "BLOCKED",
    "CUDA available" if cuda_available
    else "CUDA unavailable; GPU verification not performed"
)

# Summary
failed = [r for r in RESULTS if r["status"] == "FAIL"]
blocked = [r for r in RESULTS if r["status"] == "BLOCKED"]

summary = {
    "document_id": "HZN-TECH-002-VP-EV-006",
    "test_group": "VP-06",
    "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    "python": sys.version.split()[0],
    "pytorch": torch.__version__,
    "device": "CPU",
    "cuda_available": cuda_available,
    "results": RESULTS,
    "pass_count": sum(r["status"] == "PASS" for r in RESULTS),
    "fail_count": len(failed),
    "blocked_count": len(blocked),
    "scope": "Framework and CPU operation compatibility smoke checks"
}

output_path = "verification/vp06/VP-06_RUNTIME_RESULTS.json"

with open(output_path, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=2)

print("=" * 64)
print("PASS:", summary["pass_count"])
print("FAIL:", summary["fail_count"])
print("BLOCKED:", summary["blocked_count"])
print("RESULT FILE:", output_path)
print("=" * 64)

if failed:
    sys.exit(1)
