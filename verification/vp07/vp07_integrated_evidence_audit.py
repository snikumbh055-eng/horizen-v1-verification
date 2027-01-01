
#!/usr/bin/env python3
"""
HORIZEN V1 — VP-07 Integrated Evidence Audit
Version: 1.0

Purpose:
    Perform an integrated evidence, provenance, syntax and integrity
    audit of VP-01 through VP-06.

Safety and scope:
    - Does not import or execute previous VP scripts.
    - Uses Python standard library only.
    - Parses previous Python sources using ast.parse() only.
    - Does not rerun any previous verification tests.
    - Does not modify VP-01 through VP-06 evidence files.
    - Preserves BLOCKED and NOT_VERIFIABLE states.
    - Does not grant Architecture Approval or Coding Authorization.

Outputs:
    verification/vp07/VP-07_INTEGRATED_RESULTS.json
    verification/vp07/VP-07_EVIDENCE_REGISTER.md
    verification/vp07/VP-07_GAP_AND_RISK_REGISTER.md
    verification/vp07/VP-07_FINAL_VERIFICATION_REPORT.md
    verification/vp07/VP-07_SHA256_MANIFEST.json
"""

from __future__ import annotations

import ast
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


# ---------------------------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# ---------------------------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "verification" / "vp07"
SCRIPT_PATH = Path(__file__).resolve()

EXPECTED_IDS = {
    "VP-01": "HZN-TECH-002-VP-EV-001",
    "VP-02": "HZN-TECH-002-VP-EV-002",
    "VP-03": "HZN-TECH-002-VP-EV-003",
    "VP-04": "HZN-TECH-002-VP-EV-004",
    "VP-05": "HZN-TECH-002-VP-EV-005",
    "VP-06": "HZN-TECH-002-VP-EV-006",
}

REPORTS = {
    "VP-01": "verification/vp01/VP-01_PARAMETER_ARITHMETIC_EVIDENCE.md",
    "VP-02": "verification/vp02/VP-02_TENSOR_SHAPE_EVIDENCE.md",
    "VP-03": "verification/vp03/VP-03_GQA_ROPE_EVIDENCE.md",
    "VP-04": "verification/vp04/VP-04_NUMERICAL_STABILITY_EVIDENCE.md",
    "VP-05": "verification/vp05/VP-05_ATTENTION_KV_CACHE_EVIDENCE.md",
    "VP-06": "verification/vp06/VP-06_EVIDENCE_REPORT.md",
}

SOURCES = {
    "VP-01": [
        "verification/vp01/parameter_calculator.py",
    ],
    "VP-02": [
        "verification/vp02/tensor_shape_validation.py",
    ],
    "VP-03": [
        "verification/vp03/gqa_rope_validation.py",
    ],
    "VP-04": [
        "verification/vp04/rmsnorm_swiglu_validation.py",
        "verification/vp04/gradient_audit.py",
        "verification/vp04/bf16_error_audit.py",
    ],
    # VP-05 has no standalone source for its recorded 42-case inline batch.
    "VP-05": [],
    "VP-06": [
        "verification/vp06/vp06_framework_kernel_audit.py",
    ],
}

VP06_JSON = "verification/vp06/VP-06_RUNTIME_RESULTS.json"

OUTPUT_NAMES = [
    "VP-07_INTEGRATED_RESULTS.json",
    "VP-07_EVIDENCE_REGISTER.md",
    "VP-07_GAP_AND_RISK_REGISTER.md",
    "VP-07_FINAL_VERIFICATION_REPORT.md",
    "VP-07_SHA256_MANIFEST.json",
]

ALLOWED_STATUSES = {
    "PASS",
    "FAIL",
    "BLOCKED",
    "NOT_VERIFIABLE",
}


# ---------------------------------------------------------------------
# 2. GENERAL UTILITIES
# ---------------------------------------------------------------------

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()

    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def read_text(relative_path: str) -> str | None:
    path = ROOT / relative_path

    if not path.is_file():
        return None

    return path.read_text(encoding="utf-8")


def normalize_text(text: str) -> str:
    """Normalize whitespace for robust evidence phrase matching."""
    return re.sub(r"\s+", " ", text).strip()


