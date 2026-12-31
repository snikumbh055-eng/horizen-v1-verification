"""
HORIZEN V1 - VP-04 Independent Gradient Audit
Separate verification prototype. Not Native Model code.
"""

import torch
import torch.nn.functional as F

ATOL = 1e-5
RTOL = 1e-4


def rms_norm(x, weight, eps=1e-5):
    variance = x.pow(2).mean(dim=-1, keepdim=True)
    normalized = x * torch.rsqrt(variance + eps)
    return normalized * weight


def swiglu(x, gate_weight, up_weight, down_weight):
    gate = F.linear(x, gate_weight)
    up = F.linear(x, up_weight)
    hidden = F.silu(gate) * up
    return F.linear(hidden, down_weight)


def run_test(name, function):
    try:
        passed = function()
        print(f"{name}: {'PASS' if passed else 'FAIL'}")
        assert passed, f"{name} failed"
    except Exception as exc:
        print(f"{name}: FAIL - {type(exc).__name__}: {exc}")
        raise


def test_rmsnorm_gradcheck():
    x = torch.randn(2, 3, 4, dtype=torch.float64, requires_grad=True)
    weight = torch.randn(4, dtype=torch.float64, requires_grad=True)

    return torch.autograd.gradcheck(
        lambda a, b: rms_norm(a, b),
        (x, weight),
        eps=1e-6,
        atol=ATOL,
        rtol=RTOL
    )


def test_swiglu_gradcheck():
    x = torch.randn(2, 2, 3, dtype=torch.float64, requires_grad=True)
    gate = torch.randn(4, 3, dtype=torch.float64, requires_grad=True)
    up = torch.randn(4, 3, dtype=torch.float64, requires_grad=True)
    down = torch.randn(3, 4, dtype=torch.float64, requires_grad=True)

    return torch.autograd.gradcheck(
        lambda a, b, c, d: swiglu(a, b, c, d),
        (x, gate, up, down),
        eps=1e-6,
        atol=ATOL,
        rtol=RTOL
    )


def test_gradient_finiteness():
    x = torch.randn(2, 2, 3, dtype=torch.float64, requires_grad=True)
    gate = torch.randn(4, 3, dtype=torch.float64, requires_grad=True)
    up = torch.randn(4, 3, dtype=torch.float64, requires_grad=True)
    down = torch.randn(3, 4, dtype=torch.float64, requires_grad=True)

    output = swiglu(x, gate, up, down)
    output.square().mean().backward()

    parameters = {
        "input": x,
        "gate_weight": gate,
        "up_weight": up,
        "down_weight": down,
    }

    for name, parameter in parameters.items():
        if parameter.grad is None:
            print(f"Missing gradient: {name}")
            return False
        if not torch.isfinite(parameter.grad).all():
            print(f"Non-finite gradient: {name}")
            return False
        if parameter.grad.abs().max().item() == 0:
            print(f"Zero gradient: {name}")
            return False

    return True


if __name__ == "__main__":
    print("=" * 55)
    print("HORIZEN V1 - VP-04 INDEPENDENT GRADIENT AUDIT")
    print("PyTorch:", torch.__version__)
    print("Device: CPU")
    print("=" * 55)

    run_test("RN-GRAD-CHECK: RMSNorm numerical gradient", test_rmsnorm_gradcheck)
    run_test("SW-GRAD-CHECK: SwiGLU numerical gradient", test_swiglu_gradcheck)
    run_test("SW-GRAD-FINITE: All four gradients", test_gradient_finiteness)

    print("=" * 55)
    print("INDEPENDENT GRADIENT AUDIT: PASS")
    print("=" * 55)
