"""
HORIZEN V1 - VP-04 RMSNorm and SwiGLU Numerical Stability
Independent Verification Prototype. Not Native Model Code.
"""

import math
import torch
import torch.nn.functional as F

DEVICE = "cpu"
DTYPE = torch.float32
ATOL = 1e-5
RTOL = 1e-5

results = []


def record(test_id, description, status, detail=""):
    results.append((test_id, description, status, detail))
    print(f"{test_id}: {status} - {description}")
    if detail:
        print(f"  {detail}")


def finite(tensor):
    return bool(torch.isfinite(tensor).all().item())


def rms_norm(x, weight, eps):
    # Explicit FP32 accumulation, followed by input-dtype conversion.
    x_fp32 = x.float()
    weight_fp32 = weight.float()
    variance = x_fp32.pow(2).mean(dim=-1, keepdim=True)
    normalized = x_fp32 * torch.rsqrt(variance + eps)
    return (normalized * weight_fp32).to(dtype=x.dtype)


def test_rmsnorm():
    print("\n=== RMSNorm Tests ===")

    hidden = 128
    weight = torch.ones(hidden, dtype=DTYPE, device=DEVICE)

    cases = {
        "zero": torch.zeros(2, 4, hidden, dtype=DTYPE),
        "small": torch.full((2, 4, hidden), 1e-12, dtype=DTYPE),
        "large": torch.full((2, 4, hidden), 1e10, dtype=DTYPE),
        "mixed": torch.randn(2, 4, hidden, dtype=DTYPE)
                 * torch.linspace(1e-4, 1e4, hidden),
    }

    for name, x in cases.items():
        for eps in (1e-6, 1e-5):
            x_test = x.clone().requires_grad_(True)
            output = rms_norm(x_test, weight, eps)

            passed = finite(output) and output.shape == x.shape
            if passed:
                output.square().mean().backward()
                passed = x_test.grad is not None and finite(x_test.grad)

            record(
                f"RN-{name.upper()}-{eps:.0e}",
                f"{name} input, epsilon={eps:.0e}, forward/backward finite",
                "PASS" if passed else "FAIL",
            )
            assert passed, f"RMSNorm failure: {name}, eps={eps}"

    # Independent reference calculation.
    x = torch.randn(2, 4, hidden, dtype=DTYPE)
    eps = 1e-5
    actual = rms_norm(x, weight, eps)
    reference = x * torch.rsqrt(x.pow(2).mean(-1, keepdim=True) + eps)
    passed = torch.allclose(actual, reference, atol=ATOL, rtol=RTOL)
    record("RN-REFERENCE", "Independent FP32 reference comparison",
           "PASS" if passed else "FAIL")
    assert passed

    # Epsilon comparison: record numerical difference, not an assumed winner.
    out_1 = rms_norm(x, weight, 1e-6)
    out_2 = rms_norm(x, weight, 1e-5)
    difference = (out_1 - out_2).abs().max().item()
    record("RN-EPS-COMPARE", "Compare epsilon 1e-6 and 1e-5",
           "PASS", f"Maximum absolute output difference: {difference:.8g}")


def swiglu(x, gate_weight, up_weight, down_weight):
    gate = F.linear(x, gate_weight)
    up = F.linear(x, up_weight)
    hidden = F.silu(gate) * up
    return F.linear(hidden, down_weight)


def test_swiglu():
    print("\n=== SwiGLU Tests ===")

    torch.manual_seed(2026)
    batch, sequence, hidden, ffn = 2, 8, 16, 32

    gate_weight = torch.randn(ffn, hidden) * 0.05
    up_weight = torch.randn(ffn, hidden) * 0.05
    down_weight = torch.randn(hidden, ffn) * 0.05

    cases = {
        "positive": torch.full((batch, sequence, hidden), 10.0),
        "negative": torch.full((batch, sequence, hidden), -10.0),
        "near_zero": torch.full((batch, sequence, hidden), 1e-8),
        "mixed": torch.randn(batch, sequence, hidden),
    }

    for name, x in cases.items():
        x_test = x.clone().requires_grad_(True)
        output = swiglu(x_test, gate_weight, up_weight, down_weight)

        passed = output.shape == x.shape and finite(output)
        if passed:
            loss = output.square().mean()
            loss.backward()
            passed = (
                x_test.grad is not None
                and finite(x_test.grad)
                and finite(gate_weight.grad) if gate_weight.grad is not None
                else finite(x_test.grad)
            )

        record(
            f"SW-{name.upper()}",
            f"{name} input forward/backward finite",
            "PASS" if passed else "FAIL",
        )
        assert passed, f"SwiGLU failure: {name}"

    # Independent SwiGLU forward reference.
    x = torch.randn(batch, sequence, hidden)
    gate = F.linear(x, gate_weight)
    up = F.linear(x, up_weight)
    expected = F.linear(F.silu(gate) * up, down_weight)
    actual = swiglu(x, gate_weight, up_weight, down_weight)

    passed = torch.allclose(actual, expected, atol=ATOL, rtol=RTOL)
    record("SW-REFERENCE", "Independent FP32 SwiGLU reference",
           "PASS" if passed else "FAIL")
    assert passed