def add_check(
    checks: list,
    check_id: str,
    status: str,
    detail: str,
    evidence: str | None = None,
) -> None:
    checks.append({
        "check_id": check_id,
        "status": status,
        "detail": detail,
        "evidence": evidence,
    })


def extract_field(text: str, label: str) -> str | None:
    pattern = (
        rf"(?im)^\s*[-*]?\s*{re.escape(label)}\s*:\s*(.+?)\s*$"
    )
    match = re.search(pattern, text)

    return match.group(1).strip() if match else None


def markdown_table(rows: list, headers: list[str]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]

    for row in rows:
        safe = [
            str(value).replace("|", r"\|").replace("\n", " ")
            for value in row
        ]
        lines.append("| " + " | ".join(safe) + " |")

    return "\n".join(lines)


# ---------------------------------------------------------------------
# 3. GIT METADATA — READ ONLY
# ---------------------------------------------------------------------

def git_metadata() -> dict:
    result = {
        "commit_sha": None,
        "working_tree": "NOT_VERIFIABLE",
        "detail": None,
    }

    try:
        commit = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )

        result["commit_sha"] = commit.stdout.strip()

        status = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )

        result["working_tree"] = (
            "CLEAN" if not status.stdout.strip() else "DIRTY"
        )

    except (subprocess.SubprocessError, OSError) as exc:
        result["detail"] = str(exc)

    return result


# ---------------------------------------------------------------------
# 4. REPORT PRESENCE AND METADATA AUDIT
# ---------------------------------------------------------------------

def audit_report(vp: str, checks: list) -> dict:
    relative = REPORTS[vp]
    path = ROOT / relative
    content = read_text(relative)

    result = {
        "vp": vp,
        "report_path": relative,
        "report_present": path.is_file(),
        "document_id": None,
        "recorded_status": None,
        "source_paths": SOURCES[vp],
    }

    if content is None:
        add_check(
            checks,
            f"{vp}-REPORT-01",
            "FAIL",
            "Required evidence report is missing or unreadable.",
            relative,
        )
        return result

    add_check(
        checks,
        f"{vp}-REPORT-01",
        "PASS",
        "Evidence report exists and is readable.",
        relative,
    )

    expected_id = EXPECTED_IDS[vp]
    id_present = expected_id in content

    if id_present:
        result["document_id"] = expected_id

    add_check(
        checks,
        f"{vp}-META-01",
        "PASS" if id_present else "FAIL",
        (
            "Expected evidence document ID found."
            if id_present
            else "Expected evidence document ID not found."
        ),
        relative,
    )

    status = extract_field(content, "Status")

    if status is None:
        status = extract_field(
            content, "Overall CPU smoke-test result"
        )

    result["recorded_status"] = status

    if status is None:
        add_check(
            checks,
            f"{vp}-META-02",
            "NOT_VERIFIABLE",
            "A recognizable report status field was not found.",
            relative,
        )
    elif re.search(r"\bPASS\b", status, re.IGNORECASE):
        add_check(
            checks,
            f"{vp}-META-02",
            "PASS",
            f"Recorded report status: {status}",
            relative,
        )
    else:
        add_check(
            checks,
            f"{vp}-META-02",
            "NOT_VERIFIABLE",
            f"Status requires manual interpretation: {status}",
            relative,
        )

    return result


# ---------------------------------------------------------------------
# 5. SOURCE PRESENCE AND SYNTAX AUDIT
# ---------------------------------------------------------------------

