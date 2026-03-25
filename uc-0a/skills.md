skills:
  - name: classify_complaint
    description: Classify a single citizen complaint row to accurately determine its category, priority, reason, and flag based on schema rules.
    input: A dictionary representing a single complaint row (must include complaint description).
    output: A dictionary containing the keys `complaint_id`, `category`, `priority`, `reason`, and `flag` with exactly formatted values.
    error_handling: Return the category "Other" with flag "NEEDS_REVIEW" and default priority if the input is malformed, invalid, or ambiguous.

  - name: batch_classify
    description: Read an input CSV of complaints, apply classify_complaint to each row safely, and write the classified results to an output CSV.
    input: Two strings representing file paths (input_path and output_path).
    output: A CSV file saved to output_path containing the classified rows.
    error_handling: Flag null rows, do not crash on bad rows, and ensure the process continues and produces output for valid rows even if some fail.
