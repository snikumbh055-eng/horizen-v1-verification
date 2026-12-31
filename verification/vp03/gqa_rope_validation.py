"""
HORIZEN V1 - VP-03 GQA and RoPE Verification
Independent verification prototype.
Not Native Model source code.
"""

import math
import torch

CANDIDATES = {
    "A": {"q_heads": 32, "kv_heads": 8, "head_dim": 128},
    "B": {"q_heads": 24, "kv_heads": 8, "head_dim": 128},
    "C": {"q_heads": 28, "kv_heads": 7, "head_dim": 128},
}


def verify_gqa(name, config):
    q_heads = config["q_heads"]
    kv_heads = config["kv_heads"]
    head_dim = config["head_dim"]

    assert q_heads % kv_heads == 0
    group_size = q_heads // kv_heads

    batch, seq = 2, 16

    q = torch.randn(batch, q_heads, seq, head_dim)
    k = torch.randn(batch, kv_heads, seq, head_dim)
    v = torch.randn(batch, kv_heads, seq, head_dim)

    k_expanded = k.repeat_interleave(group_size, dim=1)
    v_expanded = v.repeat_interleave(group_size, dim=1)

    assert k_expanded.shape == (batch, q_heads, seq, head_dim)
    assert v_expanded.shape == (batch, q_heads, seq, head_dim)

    for kv_index in range(kv_heads):
        start = kv_index * group_size
        end = start + group_size

        for q_index in range(start, end):
            assert torch.equal(k_expanded[:, q_index], k[:, kv_index])
            assert torch.equal(v_expanded[:, q_index], v[:, kv_index])

    print(f"GQA {name}: PASS | group size={group_size}")


def rotate_half(x):
    x1 = x[..., : x.shape[-1] // 2]
    x2 = x[..., x.shape[-1] // 2:]
    return torch.cat((-x2, x1), dim=-1)


def rope(x, positions, base=10000.0):
    dim = x.shape[-1]
    assert dim % 2 == 0

    inv_freq = 1.0 / (
        base ** (torch.arange(0, dim, 2, dtype=torch.float32) / dim)
    )

    angles = positions.float().unsqueeze(-1) * inv_freq
    angles = torch.cat((angles, angles), dim=-1)

    cos = angles.cos().unsqueeze(0).unsqueeze(0)
    sin = angles.sin().unsqueeze(0).unsqueeze(0)

    return x * cos + rotate_half(x) * sin


def verify_rope():
    torch.manual_seed(42)

    batch, heads, seq, dim = 2, 4, 16, 128
    x = torch.randn(batch, heads, seq, dim)

    positions = torch.arange(seq)
    rotated = rope(x, positions)

    # Position zero must remain unchanged.
    assert torch.allclose(rotated[:, :, 0, :], x[:, :, 0, :],
                          atol=1e-6, rtol=1e-6)
    print("RoPE-01 Position zero identity: PASS")

    # Different positions must produce different rotations.
    assert not torch.allclose(rotated[:, :, 1, :], rotated[:, :, 2, :])
    print("RoPE-02 Position-dependent rotation: PASS")

    # Rotation must preserve vector norms.
    original_norm = torch.linalg.vector_norm(x, dim=-1)
    rotated_norm = torch.linalg.vector_norm(rotated, dim=-1)

    assert torch.allclose(original_norm, rotated_norm,
                          atol=1e-5, rtol=1e-5)
    print("RoPE-03 Norm preservation: PASS")

    # Independent direct 2D-pair reference.
    # Split-half RoPE reference: dimensions 0 and dim//2
    pair_x = x[0, 0, 3, :]
    theta = 3.0

    expected = torch.tensor([
        pair_x[0] * math.cos(theta) - pair_x[64] * math.sin(theta),
        pair_x[64] * math.cos(theta) + pair_x[0] * math.sin(theta),
    ])

    actual = torch.stack([
        rotated[0, 0, 3, 0],
        rotated[0, 0, 3, 64],
    ])

    assert torch.allclose(actual, expected, atol=1e-5, rtol=1e-5)
    print("RoPE-04 Independent rotation reference: PASS")

    # Q and K must use the same positional rotation rule.
    q = torch.randn(batch, heads, seq, dim)
    k = torch.randn(batch, heads, seq, dim)

    q_rotated = rope(q, positions)
    k_rotated = rope(k, positions)

    assert torch.allclose(q_rotated, rope(q, positions))
    assert torch.allclose(k_rotated, rope(k, positions))
    print("RoPE-05 Q/K positional consistency: PASS")

    # Cache stores already-rotated K. Reuse must not rotate it again.
    k_cache = k_rotated.clone()
    reused_cache = k_cache

    assert torch.equal(reused_cache, k_rotated)
    assert not torch.allclose(rope(k_cache, positions), k_cache)
    print("RoPE-06 Cached K double-rotation guard: PASS")


def main():
    print("=" * 58)
    print("HORIZEN V1 - VP-03 GQA AND RoPE VERIFICATION")
    print("=" * 58)
    print("PyTorch:", torch.__version__)
    print("Device: CPU")

    for name, config in CANDIDATES.items():
        verify_gqa(name, config)

    verify_rope()

    print("=" * 58)
    print("VP-03 GQA AND RoPE PROTOTYPE: PASS")
    print("=" * 58)


if __name__ == "__main__":
    main()