def audit_source_files(checks: list) -> list:
    manifest = []

    for vp, files in SOURCES.items():

        if not files:
            add_check(
                checks,
                f"{vp}-SRC-01",
                "NOT_VERIFIABLE",
                (
                    "No standalone source artifact is recorded for this "
                    "verification group. This is a provenance limitation; "
                    "it does not prove that the reported test did not run."
                ),
                REPORTS[vp],
            )
            continue

        for relative in files:
            path = ROOT / relative

            item = {
                "package": vp,
                "path": relative,
                "present": path.is_file(),
                "syntax_status": "NOT_VERIFIABLE",
                "sha256": None,
            }

            if not path.is_file():
                item["syntax_status"] = "FAIL"

                add_check(
                    checks,
                    f"{vp}-SRC-{len(manifest) + 1:02d}",
                    "FAIL",
                    "Expected Python source file is missing.",
                    relative,
                )

                manifest.append(item)
                continue

            try:
                source = path.read_text(encoding="utf-8")

                # AST parsing only. This does not execute the source.
                ast.parse(source, filename=relative)

                item["syntax_status"] = "PASS"
                item["sha256"] = sha256_file(path)

                add_check(
                    checks,
                    f"{vp}-SRC-{len(manifest) + 1:02d}",
                    "PASS",
                    (
                        "Source exists and AST syntax parsing succeeded. "
                        "The source was not executed."
                    ),
                    relative,
                )

            except (SyntaxError, UnicodeDecodeError) as exc:
                item["syntax_status"] = "FAIL"

                add_check(
                    checks,
                    f"{vp}-SRC-{len(manifest) + 1:02d}",
                    "FAIL",
                    f"Source syntax or encoding error: {exc}",
                    relative,
                )

            manifest.append(item)

    return manifest


# ---------------------------------------------------------------------
# 6. ENVIRONMENT MATRIX — EXTRACT ONLY DISCLOSED INFORMATION
# ---------------------------------------------------------------------

def audit_environment_matrix() -> dict:
    matrix = {}

    labels = {
        "python": ["Python Version", "Python"],
        "pytorch": ["PyTorch"],
        "numpy": ["NumPy"],
        "device": ["Device"],
        "cuda": ["CUDA Available", "CUDA available", "CUDA"],
        "workspace": ["Workspace"],
    }

    for vp, relative in REPORTS.items():
        content = read_text(relative)

        entry = {
            "report_path": relative,
            "python": None,
            "pytorch": None,
            "numpy": None,
            "device": None,
            "cuda": None,
            "workspace": None,
        }

        if content is not None:
            for key, possible_labels in labels.items():
                for label in possible_labels:
                    value = extract_field(content, label)

                    if value is not None:
                        entry[key] = value
                        break

        matrix[vp] = entry

    return matrix


# ---------------------------------------------------------------------
# 7. VP-04 TEST COUNT OVERLAP DISCLOSURE
# ---------------------------------------------------------------------

def audit_vp04(checks: list) -> dict:
    content = read_text(REPORTS["VP-04"])

    result = {
        "overlap_disclosure": "NOT_VERIFIABLE",
    }

    if content is None:
        add_check(
            checks,
            "VP04-OVERLAP-01",
            "NOT_VERIFIABLE",
            "VP-04 report is unavailable.",
            REPORTS["VP-04"],
        )
        return result

    normalized = normalize_text(content)

    expected_phrase = (
        "The counts must not be interpreted as 29 unique test cases."
    )

    if expected_phrase.lower() in normalized.lower():
        result["overlap_disclosure"] = "PRESENT"

        add_check(
            checks,
            "VP04-OVERLAP-01",
            "PASS",
            (
                "The report explicitly discloses that the suite counts "
                "must not be interpreted as 29 unique test cases."
            ),
            REPORTS["VP-04"],
        )
    else:
        add_check(
            checks,
            "VP04-OVERLAP-01",
            "NOT_VERIFIABLE",
            "The exact test-count overlap disclosure was not located.",
            REPORTS["VP-04"],
        )

    return result


# ---------------------------------------------------------------------
# 8. VP-05 PROVENANCE AND HEAD-DIMENSION AUDIT
# ---------------------------------------------------------------------

