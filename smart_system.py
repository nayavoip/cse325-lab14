"""Smart Course Registration and Student Task Management System (prototype).

Console-based prototype for CSE325 Assignment 3. Data is kept in memory;
the focus is on design, validation rules and testability.
"""
from dataclasses import dataclass, field
from datetime import date
from typing import List, Optional, Tuple


# ------------------------- Domain classes (OOP) -------------------------

@dataclass
class Course:
    code: str
    title: str
    credit_hours: int
    prerequisite: Optional[str] = None      # course code, if any
    capacity: int = 40
    enrolled: int = 0

    def has_seat(self) -> bool:
        return self.enrolled < self.capacity


@dataclass
class Student:
    student_id: str
    name: str
    completed_courses: List[str] = field(default_factory=list)
    registered_courses: List[str] = field(default_factory=list)  # course codes

    def is_registered(self, course_code: str) -> bool:
        return course_code in self.registered_courses

    def has_completed(self, course_code: str) -> bool:
        return course_code in self.completed_courses


@dataclass
class Task:
    title: str
    due_date: date
    priority: str = "Medium"      # Low / Medium / High
    done: bool = False

    def mark_done(self) -> None:
        self.done = True

    def is_overdue(self, today: date) -> bool:
        return (not self.done) and self.due_date < today


# ------------------- Pure functions (functional style) -------------------

def remaining_credit_hours(registered_credits: int, max_credits: int) -> int:
    """Pure function: same input always gives same output, no side effects."""
    return max_credits - registered_credits


def filter_overdue_tasks(tasks: List[Task], today: date) -> List[Task]:
    """Pure function: returns a new list, does not modify the original."""
    return [t for t in tasks if t.is_overdue(today)]


def calculate_average(marks: List[float]) -> float:
    """Average of marks. Returns 0.0 for an empty list (fixed version, Part B3)."""
    if not marks:
        return 0.0
    return sum(marks) / len(marks)


def pending_high_priority_tasks(tasks: List[dict]) -> List[dict]:
    """Refactored version of get_tasks() from Part B2.

    Returns tasks that are not done, have a due date, and are High priority.
    """
    return [t for t in tasks
            if not t["done"] and t["due"] != "" and t["priority"] == "High"]


# ------------- Strategy pattern: registration validation policies -------------

class ValidationPolicy:
    """Strategy interface. Different policies can be swapped at run time."""
    max_credit_hours = 18

    def validate(self, student: Student, course: Course,
                 current_credits: int) -> Tuple[bool, str]:
        raise NotImplementedError


class StandardPolicy(ValidationPolicy):
    """Normal semester rules: max 18 credit hours, prerequisite required."""
    max_credit_hours = 18

    def validate(self, student, course, current_credits):
        if student.is_registered(course.code):
            return False, "Already registered in this course."
        if course.prerequisite and not student.has_completed(course.prerequisite):
            return False, f"Prerequisite {course.prerequisite} not completed."
        if current_credits + course.credit_hours > self.max_credit_hours:
            return False, "Credit-hour limit exceeded."
        if not course.has_seat():
            return False, "Course is full."
        return True, "OK"


class ProbationPolicy(ValidationPolicy):
    """Stricter rules for students on probation: max 12 credit hours."""
    max_credit_hours = 12

    def validate(self, student, course, current_credits):
        if student.is_registered(course.code):
            return False, "Already registered in this course."
        if course.prerequisite and not student.has_completed(course.prerequisite):
            return False, f"Prerequisite {course.prerequisite} not completed."
        if current_credits + course.credit_hours > self.max_credit_hours:
            return False, "Probation credit-hour limit (12) exceeded."
        if not course.has_seat():
            return False, "Course is full."
        return True, "OK"


# --------------------------- Service layer ---------------------------

class RegistrationService:
    """Coordinates students, courses and the selected validation policy.

    Student/course data is kept private (encapsulation); other code can
    only access it through the methods of this class.
    """

    def __init__(self, policy: ValidationPolicy = None):
        self._students = {}          # student_id -> Student
        self._courses = {}           # course code -> Course
        self._tasks = {}             # student_id -> list[Task]
        self._policy = policy or StandardPolicy()

    def set_policy(self, policy: ValidationPolicy) -> None:
        self._policy = policy

    def add_student(self, student: Student) -> None:
        self._students[student.student_id] = student
        self._tasks.setdefault(student.student_id, [])

    def add_course(self, course: Course) -> None:
        self._courses[course.code] = course

    def available_courses(self) -> List[Course]:
        return list(self._courses.values())

    def current_credits(self, student: Student) -> int:
        return sum(self._courses[c].credit_hours
                   for c in student.registered_courses)

    def register(self, student_id: str, course_code: str) -> Tuple[bool, str]:
        """Register a student in a course after applying all validation rules."""
        student = self._students.get(student_id)
        if student is None:
            return False, "Student not found."
        course = self._courses.get(course_code)
        if course is None:
            return False, "Course not found."
        ok, message = self._policy.validate(
            student, course, self.current_credits(student))
        if not ok:
            return False, message
        student.registered_courses.append(course.code)
        course.enrolled += 1
        return True, f"Registered in {course.code} successfully."

    def add_task(self, student_id: str, task: Task) -> Tuple[bool, str]:
        if student_id not in self._students:
            return False, "Student not found."
        if not task.title.strip():
            return False, "Task title cannot be empty."
        self._tasks[student_id].append(task)
        return True, "Task added."

    def overdue_tasks(self, student_id: str, today: date) -> List[Task]:
        return filter_overdue_tasks(self._tasks.get(student_id, []), today)

    def report(self, student_id: str, today: date) -> str:
        student = self._students[student_id]
        credits = self.current_credits(student)
        lines = [f"Student: {student.name} ({student.student_id})",
                 f"Registered courses: {student.registered_courses or 'none'}",
                 f"Credit hours: {credits}/{self._policy.max_credit_hours} "
                 f"(remaining {remaining_credit_hours(credits, self._policy.max_credit_hours)})",
                 f"Overdue tasks: {[t.title for t in self.overdue_tasks(student_id, today)]}"]
        return "\n".join(lines)


def demo() -> None:
    service = RegistrationService()
    service.add_course(Course("CSE101", "Programming Fundamentals", 3))
    service.add_course(Course("CSE201", "Data Structures", 3, prerequisite="CSE101"))
    service.add_course(Course("MTH101", "Calculus", 3))
    service.add_student(Student("SP24-BSE-053", "Muhammad Waseem",
                                completed_courses=["CSE101"]))
    print(service.register("SP24-BSE-053", "CSE201"))
    print(service.register("SP24-BSE-053", "CSE201"))   # duplicate
    print(service.register("SP24-BSE-053", "MTH101"))
    service.add_task("SP24-BSE-053",
                     Task("CSE325 Assignment 3", date(2026, 12, 10), "High"))
    print(service.report("SP24-BSE-053", date(2026, 12, 13)))


if __name__ == "__main__":
    demo()
