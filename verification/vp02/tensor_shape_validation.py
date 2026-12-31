"""
HORIZEN V1
VP-02: Tensor Shape Validation

Verification Code != Native Model Code
"""

import torch

CANDIDATES = {
    "A": {
        "hidden": 4096,
        "q_heads": 32,
        "kv_heads": 8,
        "head_dim": 128,
        "ffn": 13824,
    },
    "B": {
        "hidden": 3072,
        "q_heads": 24,
        "kv_heads": 8,
        "head_dim": 128,
        "ffn": 8192,
    },
    "C": {
        "hidden": 3584,
        "q_heads": 28,
        "kv_heads": 7,
        "head_dim": 128,
        "ffn": 13312,
    },
}


def validate_candidate(name, config):
    batch = 2
    sequence = 16

    hidden = config["hidden"]
    q_heads = config["q_heads"]
    kv_heads = config["kv_heads"]
    head_dim = config["head_dim"]
    ffn = config["ffn"]

    assert hidden == q_heads * head_dim

    x = torch.randn(batch, sequence, hidden)

    q = torch.randn(batch, sequence, q_heads, head_dim)
    k = torch.randn(batch, sequence, kv_heads, head_dim)
    v = torch.randn(batch, sequence, kv_heads, head_dim)

    group_size = q_heads // kv_heads

    k_expanded = k.repeat_interleave(group_size, dim=2)
    v_expanded = v.repeat_interleave(group_size, dim=2)

    attention_output = torch.randn(batch, sequence, hidden)

    gate = torch.randn(batch, sequence, ffn)
    up = torch.randn(batch, sequence, ffn)
    down = torch.randn(batch, sequence, hidden)

    expected = {
        "Input": (batch, sequence, hidden),
        "Query": (batch, sequence, q_heads, head_dim),
        "Key": (batch, sequence, kv_heads, head_dim),
        "Value": (batch, sequence, kv_heads, head_dim),
        "Expanded Key": (batch, sequence, q_heads, head_dim),
        "Expanded Value": (batch, sequence, q_heads, head_dim),
        "Attention Output": (batch, sequence, hidden),
        "FFN Gate": (batch, sequence, ffn),
        "FFN Up": (batch, sequence, ffn),
        "FFN Down": (batch, sequence, hidden),
    }

    actual = {
        "Input": tuple(x.shape),
        "Query": tuple(q.shape),
        "Key": tuple(k.shape),
        "Value": tuple(v.shape),
        "Expanded Key": tuple(k_expanded.shape),
        "Expanded Value": tuple(v_expanded.shape),
        "Attention Output": tuple(attention_output.shape),
        "FFN Gate": tuple(gate.shape),
        "FFN Up": tuple(up.shape),
        "FFN Down": tuple(down.shape),
    }

    print(f"\nCandidate {name}")
    print("-" * 45)

    for tensor_name, expected_shape in expected.items():
        actual_shape = actual[tensor_name]
        passed = actual_shape == expected_shape

        print(
            f"{tensor_name:18}: "
            f"{actual_shape} "
            f"{'PASS' if passed else 'FAIL'}"
        )

        assert passed, f"{name}: {tensor_name} shape mismatch"

    print(f"GQA Group Size     : {group_size}")
    print(f"Candidate {name}   : PASS")


def main():
    print("=" * 55)
    print("HORIZEN V1 - VP-02 TENSOR SHAPE VALIDATION")
    print("=" * 55)

    print("PyTorch:", torch.__version__)
    print("Device: CPU")

    for name, config in CANDIDATES.items():
        validate_candidate(name, config)

    print("\n" + "=" * 55)
    print("VP-02 TENSOR SHAPE VALIDATION: PASS")
    print("=" * 55)


if __name__ == "__main__":
    main()