def audit_vp05(checks: list) -> dict:
    content = read_text(REPORTS["VP-05"])

    result = {
        "inline_batch_source": "NOT_VERIFIABLE",
        "raw_machine_log": "NOT_VERIFIABLE",
        "reported_42_case_result": "NOT_VERIFIABLE",
        "head_dimension_16": "NOT_VERIFIABLE",
        "head_dimension_128_integration": "NOT_VERIFIABLE",
    }

    if content is None:
        add_check(
            checks,
            "VP05-REPORT-01",
            "NOT_VERIFIABLE",
            "VP-05 report is unavailable.",
            REPORTS["VP-05"],
        )
        return result

    normalized = normalize_text(content).lower()

    source_gap = (
        "source was not saved as a standalone .py file" in normalized
    )

    raw_log_gap = (
        "no raw machine-readable execution log was retained" in normalized
    )

    result["inline_batch_source"] = (
        "NOT RETAINED — DISCLOSED GAP"
        if source_gap else "NOT_VERIFIABLE"
    )

    result["raw_machine_log"] = (
        "NOT RETAINED — DISCLOSED GAP"
        if raw_log_gap else "NOT_VERIFIABLE"
    )

    provenance_ok = source_gap and raw_log_gap

    add_check(
        checks,
        "VP05-PROV-01",
        "PASS" if provenance_ok else "NOT_VERIFIABLE",
        (
            "Report explicitly records that the 42-case inline source "
            "and raw machine-readable log were not retained."
            if provenance_ok
            else "Could not reliably confirm both VP-05 provenance gaps."
        ),
        REPORTS["VP-05"],
    )

    batch_match = re.search(
        r"Total test cases:\s*42.*?PASS:\s*42.*?FAIL:\s*0",
        content,
        re.IGNORECASE | re.DOTALL,
    )

    if batch_match:
        result["reported_42_case_result"] = (
            "42 PASS / 0 FAIL — REPORT CLAIM ONLY"
        )

    add_check(
        checks,
        "VP05-BATCH-01",
        "PASS" if batch_match else "NOT_VERIFIABLE",
        (
            "The report records 42 PASS and 0 FAIL. This is a "
            "report-level claim, not independently reproducible "
            "execution evidence."
            if batch_match
            else "The 42 PASS / 0 FAIL statement was not located."
        ),
        REPORTS["VP-05"],
    )

    dim16 = (
        "tested synthetic head dimension was 16" in normalized
        and "batch used synthetic head dimension 16" in normalized
    )

    result["head_dimension_16"] = (
        "DISCLOSED" if dim16 else "NOT_VERIFIABLE"
    )

    add_check(
        checks,
        "VP05-DIM-01",
        "PASS" if dim16 else "NOT_VERIFIABLE",
        (
            "The report discloses synthetic head dimension 16."
            if dim16
            else "Head-dimension-16 disclosure was not fully confirmed."
        ),
        REPORTS["VP-05"],
    )

    dim128 = (
        "actual head-dimension-128 verification is not established"
        in normalized
        or "actual candidate head-dimension-128 integration is not "
           "established" in normalized
    )

    result["head_dimension_128_integration"] = (
        "NOT ESTABLISHED — DISCLOSED LIMITATION"
        if dim128 else "NOT_VERIFIABLE"
    )

    add_check(
        checks,
        "VP05-DIM-02",
        "PASS" if dim128 else "NOT_VERIFIABLE",
        (
            "The report explicitly states that Candidate "
            "head-dimension-128 integration is not established."
            if dim128
            else "The dimension-128 limitation was not reliably located."
        ),
        REPORTS["VP-05"],
    )

    return result


# ---------------------------------------------------------------------
# 9. VP-06 JSON, TEST ID, STATUS, COUNTER AND REPORT RECONCILIATION
# ---------------------------------------------------------------------

