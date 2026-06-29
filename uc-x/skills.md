skills:

* name: retrieve_documents
  description: >
  Loads and indexes all policy documents by document name and
  section number for retrieval.

  input: >
  Three policy text files:
  policy_hr_leave.txt,
  policy_it_acceptable_use.txt,
  policy_finance_reimbursement.txt

  output: >
  Indexed policy content organized by document name and section number.

  error_handling: >
  If any document cannot be loaded, report the missing file and stop processing.

* name: answer_question
  description: >
  Searches indexed policy documents and returns either a
  single-source answer with citation or the refusal template.

  input: >
  User question and indexed policy documents.

  output: >
  Answer supported by exactly one source document and section citation,
  or the refusal template if no answer exists.

  error_handling: >
  If no matching policy section is found, return the refusal template.
  If answering requires combining multiple documents, refuse rather
  than blending information.
