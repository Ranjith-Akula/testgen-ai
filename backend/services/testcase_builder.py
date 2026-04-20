from typing import List, Dict, Any, Optional
from enum import Enum
import random


class Difficulty(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionType(str, Enum):
    MULTIPLE_CHOICE = "multiple_choice"
    TRUE_FALSE = "true_false"
    SHORT_ANSWER = "short_answer"
    FILL_IN_BLANK = "fill_in_blank"


class TestCaseBuilder:
    """Service for building and managing test cases"""

    def __init__(self):
        self.default_difficulty = Difficulty.MEDIUM
        self.default_type = QuestionType.MULTIPLE_CHOICE

    def validate_test_case(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Validate and normalize a test case"""
        errors = []

        if not test_case.get("question"):
            errors.append("Question text is required")

        if test_case.get("type") == QuestionType.MULTIPLE_CHOICE.value:
            options = test_case.get("options", [])
            if len(options) < 2:
                errors.append("Multiple choice questions need at least 2 options")
            if "correct_answer" not in test_case:
                errors.append("Correct answer is required")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "test_case": test_case
        }

    def format_for_export(
        self,
        test_cases: List[Dict[str, Any]],
        format_type: str = "json"
    ) -> Any:
        """Format test cases for export"""
        if format_type == "json":
            return {
                "test_cases": test_cases,
                "count": len(test_cases)
            }

        elif format_type == "quiz_format":
            return {
                "title": "Generated Quiz",
                "questions": [
                    {
                        "id": i + 1,
                        **tc
                    }
                    for i, tc in enumerate(test_cases)
                ],
                "total_questions": len(test_cases)
            }

        return test_cases

    def shuffle_options(self, test_case: Dict[str, Any]) -> Dict[str, Any]:
        """Shuffle answer options and update correct answer index"""
        if test_case.get("type") != QuestionType.MULTIPLE_CHOICE.value:
            return test_case

        options = test_case.get("options", []).copy()
        correct_index = test_case.get("correct_answer", 0)

        if isinstance(correct_index, int) and options:
            correct_value = options[correct_index]

            # Shuffle
            shuffled = list(enumerate(options))
            random.shuffle(shuffled)

            new_options = [item[1] for item in shuffled]
            new_correct_index = next(
                i for i, (_, val) in enumerate(shuffled)
                if val == correct_value
            )

            test_case["options"] = new_options
            test_case["correct_answer"] = new_correct_index

        return test_case

    def generate_summary(self, test_cases: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate summary statistics for test cases"""
        by_difficulty = {}
        by_type = {}

        for tc in test_cases:
            diff = tc.get("difficulty", "medium")
            qtype = tc.get("type", "multiple_choice")

            by_difficulty[diff] = by_difficulty.get(diff, 0) + 1
            by_type[qtype] = by_type.get(qtype, 0) + 1

        return {
            "total": len(test_cases),
            "by_difficulty": by_difficulty,
            "by_type": by_type,
            "has_explanations": sum(
                1 for tc in test_cases if tc.get("explanation")
            )
        }

    def merge_test_cases(
        self,
        existing: List[Dict[str, Any]],
        new: List[Dict[str, Any]],
        remove_duplicates: bool = True
    ) -> List[Dict[str, Any]]:
        """Merge two lists of test cases"""
        if not remove_duplicates:
            return existing + new

        # Remove duplicates based on question text
        seen = {tc.get("question", "") for tc in existing}
        merged = existing.copy()

        for tc in new:
            question = tc.get("question", "")
            if question not in seen:
                merged.append(tc)
                seen.add(question)

        return merged


# Singleton instance
testcase_builder = TestCaseBuilder()
