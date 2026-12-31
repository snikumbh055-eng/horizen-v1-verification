"""
HORIZEN V1
VP-01: Parameter Arithmetic Verification

Verification Code != Native Model Code
"""

CANDIDATES = {
    "A": {
        "layers": 32,
        "hidden": 4096,
        "kv_heads": 8,
        "head_dim": 128,
        "ffn": 13824,
        "vocab": 48000,
        "expected": 6974869504,
    },
    "B": {
        "layers": 24,
        "hidden": 3072,
        "kv_heads": 8,
        "head_dim": 128,
        "ffn": 8192,
        "vocab": 48000,
        "expected": 2563525632,
    },
    "C": {
        "layers": 40,
        "hidden": 3584,
        "kv_heads": 7,
        "head_dim": 128,
        "ffn": 13312,
        "vocab": 48000,
        "expected": 7182052864,
    },
}


def calculate_parameters(config):
    layers = config["layers"]
    hidden = config["hidden"]
    kv_heads = config["kv_heads"]
    head_dim = config["head_dim"]
    ffn = config["ffn"]
    vocab = config["vocab"]

    attention = (
        2 * hidden ** 2
        + 2 * hidden * kv_heads * head_dim
    )

    feed_forward = 3 * hidden * ffn
    norm = 2 * hidden

    layer_total = attention + feed_forward + norm
    embeddings = vocab * hidden
    final_norm = hidden

    total = (
        layers * layer_total
        + embeddings
        + final_norm
    )

    return {
        "attention": attention,
        "feed_forward": feed_forward,
        "norm": norm,
        "layer_total": layer_total,
        "embeddings": embeddings,
        "final_norm": final_norm,
        "total": total,
    }


def main():
    print("=" * 60)
    print("HORIZEN V1 - VP-01 PARAMETER VERIFICATION")
    print("=" * 60)

    all_passed = True

    for name, config in CANDIDATES.items():
        result = calculate_parameters(config)

        expected = config["expected"]
        actual = result["total"]
        passed = actual == expected

        print(f"\nCandidate {name}")
        print("-" * 40)
        print(f"Attention per layer : {result['attention']:,}")
        print(f"FFN per layer       : {result['feed_forward']:,}")
        print(f"Norm per layer      : {result['norm']:,}")
        print(f"Layer total         : {result['layer_total']:,}")
        print(f"Embeddings          : {result['embeddings']:,}")
        print(f"Final norm          : {result['final_norm']:,}")
        print(f"Calculated total    : {actual:,}")
        print(f"Expected total      : {expected:,}")

        if passed:
            print("Result              : PASS")
        else:
            print("Result              : FAIL")
            all_passed = False

        assert passed, f"Candidate {name} parameter mismatch"

    print("\n" + "=" * 60)

    if all_passed:
        print("VP-01 PARAMETER ARITHMETIC: PASS")
    else:
        print("VP-01 PARAMETER ARITHMETIC: FAIL")

    print("=" * 60)


if __name__ == "__main__":
    main()
