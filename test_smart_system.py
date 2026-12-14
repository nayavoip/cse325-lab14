"""Automated unit tests (unittest).

Tests marked [AI] were generated with AI assistance from the prompt in
Part C2 of the report and then reviewed. Tests marked [Manual] were
written/added by hand after reviewing the AI-generated set.
"""
import unittest
from datetime import date

from smart_system import (Course, ProbationPolicy, RegistrationService,
                          Student, Task, calculate_average,
                          filter_overdue_tasks,
                          pending_high_priority_tasks,
                          remaining_credit_hours)


def make_service():
    s = RegistrationService()
    s.add_course(Course("CSE101", "Programming Fundamentals", 3))
    s.add_course(Course("CSE201", "Data Structures", 3, prerequisite="CSE101"))
    s.add_course(Course("MTH101", "Calculus", 3))
    s.add_course(Course("PHY101", "Physics", 4))
    s.add_course(Course("ENG101", "English", 3))
    s.add_course(Course("ISL101", "Islamic Studies", 2))
    s.add_course(Course("CSE301", "Algorithms", 3, prerequisite="CSE201"))
    return s


class TestRegistration(unittest.TestCase):
    def setUp(self):
        self.s = make_service()
        self.s.add_student(Student("S1", "Ali", completed_courses=["CSE101"]))

    def test_valid_registration(self):                    # [AI]
        ok, _ = self.s.register("S1", "CSE201")
        self.assertTrue(ok)

    def test_duplicate_registration_rejected(self):       # [AI]
        self.s.register("S1", "CSE201")
        ok, msg = self.s.register("S1", "CSE201")
        self.assertFalse(ok)
        self.assertIn("Already registered", msg)

    def test_invalid_course_rejected(self):               # [AI]
        ok, msg = self.s.register("S1", "XXX999")
        self.assertFalse(ok)
        self.assertIn("Course not found", msg)

    def test_prerequisite_not_met(self):                  # [AI]
        ok, msg = self.s.register("S1", "CSE301")  # needs CSE201, not completed
        self.assertFalse(ok)
        self.assertIn("Prerequisite", msg)

    def test_credit_hour_limit(self):                     # [AI]
        for code in ["CSE201", "MTH101", "PHY101", "ENG101", "ISL101"]:
            self.s.register("S1", code)           # 3+3+4+3+2 = 15 credits
        ok, _ = self.s.register("S1", "CSE101")   # 15+3 = 18, exactly at limit
        self.assertTrue(ok)

    def test_credit_hour_limit_exceeded(self):            # [Manual] boundary
        for code in ["CSE201", "MTH101", "PHY101", "ENG101", "ISL101", "CSE101"]:
            self.s.register("S1", code)           # 18 credits, full
        self.s.add_course(Course("HUM101", "Ethics", 1))
        ok, msg = self.s.register("S1", "HUM101")  # 19 > 18
        self.assertFalse(ok)
        self.assertIn("Credit-hour limit", msg)

    def test_unknown_student_rejected(self):              # [Manual]
        ok, msg = self.s.register("S99", "CSE101")
        self.assertFalse(ok)
        self.assertIn("Student not found", msg)

    def test_course_full_rejected(self):                  # [Manual]
        self.s.add_course(Course("ART101", "Art", 2, capacity=1, enrolled=1))
        ok, msg = self.s.register("S1", "ART101")
        self.assertFalse(ok)
        self.assertIn("full", msg)

    def test_probation_policy_limit(self):                # [Manual] strategy
        self.s.set_policy(ProbationPolicy())
        for code in ["CSE201", "MTH101", "PHY101"]:
            self.s.register("S1", code)           # 10 credits
        ok, msg = self.s.register("S1", "ENG101")  # 13 > 12 probation limit
        self.assertFalse(ok)
        self.assertIn("Probation", msg)


class TestTasksAndFunctions(unittest.TestCase):
    def test_overdue_tasks(self):                         # [AI]
        tasks = [Task("Old", date(2026, 12, 1)),
                 Task("Future", date(2026, 12, 20)),
                 Task("Done old", date(2026, 12, 1), done=True)]
        overdue = filter_overdue_tasks(tasks, date(2026, 12, 13))
        self.assertEqual([t.title for t in overdue], ["Old"])

    def test_task_due_today_not_overdue(self):            # [Manual] boundary
        tasks = [Task("Today", date(2026, 12, 13))]
        self.assertEqual(filter_overdue_tasks(tasks, date(2026, 12, 13)), [])

    def test_remaining_credit_hours(self):                # [AI]
        self.assertEqual(remaining_credit_hours(15, 18), 3)
        self.assertEqual(remaining_credit_hours(18, 18), 0)

    def test_average_normal(self):                        # [AI]
        self.assertEqual(calculate_average([70, 80, 90]), 80.0)

    def test_average_single_and_empty(self):              # [Manual]
        self.assertEqual(calculate_average([85]), 85.0)
        self.assertEqual(calculate_average([]), 0.0)

    def test_pending_high_priority_tasks(self):           # [AI]
        tasks = [{"done": False, "due": "2026-12-10", "priority": "High"},
                 {"done": True, "due": "2026-12-10", "priority": "High"},
                 {"done": False, "due": "", "priority": "High"},
                 {"done": False, "due": "2026-12-10", "priority": "Low"}]
        self.assertEqual(len(pending_high_priority_tasks(tasks)), 1)

    def test_add_task_empty_title_rejected(self):         # [Manual]
        s = make_service()
        s.add_student(Student("S1", "Ali"))
        ok, _ = s.add_task("S1", Task("   ", date(2026, 12, 20)))
        self.assertFalse(ok)

    def test_add_task_and_report(self):                   # [Manual]
        s = make_service()
        s.add_student(Student("S1", "Ali", completed_courses=["CSE101"]))
        s.register("S1", "CSE201")
        ok, _ = s.add_task("S1", Task("Quiz", date(2026, 12, 1), "High"))
        self.assertTrue(ok)
        self.assertEqual([t.title for t in s.overdue_tasks("S1", date(2026, 12, 13))],
                         ["Quiz"])
        self.assertIn("CSE201", s.report("S1", date(2026, 12, 13)))
        self.assertEqual(len(s.available_courses()), 7)

    def test_mark_done(self):                             # [Manual]
        t = Task("Assignment", date(2026, 12, 1))
        t.mark_done()
        self.assertFalse(t.is_overdue(date(2026, 12, 13)))

    def test_probation_prerequisite(self):                # [Manual]
        s = make_service()
        s.set_policy(ProbationPolicy())
        s.add_student(Student("S1", "Ali"))
        ok, msg = s.register("S1", "CSE201")
        self.assertFalse(ok)
        self.assertIn("Prerequisite", msg)


if __name__ == "__main__":
    unittest.main(verbosity=2)

def test_deliberate_failure():    assert 2 + 2 == 5
