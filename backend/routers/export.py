from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import json
import io

from services.testcase_builder import testcase_builder

router = APIRouter()


class ExportRequest(BaseModel):
    test_cases: List[Dict[str, Any]]
    format: str = "json"
    title: Optional[str] = "Generated Quiz"


@router.post("/export")
async def export_test_cases(request: ExportRequest):
    """Export test cases in various formats"""
    try:
        if request.format == "json":
            data = testcase_builder.format_for_export(
                request.test_cases,
                format_type="json"
            )
            return JSONResponse(
                content=data,
                headers={
                    "Content-Disposition": "attachment; filename=test_cases.json"
                }
            )

        elif request.format == "quiz":
            data = testcase_builder.format_for_export(
                request.test_cases,
                format_type="quiz_format"
            )
            return JSONResponse(
                content=data,
                headers={
                    "Content-Disposition": "attachment; filename=quiz.json"
                }
            )

        elif request.format == "csv":
            csv_data = _convert_to_csv(request.test_cases)
            return JSONResponse(
                content={"csv": csv_data},
                headers={
                    "Content-Disposition": "attachment; filename=test_cases.csv"
                }
            )

        else:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported format: {request.format}"
            )

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


def _convert_to_csv(test_cases: List[Dict[str, Any]]) -> str:
    """Convert test cases to CSV format"""
    output = io.StringIO()

    # Header
    output.write("Question,Option A,Option B,Option C,Option D,Correct Answer,Explanation\n")

    for tc in test_cases:
        question = tc.get("question", "").replace('"', '""')
        options = tc.get("options", [])

        # Handle different option formats
        opt_a = options[0] if len(options) > 0 else ""
        opt_b = options[1] if len(options) > 1 else ""
        opt_c = options[2] if len(options) > 2 else ""
        opt_d = options[3] if len(options) > 3 else ""

        correct = tc.get("correct_answer", "")
        if isinstance(correct, int) and options:
            correct = options[correct] if correct < len(options) else str(correct)

        explanation = tc.get("explanation", "").replace('"', '""')

        # Escape quotes and wrap in quotes if contains comma
        row = [
            f'"{question}"',
            f'"{opt_a}"',
            f'"{opt_b}"',
            f'"{opt_c}"',
            f'"{opt_d}"',
            f'"{correct}"',
            f'"{explanation}"'
        ]
        output.write(",".join(row) + "\n")

    return output.getvalue()


@router.post("/preview")
async def preview_export(request: ExportRequest):
    """Preview export without downloading"""
    try:
        summary = testcase_builder.generate_summary(request.test_cases)

        return {
            "summary": summary,
            "preview": request.test_cases[:3],  # First 3 as preview
            "total": len(request.test_cases)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
