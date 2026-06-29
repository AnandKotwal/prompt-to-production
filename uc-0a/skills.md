skills:

* name: classify_complaint
  description: >
  Classifies a single citizen complaint into a predefined category,
  assigns a priority level, generates a reason, and flags ambiguous cases.

  input: >
  A dictionary representing one CSV row containing complaint_id and
  complaint description text.

  output: >
  A dictionary with keys:
  complaint_id, category, priority, reason, and flag.

  error_handling: >
  If the complaint description is missing, invalid, or ambiguous,
  return category as Other, set flag to NEEDS_REVIEW, and provide
  an explanatory reason.

* name: batch_classify
  description: >
  Reads all complaint rows from an input CSV file, applies
  classify_complaint to each row, and writes the results to an
  output CSV file.

  input: >
  Input CSV file path containing complaint records.

  output: >
  Output CSV file containing complaint_id, category, priority,
  reason, and flag for every complaint.

  error_handling: >
  The batch process must continue even if individual rows fail.
  Failed rows should be written with category Other,
  flag NEEDS_REVIEW, and an error reason.