def audit_vp06(checks: list) -> dict:
    json_text = read_text(VP06_JSON)
    report_text = read_text(REPORTS["VP-06"])

    result = {
        "json_valid": False,
        "test_ids_unique": False,
        "test_ids_expected": False,
        "status_values_valid": False,
        "counters_consistent": False,
        "cuda_consistent": False,
        "report_json_row_consistency": "NOT_VERIFIABLE",
        "source_test_id_presence": "NOT_VERIFIABLE",
    }

    if json_text is None:
        add_check(
            checks,
            "VP06-JSON-01",
            "FAIL",
            "VP-06 runtime JSON is missing or unreadable.",
            VP06_JSON,
        )
        return result

    try:
        data = json.loads(json_text)
        result["json_valid"] = True

        add_check(
            checks,
            "VP06-JSON-01",
            "PASS",
            "VP-06 runtime JSON parses successfully.",
            VP06_JSON,
        )

    except json.JSONDecodeError as exc:
        add_check(
            checks,
            "VP06-JSON-01",
            "FAIL",
            f"VP-06 JSON parsing failed: {exc}",
            VP06_JSON,
        )
        return result

    expected_ids = {
        "VP06-ENV-01",
        "VP06-API-01",
        "VP06-KRN-01",
        "VP06-KRN-02",
        "VP06-DTYPE-01",
        "VP06-AUTO-01",
        "VP06-GPU-01",
    }

    records = data.get("results")

    if not isinstance(records, list):
        records = []

    valid_records = [
        record for record in records if isinstance(record, dict)
    ]

    ids = [record.get("test_id") for record in valid_records]

    result["test_ids_unique"] = (
        len(ids) == len(set(ids))
        and len(ids) == len(records)
    )

    result["test_ids_expected"] = (
        set(ids) == expected_ids and len(ids) == 7
    )

    add_check(
        checks,
        "VP06-JSON-02",
        "PASS" if result["test_ids_unique"] else "FAIL",
        (
            "VP-06 test IDs are unique."
            if result["test_ids_unique"]
            else "Duplicate or malformed VP-06 test IDs detected."
        ),
        VP06_JSON,
    )

    add_check(
        checks,
        "VP06-JSON-03",
        "PASS" if result["test_ids_expected"] else "FAIL",
        (
            "Exactly the seven expected VP-06 test IDs are present."
            if result["test_ids_expected"]
            else f"Expected {sorted(expected_ids)}; found {sorted(ids)}."
        ),
        VP06_JSON,
    )

    statuses = [
        record.get("status") for record in valid_records
    ]

    result["status_values_valid"] = (
        len(statuses) == len(records)
        and all(status in ALLOWED_STATUSES for status in statuses)
    )

    add_check(
        checks,
        "VP06-JSON-04",
        "PASS" if result["status_values_valid"] else "FAIL",
        (
            "All VP-06 records use recognized status values."
            if result["status_values_valid"]
            else "Missing or unrecognized VP-06 status detected."
        ),
        VP06_JSON,
    )

    calculated = {
        "pass_count": statuses.count("PASS"),
        "fail_count": statuses.count("FAIL"),
        "blocked_count": statuses.count("BLOCKED"),
    }

    result["counters_consistent"] = (
        all(data.get(key) == value for key, value in calculated.items())
        and sum(calculated.values()) == len(records)
    )

    add_check(
        checks,
        "VP06-JSON-05",
        "PASS" if result["counters_consistent"] else "FAIL",
        (
            f"Calculated counters: {calculated}; "
            f"recorded counters: "
            f"PASS={data.get('pass_count')}, "
            f"FAIL={data.get('fail_count')}, "
            f"BLOCKED={data.get('blocked_count')}."
        ),
        VP06_JSON,
    )

    gpu_records = [
        record for record in valid_records
        if record.get("test_id") == "VP06-GPU-01"
    ]

    result["cuda_consistent"] = (
        data.get("cuda_available") is False
        and len(gpu_records) == 1
        and gpu_records[0].get("status") == "BLOCKED"
    )

    add_check(
        checks,
        "VP06-CUDA-01",
        "PASS" if result["cuda_consistent"] else "FAIL",
        (
            "CUDA unavailable and VP06-GPU-01 BLOCKED are consistent."
            if result["cuda_consistent"]
            else "CUDA availability and GPU test status are inconsistent."
        ),
        VP06_JSON,
    )

    # Row-level reconciliation:
    # Each test ID and its corresponding status must appear in the
    # same Markdown table row. A status elsewhere is not sufficient.
    if report_text is None:
        add_check(
            checks,
            "VP06-RECON-01",
            "NOT_VERIFIABLE",
            "VP-06 report is unavailable for JSON reconciliation.",
            REPORTS["VP-06"],
        )
    else:
        row_checks = []

        for record in valid_records:
            test_id = str(record.get("test_id"))
            status = str(record.get("status"))

            row_pattern = (
                rf"(?m)^\|\s*{re.escape(test_id)}\s*\|"
                rf"[^\r\n]*?\|\s*{re.escape(status)}\s*\|"
            )

            row_checks.append(
                re.search(row_pattern, report_text) is not None
            )

        row_consistent = (
            len(row_checks) == len(records)
            and all(row_checks)
        )

        result["report_json_row_consistency"] = (
            "PASS" if row_consistent else "FAIL"
        )

        add_check(
            checks,
            "VP06-RECON-01",
            "PASS" if row_consistent else "FAIL",
            (
                "Every VP-06 JSON Test ID and Status matches within "
                "the corresponding report table row."
                if row_consistent
                else "At least one JSON Test ID/Status pair does not "
                     "match its corresponding report table row."
            ),
            REPORTS["VP-06"],
        )

    # Verify that the retained VP-06 source contains all expected IDs.
    source_path = ROOT / SOURCES["VP-06"][0]

    if source_path.is_file():
        source_text = source_path.read_text(encoding="utf-8")

        source_ids_present = all(
            test_id in source_text for test_id in expected_ids
        )

        result["source_test_id_presence"] = (
            "PASS" if source_ids_present else "FAIL"
        )

        add_check(
            checks,
            "VP06-SOURCE-ID-01",
            "PASS" if source_ids_present else "FAIL",
            (
                "All expected VP-06 Test ID strings are present in "
                "the retained source."
                if source_ids_present
                else "One or more expected Test ID strings are absent "
                     "from the retained VP-06 source."
            ),
            SOURCES["VP-06"][0],
        )
    else:
        add_check(
            checks,
            "VP06-SOURCE-ID-01",
            "NOT_VERIFIABLE",
            "VP-06 source file is unavailable.",
            SOURCES["VP-06"][0],
        )

    return result


