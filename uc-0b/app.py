"""
UC-0B app.py
Policy summarization while preserving meaning.
"""

import argparse
import re
from pathlib import Path


def retrieve_policy(input_path):
    """Reads policy text and extracts numbered clauses from an HR policy document."""
    path = Path(input_path)

    if not path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if not path.is_file():
        raise ValueError(f"Input path is not a file: {input_path}")

    try:
        content = path.read_text(encoding="utf-8")
    except Exception as exc:
        raise IOError(f"Unable to read input file: {exc}") from exc

    pattern = re.compile(r"(?m)^\s*(\d+\.\d+)\s+(.*?)(?=^\s*\d+\.\d+\s+|\Z)", re.DOTALL)
    matches = pattern.findall(content)

    if not matches:
        raise ValueError("No numbered clauses were found in the input document.")

    clauses = []
    for clause_number, clause_body in matches:
        clause_text = " ".join(clause_body.strip().split())
        clauses.append((clause_number.strip(), clause_text))

    return clauses


def summarize_policy(clauses):
    """Produces a compliant summary preserving all obligations, conditions, approvals, and restrictions."""
    if not clauses:
        raise ValueError("No clauses available to summarize.")

    summary_lines = [
        "Policy Summary",
        "Note: Every numbered clause is included exactly as extracted to preserve meaning and conditions.",
        ""
    ]

    for clause_number, text in clauses:
        if not text:
            summary_lines.append(
                f"Clause {clause_number}: [CLAUSE TEXT MISSING] MANUAL REVIEW REQUIRED"
            )
            continue

        summary_lines.append(f"Clause {clause_number}: {text}")

    return "\n".join(summary_lines)


def main():
    parser = argparse.ArgumentParser(description="UC-0B Policy Summarizer")
    parser.add_argument(
        "--input",
        required=True,
        help="Path to HR policy text file"
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to output summary file"
    )

    args = parser.parse_args()

    clauses = retrieve_policy(args.input)
    summary = summarize_policy(clauses)
    Path(args.output).write_text(summary, encoding="utf-8")
    print(f"Summary written to {args.output}")


if __name__ == "__main__":
    main()
