from typing import List, Dict, Any
import json
import csv
import io


def convert_to_csv(test_cases: List[Dict[str, Any]], include_header: bool = True) -> str:
    """Convert test cases to CSV format"""
    output = io.StringIO()
    writer = csv.writer(output, quoting=csv.QUOTE_ALL)

    if include_header:
        writer.writerow([
            "Question", "Option A", "Option B", "Option C", "Option D",
            "Correct Answer", "Explanation"
        ])

    for tc in test_cases:
        options = tc.get("options", [])
        correct = tc.get("correct_answer", "")

        # Convert index to text if needed
        if isinstance(correct, int) and options:
            correct = options[correct] if correct < len(options) else str(correct)

        writer.writerow([
            tc.get("question", ""),
            options[0] if len(options) > 0 else "",
            options[1] if len(options) > 1 else "",
            options[2] if len(options) > 2 else "",
            options[3] if len(options) > 3 else "",
            correct,
            tc.get("explanation", "")
        ])

    return output.getvalue()


def convert_to_markdown(test_cases: List[Dict[str, Any]], title: str = "Quiz") -> str:
    """Convert test cases to Markdown format"""
    lines = [f"# {title}\n"]

    for i, tc in enumerate(test_cases, 1):
        lines.append(f"## Question {i}\n")
        lines.append(f"**{tc.get('question', '')}**\n")

        options = tc.get("options", [])
        if options:
            for j, opt in enumerate(options, ord("A")):
                lines.append(f"- {chr(j)}. {opt}")
            lines.append("")

        lines.append(f"> **Answer:** {tc.get('correct_answer', '')}\n")

        if tc.get("explanation"):
            lines.append(f"> **Explanation:** {tc.get('explanation')}\n")

        lines.append("---\n")

    return "\n".join(lines)


def convert_to_html(test_cases: List[Dict[str, Any]], title: str = "Quiz") -> str:
    """Convert test cases to HTML format"""
    html = f"""<!DOCTYPE html>
<html>
<head>
    <title>{title}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        .question {{ margin-bottom: 30px; padding: 20px; border: 1px solid #ddd; border-radius: 8px; }}
        .options {{ list-style: none; padding: 0; }}
        .options li {{ padding: 8px; margin: 5px 0; background: #f5f5f5; border-radius: 4px; }}
        .answer {{ color: #28a745; font-weight: bold; }}
        .explanation {{ color: #666; font-style: italic; margin-top: 10px; }}
    </style>
</head>
<body>
    <h1>{title}</h1>
"""

    for i, tc in enumerate(test_cases, 1):
        html += f"""
    <div class="question">
        <h3>Question {i}</h3>
        <p>{tc.get('question', '')}</p>
        <ul class="options">
"""
        options = tc.get("options", [])
        correct = tc.get("correct_answer", "")

        for j, opt in enumerate(options, ord("A")):
            is_correct = j == correct if isinstance(correct, int) else opt == correct
            if is_correct:
                html += f'            <li class="answer">{chr(j)}. {opt} ✓</li>\n'
            else:
                html += f'            <li>{chr(j)}. {opt}</li>\n'

        html += """        </ul>
"""

        if tc.get("explanation"):
            html += f'        <p class="explanation"><strong>Explanation:</strong> {tc.get("explanation")}</p>\n'

        html += """    </div>
"""

    html += """
</body>
</html>"""

    return html


def generate_quiz_json(test_cases: List[Dict[str, Any]], title: str = "Quiz") -> str:
    """Generate a JSON file for quiz import"""
    quiz_data = {
        "title": title,
        "version": "1.0",
        "questions": []
    }

    for i, tc in enumerate(test_cases, 1):
        question = {
            "id": i,
            "text": tc.get("question", ""),
            "type": tc.get("type", "multiple_choice"),
            "difficulty": tc.get("difficulty", "medium"),
            "options": tc.get("options", []),
            "correct_answer": tc.get("correct_answer"),
            "explanation": tc.get("explanation", "")
        }
        quiz_data["questions"].append(question)

    return json.dumps(quiz_data, indent=2, ensure_ascii=False)
