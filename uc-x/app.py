"""Policy question answering CLI for the UC-X workspace."""

from __future__ import annotations

import argparse
import re
from pathlib import Path
from typing import Dict, List, Tuple

REFUSAL_TEMPLATE = (
    "This question is not covered in the available policy documents "
    "(policy_hr_leave.txt, policy_it_acceptable_use.txt, policy_finance_reimbursement.txt). "
    "Please contact the relevant team for guidance."
)

EXPECTED_DOCUMENTS = [
    "policy_hr_leave.txt",
    "policy_it_acceptable_use.txt",
    "policy_finance_reimbursement.txt",
]

SECTION_BOOSTERS = {
    "policy_hr_leave.txt": {
        "2.6": ["carry forward", "unused annual leave", "forfeited", "following calendar year"],
        "5.2": ["leave without pay", "department head", "hr director", "approval"],
    },
    "policy_it_acceptable_use.txt": {
        "2.3": ["install", "software", "written approval", "it department"],
        "3.1": ["personal devices", "personal device", "email", "self-service portal"],
    },
    "policy_finance_reimbursement.txt": {
        "3.1": ["home office equipment allowance", "work from home", "allowance"],
        "2.6": ["meal receipts", "da", "daily allowance", "same day"],
    },
}


def normalize(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def parse_sections(path: Path) -> Dict[str, str]:
    text = path.read_text(encoding="utf-8")
    sections: Dict[str, str] = {}
    current_section: str | None = None
    current_lines: List[str] = []

    for line in text.splitlines():
        match = re.match(r"^\s*(\d+\.\d+)\s", line)
        if match:
            if current_section is not None:
                sections[current_section] = "\n".join(current_lines).strip()
            current_section = match.group(1)
            current_lines = [line]
        elif current_section is not None:
            current_lines.append(line)

    if current_section is not None:
        sections[current_section] = "\n".join(current_lines).strip()

    return sections


def retrieve_documents(data_dir: str | Path | None = None) -> Dict[str, Dict[str, str]]:
    base_dir = Path(data_dir) if data_dir is not None else Path(__file__).resolve().parent.parent / "data" / "policy-documents"
    documents: Dict[str, Dict[str, str]] = {}

    for filename in EXPECTED_DOCUMENTS:
        path = base_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Missing policy document: {filename}")
        documents[filename] = parse_sections(path)

    return documents


def score_section(question: str, doc_name: str, section_id: str, section_text: str) -> int:
    q_tokens = set(normalize(question).split())
    s_tokens = set(normalize(section_text).split())
    score = len(q_tokens & s_tokens)

    for phrase in SECTION_BOOSTERS.get(doc_name, {}).get(section_id, []):
        if normalize(phrase) in normalize(question):
            score += 4

    if doc_name == "policy_hr_leave.txt" and section_id == "2.6":
        if "carry" in q_tokens and "forward" in q_tokens:
            score += 3
    if doc_name == "policy_it_acceptable_use.txt" and section_id == "2.3":
        if "install" in q_tokens:
            score += 3
    if doc_name == "policy_finance_reimbursement.txt" and section_id == "3.1":
        if "allowance" in q_tokens or "home office" in normalize(question):
            score += 3

    return score


def answer_question(question: str, documents: Dict[str, Dict[str, str]]) -> str:
    if not question.strip():
        return REFUSAL_TEMPLATE

    ranked: List[Tuple[int, str, str, str]] = []
    for doc_name, sections in documents.items():
        for section_id, section_text in sections.items():
            score = score_section(question, doc_name, section_id, section_text)
            if score > 0:
                ranked.append((score, doc_name, section_id, section_text))

    ranked.sort(key=lambda item: item[0], reverse=True)
    if not ranked:
        return REFUSAL_TEMPLATE

    best_score = ranked[0][0]
    top_matches = [match for match in ranked if match[0] >= best_score]

    if len(top_matches) > 1 and any(match[0] >= best_score for match in ranked[1:]):
        if len({match[1] for match in top_matches}) > 1:
            return REFUSAL_TEMPLATE

    best_score, doc_name, section_id, section_text = ranked[0]
    if best_score < 2:
        return REFUSAL_TEMPLATE

    snippet = section_text.replace("\n", " ").strip()
    if len(snippet) > 220:
        snippet = snippet[:217] + "..."
    return f"According to {doc_name} section {section_id}: {snippet}"


def run_cli(question: str | None = None, data_dir: str | Path | None = None) -> None:
    documents = retrieve_documents(data_dir)
    if question is not None:
        print(answer_question(question, documents))
        return

    print("UC-X Policy Assistant")
    print("Type a question about company policy. Type 'quit' to exit.")
    while True:
        try:
            user_input = input("> ").strip()
        except EOFError:
            break

        if not user_input or user_input.lower() in {"quit", "exit"}:
            break
        print(answer_question(user_input, documents))


def main() -> None:
    parser = argparse.ArgumentParser(description="Ask policy questions from the supplied policy documents")
    parser.add_argument("--question", help="Answer a single question and exit")
    parser.add_argument("--data-dir", help="Directory containing the policy text files")
    args = parser.parse_args()
    run_cli(question=args.question, data_dir=args.data_dir)


if __name__ == "__main__":
    main()
