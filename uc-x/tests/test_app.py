import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import app


class PolicyAppTests(unittest.TestCase):
    def setUp(self):
        self.data_dir = Path(__file__).resolve().parents[1].parent / "data" / "policy-documents"
        self.documents = app.retrieve_documents(self.data_dir)

    def test_leave_carry_forward_answer(self):
        answer = app.answer_question("Can I carry forward unused annual leave?", self.documents)
        self.assertIn("policy_hr_leave.txt", answer)
        self.assertIn("section 2.6", answer)

    def test_personal_phone_question_refuses_blend(self):
        answer = app.answer_question("Can I use my personal phone for work files from home?", self.documents)
        self.assertIn("This question is not covered", answer)

    def test_finance_allowance_answer(self):
        answer = app.answer_question("What is the home office equipment allowance?", self.documents)
        self.assertIn("policy_finance_reimbursement.txt", answer)
        self.assertIn("section 3.1", answer)


if __name__ == "__main__":
    unittest.main()
