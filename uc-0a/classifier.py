import argparse
import csv
from typing import Dict

CATEGORY_KEYWORDS = {
    "Pothole": ["pothole", "hole in road"],
    "Flooding": ["flooding", "flood", "water on road", "waterlogged"],
    "Streetlight": ["streetlight", "lamp post", "light pole", "dark street"],
    "Waste": ["garbage", "trash", "waste", "dump", "bin", "rubbish"],
    "Noise": ["noise", "loud", "music", "shouting", "siren"],
    "Road Damage": ["road damage", "crack", "uneven road", "broken road", "damaged road"],
    "Heritage Damage": ["heritage", "monument", "historic", "statue", "archaeological"],
    "Heat Hazard": ["heat", "hot", "scald", "burn", "temperature"],
    "Drain Blockage": ["drain", "blocked", "clog", "sewage", "drainage"],
}

URGENT_KEYWORDS = {
    "injury", "child", "school", "hospital", "ambulance",
    "fire", "hazard", "fell", "collapse",
}

OUTPUT_FIELDS = ["complaint_id", "category", "priority", "reason", "flag"]


def classify_complaint(complaint_id: str, description: str) -> Dict[str, str]:
    description_text = description if isinstance(description, str) else ""
    if not description_text.strip():
        return {
            "complaint_id": complaint_id or "",
            "category": "Other",
            "priority": "Standard",
            "reason": "Complaint description is missing or invalid.",
            "flag": "NEEDS_REVIEW",
        }

    normalized_description = description_text.strip()
    lower_description = normalized_description.lower()

    matched_categories = []
    matched_terms = []
    for category, terms in CATEGORY_KEYWORDS.items():
        for term in terms:
            if term in lower_description:
                matched_categories.append(category)
                matched_terms.append(term)
                break

    if len(matched_categories) == 1:
        category = matched_categories[0]
        flag = ""
        reason = (
            f"Complaint description mentions '{matched_terms[0]}' which supports "
            f"the category {category}."
        )
    elif len(matched_categories) > 1:
        category = "Other"
        flag = "NEEDS_REVIEW"
        reason = (
            f"Complaint description mentions {', '.join(repr(t) for t in sorted(set(matched_terms)))} "
            "from multiple categories and is therefore ambiguous."
        )
    else:
        category = "Other"
        flag = "NEEDS_REVIEW"
        reason = "Complaint description does not contain any category keyword and is set to Other."

    priority = "Urgent" if any(keyword in lower_description for keyword in URGENT_KEYWORDS) else "Standard"

    return {
        "complaint_id": complaint_id or "",
        "category": category,
        "priority": priority,
        "reason": reason,
        "flag": flag,
    }


def batch_classify(input_csv_path: str, output_csv_path: str) -> None:
    with open(input_csv_path, newline="", encoding="utf-8") as infile, \
            open(output_csv_path, "w", newline="", encoding="utf-8") as outfile:
        reader = csv.DictReader(infile)
        writer = csv.DictWriter(outfile, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()

        for row in reader:
            complaint_id = row.get("complaint_id", "").strip()
            description = row.get("description", "")
            try:
                result = classify_complaint(complaint_id, description)
            except Exception as exc:
                result = {
                    "complaint_id": complaint_id,
                    "category": "Other",
                    "priority": "Standard",
                    "reason": f"Failed to classify complaint due to error: {exc}",
                    "flag": "NEEDS_REVIEW",
                }
            writer.writerow(result)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Classify municipal complaints.")
    parser.add_argument("--input", required=True, help="Input CSV file path.")
    parser.add_argument("--output", required=True, help="Output CSV file path.")
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    batch_classify(args.input, args.output)