# ---------------------------------------------------------------------
# 10. OVERALL STATUS
# ---------------------------------------------------------------------

def determine_overall(checks: list) -> str:
    statuses = [item["status"] for item in checks]

    if "FAIL" in statuses:
        return "FAIL"

    if "BLOCKED" in statuses or "NOT_VERIFIABLE" in statuses:
        return "PASS_WITH_BLOCKERS"

    return "PASS"


# ---------------------------------------------------------------------
# 11. REPORT GENERATION
# ---------------------------------------------------------------------

def generate_evidence_register(
    timestamp: str,
    overall: str,
    report_results: dict,
    source_manifest: list,
) -> str:

    report_rows = []

    for vp, item in report_results.items():
        report_rows.append([
            vp,
            item["report_path"],
            item["document_id"] or "NOT VERIFIED",
            item["recorded_status"] or "NOT EXTRACTED",
        ])

    source_rows = [
        [
            item["package"],
            item["path"],
            item["present"],
            item["syntax_status"],
            item["sha256"] or "NOT AVAILABLE",
        ]
        for item in source_manifest
    ]

    return (
        "# HORIZEN V1 — VP-07 Evidence Register\n\n"
        "- Document ID: HZN-TECH-002-VP-EV-007\n"
        "- Version: 1.0\n"
        f"- Generated UTC: {timestamp}\n"
        f"- Overall Audit Status: {overall}\n\n"
        "## VP-01 to VP-06 Report Register\n\n"
        + markdown_table(
            report_rows,
            ["Package", "Report Path", "Document ID", "Recorded Status"],
        )
        + "\n\n## Source Traceability Register\n\n"
        + markdown_table(
            source_rows,
            [
                "Package",
                "Source Path",
                "Present",
                "AST Syntax",
                "SHA-256",
            ],
        )
        + "\n\n"
        "AST syntax parsing does not execute source files and does not "
        "independently reproduce their historical runtime results.\n"
    )


def generate_gap_register() -> str:
    rows = [
        [
            "VP-05",
            "42-case inline source not retained",
            "Reproducibility / provenance gap",
            "OPEN",
        ],
        [
            "VP-05",
            "Synthetic head dimension 16 used in the recorded batch",
            "Candidate head-dimension-128 integration not established",
            "OPEN",
        ],
        [
            "VP-06",
            "CUDA unavailable; GPU verification BLOCKED",
            "GPU compatibility not verified",
            "BLOCKED",
        ],
        [
            "VP-01 to VP-06",
            "Recorded Python environments differ",
            "Cross-environment comparability limitation",
            "DISCLOSED",
        ],
        [
            "VP-01",
            "Device information not disclosed in its report",
            "Environment detail gap",
            "NOT DISCLOSED",
        ],
        [
            "All",
            "No full 7B training or production-scale proof",
            "Outside current verification scope",
            "OPEN",
        ],
    ]

    return (
        "# HORIZEN V1 — VP-07 Gap and Risk Register\n\n"
        "- Document ID: HZN-TECH-002-VP-EV-007\n"
        "- Version: 1.0\n\n"
        + markdown_table(
            rows,
            ["Package", "Gap / Risk", "Impact", "State"],
        )
        + "\n\n"
        "The listed gaps are not converted into PASS results.\n"
    )


