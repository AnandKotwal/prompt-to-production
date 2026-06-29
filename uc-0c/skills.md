skills:

* name: load_dataset
  description: >
  Reads the budget CSV file, validates required columns,
  identifies null rows, and reports data quality issues.

  input: >
  CSV file containing ward budget information.

  output: >
  Validated dataset along with null count and details of rows
  containing missing actual_spend values.

  error_handling: >
  If required columns are missing or the file cannot be read,
  stop processing and return an error message.

* name: compute_growth
  description: >
  Computes period-over-period growth for a specific ward and
  category using the requested growth type.

  input: >
  Dataset, ward name, category name, and growth type.

  output: >
  Per-period growth table including actual spend, growth value,
  growth formula, and null flags.

  error_handling: >
  If ward, category, or growth type is missing, refuse computation.
  If actual_spend is null or previous value is null/zero,
  flag the row and do not compute growth.