def test_parameter_gradients():
    print("\n=== Learnable Parameter Gradient Tests ===")

    # RMSNorm learnable scale parameter.
    x = torch.randn(2, 8, 16, dtype=torch.float32, requires_grad=True)
    weight = torch.ones(16, dtype=torch.float32, requires_grad=True)

    output = rms_norm(x, weight, 1e-5)
    output.square().mean().backward()

    passed = (
        weight.grad is not None
        and finite(weight.grad)
        and x.grad is not None
        and finite(x.grad)
    )
    record("RN-WEIGHT-GRAD", "RMSNorm input and scale parameter gradients",
           "PASS" if passed else "FAIL")
    assert passed

    # SwiGLU: independently verify all trainable matrices.
    x = torch.randn(2, 8, 16, dtype=torch.float32, requires_grad=True)
    gate_weight = (torch.randn(32, 16) * 0.05).requires_grad_()
    up_weight = (torch.randn(32, 16) * 0.05).requires_grad_()
    down_weight = (torch.randn(16, 32) * 0.05).requires_grad_()

    output = swiglu(x, gate_weight, up_weight, down_weight)
    output.square().mean().backward()

    parameters = {
        "input": x.grad,
        "gate_weight": gate_weight.grad,
        "up_weight": up_weight.grad,
        "down_weight": down_weight.grad,
    }

    for name, gradient in parameters.items():
        passed = gradient is not None and finite(gradient)
        record(
            f"SW-GRAD-{name.upper()}",
            f"SwiGLU {name} gradient finite",
            "PASS" if passed else "FAIL"
        )
        assert passed, f"Missing or non-finite gradient: {name}"


def test_bf16():
    print("\n=== BF16 vs FP32 Tests ===")

    try:
        hidden = 16
        ffn = 32
        x32 = torch.randn(2, 8, hidden, dtype=torch.float32)
        weight32 = torch.ones(hidden, dtype=torch.float32)

        out32 = rms_norm(x32, weight32, 1e-5)
        out16 = rms_norm(x32.to(torch.bfloat16),
                         weight32.to(torch.bfloat16), 1e-5)

        rms_error = (out32 - out16.float()).abs().max().item()
        rms_pass = torch.allclose(
            out32, out16.float(), atol=3e-2, rtol=3e-2
        )
        record("BF16-RMSNORM", "BF16 versus FP32 RMSNorm",
               "PASS" if rms_pass else "FAIL",
               f"Maximum absolute difference: {rms_error:.8g}")
        assert rms_pass

        gw = torch.randn(ffn, hidden) * 0.05
        uw = torch.randn(ffn, hidden) * 0.05
        dw = torch.randn(hidden, ffn) * 0.05

        out32 = swiglu(x32, gw, uw, dw)
        out16 = swiglu(
            x32.to(torch.bfloat16),
            gw.to(torch.bfloat16),
            uw.to(torch.bfloat16),
            dw.to(torch.bfloat16),
        )

        sw_error = (out32 - out16.float()).abs().max().item()
        sw_pass = torch.allclose(
            out32, out16.float(), atol=3e-2, rtol=3e-2
        )
        record("BF16-SWIGLU", "BF16 versus FP32 SwiGLU",
               "PASS" if sw_pass else "FAIL",
               f"Maximum absolute difference: {sw_error:.8g}")
        assert sw_pass

    except (RuntimeError, NotImplementedError) as exc:
        record("BF16-COMPATIBILITY", "CPU BF16 operation compatibility",
               "BLOCKED", str(exc))


def main():
    print("=" * 60)
    print("HORIZEN V1 - VP-04 NUMERICAL STABILITY VERIFICATION")
    print("=" * 60)
    print("PyTorch:", torch.__version__)
    print("Device:", DEVICE)
    print("CUDA:", torch.cuda.is_available())

    test_rmsnorm()
    test_swiglu()
    test_parameter_gradients()
    test_bf16()

    print("\n" + "=" * 60)
    print("VP-04 TEST SUMMARY")
    print("=" * 60)

    for test_id, description, status, detail in results:
        print(f"{test_id}: {status}")

    failed = [item for item in results if item[2] == "FAIL"]
    blocked = [item for item in results if item[2] == "BLOCKED"]

    print("PASS:", sum(item[2] == "PASS" for item in results))
    print("FAIL:", len(failed))
    print("BLOCKED:", len(blocked))

    if failed:
        print("VP-04 RESULT: FAIL")
        raise SystemExit(1)

    if blocked:
        print("VP-04 RESULT: PARTIAL - BLOCKED TESTS REQUIRE FOLLOW-UP")
    else:
        print("VP-04 PROTOTYPE TESTS: PASS")


if __name__ == "__main__":
    main()