def generate_final_report(
    timestamp: str,
    overall: str,
    summary: dict,
    git_info: dict,
) -> str:

    summary_rows = [
        [key, value] for key, value in summary.items()
    ]

    return (
        "# HORIZEN V1 — VP-07 Final Verification Report\n\n"
        "## 1. Identification\n\n"
        "- Document ID: HZN-TECH-002-VP-EV-007\n"
        "- Version: 1.0\n"
        f"- Recorded UTC: {timestamp}\n"
        "- Scope: Integrated evidence audit of VP-01 through VP-06\n\n"
        "## 2. Overall Result\n\n"
        f"**{overall}**\n\n"
        + markdown_table(summary_rows, ["Status", "Count"])
        + "\n\n## 3. Audit Method\n\n"
        "- Checked report presence and document identifiers.\n"
        "- Checked source presence and Python AST syntax only.\n"
        "- Did not import or execute prior VP scripts.\n"
        "- Checked VP-04 test-count overlap disclosure.\n"
        "- Checked VP-05 inline-batch provenance and dimension limits.\n"
        "- Reconciled VP-06 JSON IDs, statuses, counters and CUDA state.\n"
        "- Performed VP-06 report/JSON row-level reconciliation.\n"
        "- Extracted environment information from available reports.\n"
        "- Recorded input, output and script SHA-256 values separately.\n\n"
        "## 4. Important Evidence Limitations\n\n"
        "- VP-05's 42 PASS / 0 FAIL is a report-level claim. "
        "Its standalone inline source and raw machine-readable log "
        "were not retained.\n"
        "- VP-05's recorded batch used synthetic head dimension 16. "
        "Candidate head-dimension-128 integration is not established.\n"
        "- VP-06 GPU verification remains BLOCKED because CUDA "
        "was unavailable.\n"
        "- CPU prototype evidence does not establish full Transformer "
        "correctness, production performance or 7B training feasibility.\n\n"
        "## 5. Governance\n\n"
        "- HZN-TECH-002: OPEN.\n"
        "- Architecture Approval: NOT GRANTED.\n"
        "- Native Model Coding Authorization: NOT GRANTED.\n\n"
        "## 6. Git Metadata\n\n"
        f"- Commit SHA: {git_info['commit_sha'] or 'NOT VERIFIABLE'}\n"
        f"- Working Tree: {git_info['working_tree']}\n\n"
        "## 7. Reproducibility\n\n"
        "- Input and output SHA-256 values are recorded in "
        "`VP-07_SHA256_MANIFEST.json`.\n"
        "- The script's own SHA-256 is recorded in the manifest.\n"
        "- The manifest does not hash itself.\n"
        "- Previous VP tests are not rerun by this audit.\n"
    )


# ---------------------------------------------------------------------
# 12. MAIN AUDIT PIPELINE
# ---------------------------------------------------------------------

