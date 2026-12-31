"""
HORIZEN V1 - VP-04 BF16 Numerical Error Audit
Independent verification prototype. Not Native Model code.
"""

import torch
import torch.nn.functional as F

ATOL = 0.03
RTOL = 0.03
DEVICE = "cpu"


def rms_norm(x, weight, eps=1e-5):
    x32 = x.float()
    w32 = weight.float()
    variance = x32.pow(2).mean(dim=-1, keepdim=True)
    return (x32 * torch.rsqrt(variance + eps) * w32).to(x.dtype)


def swiglu(x, gate_weight, up_weight, down_weight):
    gate = F.linear(x, gate_weight)
    up = F.linear(x, up_weight)
    return F.linear(F.silu(gate) * up, down_weight)


def metrics(reference, actual):
    ref = reference.float()
    out = actual.float()
    diff = out - ref

    max_abs = diff.abs().max().item()
    rmse = diff.square().mean().sqrt().item()
    relative_l2 = (
        torch.linalg.vector_norm(diff)
        / torch.linalg.vector_norm(ref).clamp_min(1e-12)
    ).item()

    passed = (
        torch.isfinite(out).all().item()
        and max_abs <= ATOL
        and relative_l2 <= RTOL
    )

    return max_abs, rmse, relative_l2, passed


def report(label, reference, actual):
    max_abs, rmse, rel_l2, passed = metrics(reference, actual)

    print(f"{label}: {'PASS' if passed else 'FAIL'}")
    print(f"  Maximum Absolute Error: {max_abs:.8e}")
    print(f"  RMSE:                   {rmse:.8e}")
    print(f"  Relative L2 Error:      {rel_l2:.8e}")

    return passed


def main():
    torch.manual_seed(2026)

    print("=" * 58)
    print("HORIZEN V1 - VP-04 BF16 NUMERICAL ERROR AUDIT")
    print("PyTorch:", torch.__version__)
    print("Device:", DEVICE)
    print("Acceptance screening: max_abs <= 0.03 and relative L2 <= 0.03")
    print("=" * 58)

    hidden = 16
    ffn = 32

    x = torch.randn(2, 8, hidden, dtype=torch.float32)
    weight = torch.ones(hidden, dtype=torch.float32)

    rms_fp32 = rms_norm(x, weight)
    rms_bf16 = rms_norm(x.to(torch.bfloat16), weight.to(torch.bfloat16))

    rms_quantized_reference = rms_norm(
        x.to(torch.bfloat16).float(),
        weight.to(torch.bfloat16).float()
    )

    results = []

    print("\n--- RMSNorm ---")
    results.append(report(
        "RN-BF16-VS-FP32",
        rms_fp32,
        rms_bf16
    ))
    results.append(report(
        "RN-BF16-COMPUTE-ERROR",
        rms_quantized_reference,
        rms_bf16
    ))

    gate = torch.randn(ffn, hidden) * 0.05
    up = torch.randn(ffn, hidden) * 0.05
    down = torch.randn(hidden, ffn) * 0.05

    sw_fp32 = swiglu(x, gate, up, down)

    sw_bf16 = swiglu(
        x.to(torch.bfloat16),
        gate.to(torch.bfloat16),
        up.to(torch.bfloat16),
        down.to(torch.bfloat16)
    )

    sw_quantized_reference = swiglu(
        x.to(torch.bfloat16).float(),
        gate.to(torch.bfloat16).float(),
        up.to(torch.bfloat16).float(),
        down.to(torch.bfloat16).float()
    )

    print("\n--- SwiGLU ---")
    results.append(report(
        "SW-BF16-VS-FP32",
        sw_fp32,
        sw_bf16
    ))
    results.append(report(
        "SW-BF16-COMPUTE-ERROR",
        sw_quantized_reference,
        sw_bf16
    ))

    print("\n" + "=" * 58)
    print("BF16 AUDIT SUMMARY")
    print("PASS:", sum(results))
    print("FAIL:", len(results) - sum(results))
    print("=" * 58)

    if not all(results):
        raise SystemExit("BF16 AUDIT: FAIL")

    print("BF16 NUMERICAL ERROR AUDIT: PASS")


if __name__ == "__main__":
    main()