def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    checks = []
    report_results = {}

    # Audit all six evidence reports.
    for vp in EXPECTED_IDS:
        report_results[vp] = audit_report(vp, checks)

    # Audit source presence and syntax without execution.
    source_manifest = audit_source_files(checks)

    # Specialized audits.
    vp04_result = audit_vp04(checks)
    vp05_result = audit_vp05(checks)
    vp06_result = audit_vp06(checks)

    # Extract only environment information explicitly disclosed.
    environment_matrix = audit_environment_matrix()

    # Capture Git metadata before generating output files.
    git_info = git_metadata()

    overall = determine_overall(checks)
    timestamp = utc_now()

    summary = {
        "PASS": sum(c["status"] == "PASS" for c in checks),
        "FAIL": sum(c["status"] == "FAIL" for c in checks),
        "BLOCKED": sum(c["status"] == "BLOCKED" for c in checks),
        "NOT_VERIFIABLE": sum(
            c["status"] == "NOT_VERIFIABLE" for c in checks
        ),
    }

    results = {
        "document_id": "HZN-TECH-002-VP-EV-007",
        "verification": "VP-07 Integrated Evidence Audit",
        "version": "1.0",
        "timestamp_utc": timestamp,
        "overall_status": overall,
        "scope": (
            "Integrated report, source-presence, syntax, provenance "
            "and consistency audit. Previous VP tests were not rerun."
        ),
        "governance": {
            "hzn_tech_002": "OPEN",
            "architecture_approval": "NOT GRANTED",
            "native_model_coding_authorization": "NOT GRANTED",
        },
        "reports": report_results,
        "source_manifest": source_manifest,
        "environment_matrix": environment_matrix,
        "vp04_overlap_audit": vp04_result,
        "vp05_provenance_and_dimension_audit": vp05_result,
        "vp06_integrity_audit": vp06_result,
        "git_metadata": git_info,
        "check_summary": summary,
        "checks": checks,
    }

    results_path = OUT_DIR / "VP-07_INTEGRATED_RESULTS.json"
    evidence_path = OUT_DIR / "VP-07_EVIDENCE_REGISTER.md"
    gap_path = OUT_DIR / "VP-07_GAP_AND_RISK_REGISTER.md"
    final_path = OUT_DIR / "VP-07_FINAL_VERIFICATION_REPORT.md"
    manifest_path = OUT_DIR / "VP-07_SHA256_MANIFEST.json"

    # Write primary audit outputs.
    results_path.write_text(
        json.dumps(results, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    evidence_path.write_text(
        generate_evidence_register(
            timestamp,
            overall,
            report_results,
            source_manifest,
        ),
        encoding="utf-8",
    )

    gap_path.write_text(
        generate_gap_register(),
        encoding="utf-8",
    )

    final_path.write_text(
        generate_final_report(
            timestamp,
            overall,
            summary,
            git_info,
        ),
        encoding="utf-8",
    )

    # Build input hash list from existing files only.
    input_relative_paths = (
        list(REPORTS.values())
        + [VP06_JSON]
        + [
            path
            for package_files in SOURCES.values()
            for path in package_files
        ]
    )

    input_paths = sorted({
        ROOT / relative
        for relative in input_relative_paths
        if (ROOT / relative).is_file()
    })

    output_paths = [
        results_path,
        evidence_path,
        gap_path,
        final_path,
    ]

    manifest = {
        "document_id": "HZN-TECH-002-VP-EV-007-MANIFEST",
        "version": "1.0",
        "generated_utc": utc_now(),
        "script": {
            "path": str(SCRIPT_PATH.relative_to(ROOT)),
            "sha256": sha256_file(SCRIPT_PATH),
        },
        "inputs": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in input_paths
        },
        "outputs": {
            str(path.relative_to(ROOT)): sha256_file(path)
            for path in output_paths
        },
        "git": git_info,
        "note": (
            "The manifest hashes the script, existing input files and "
            "primary generated outputs. It does not hash itself."
        ),
    }

    manifest_path.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )

    # Final console summary.
    print("=" * 72)
    print("HORIZEN V1 — VP-07 INTEGRATED EVIDENCE AUDIT v1.0")
    print("=" * 72)
    print(f"Overall Status : {overall}")
    print(f"PASS           : {summary['PASS']}")
    print(f"FAIL           : {summary['FAIL']}")
    print(f"BLOCKED        : {summary['BLOCKED']}")
    print(f"NOT_VERIFIABLE : {summary['NOT_VERIFIABLE']}")
    print("-" * 72)
    print("Generated files:")

    for name in OUTPUT_NAMES:
        print(f" - verification/vp07/{name}")

    print("-" * 72)
    print("Previous VP test scripts were NOT executed.")
    print("Only source AST syntax parsing was performed.")
    print("=" * 72)

    # A FAIL returns non-zero. PASS_WITH_BLOCKERS is a valid audit
    # outcome because disclosed limitations are not execution failures.
    return 1 if overall == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
