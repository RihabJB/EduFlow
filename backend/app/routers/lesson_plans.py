from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List
import io

from app.database import get_db
from app.models.models import LessonPlan, User
from app.schemas.schemas import LessonPlanGenerate, LessonPlanOut
from app.routers.auth import get_current_user
from app.services.lesson_plan_service import generate_lesson_plan

router = APIRouter(prefix="/lesson-plans", tags=["Lesson Plans"])


@router.post("/generate", response_model=LessonPlanOut, status_code=201)
def generate(
    payload: LessonPlanGenerate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a lesson plan with AI and save it to the database."""
    content = generate_lesson_plan(payload.level, payload.subject, payload.topic)
    plan = LessonPlan(
        teacher_id=current_user.id,
        level=payload.level,
        subject=payload.subject,
        topic=payload.topic,
        content=content,
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.get("/", response_model=List[LessonPlanOut])
def list_plans(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all lesson plans for the authenticated teacher, newest first."""
    return (
        db.query(LessonPlan)
        .filter(LessonPlan.teacher_id == current_user.id)
        .order_by(LessonPlan.created_at.desc())
        .all()
    )


@router.get("/{plan_id}", response_model=LessonPlanOut)
def get_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = db.query(LessonPlan).filter(
        LessonPlan.id == plan_id,
        LessonPlan.teacher_id == current_user.id,
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Lesson plan not found")
    return plan


@router.delete("/{plan_id}", status_code=204)
def delete_plan(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    plan = db.query(LessonPlan).filter(
        LessonPlan.id == plan_id,
        LessonPlan.teacher_id == current_user.id,
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Lesson plan not found")
    db.delete(plan)
    db.commit()


@router.get("/{plan_id}/export-pdf")
def export_pdf(
    plan_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Export as PDF (falls back to printable HTML if WeasyPrint is not installed)."""
    plan = db.query(LessonPlan).filter(
        LessonPlan.id == plan_id,
        LessonPlan.teacher_id == current_user.id,
    ).first()
    if not plan:
        raise HTTPException(status_code=404, detail="Lesson plan not found")

    c = plan.content

    sections_html = ""
    for name, section in c.get("sections", {}).items():
        activities_html = "".join(
            f"<li>{a}</li>" for a in section.get("activities", [])
        )
        sections_html += f"""
        <div class="section">
          <h3>{name.replace("_", " ").title()}
            <span class="dur">({section.get("duration", "")})</span>
          </h3>
          <ul>{activities_html}</ul>
          <p class="notes"><strong>Teacher notes:</strong>
            {section.get("teacher_notes", "")}
          </p>
        </div>"""

    objectives_html = "".join(f"<li>{o}</li>" for o in c.get("objectives", []))
    materials_html  = "".join(f"<li>{m}</li>" for m in c.get("materials",  []))

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Lesson Plan — {plan.topic}</title>
  <style>
    body     {{ font-family: Arial, sans-serif; padding: 40px;
               color: #1a1a2e; max-width: 800px; margin: auto; }}
    h1       {{ color: #2563eb; border-bottom: 2px solid #2563eb;
               padding-bottom: 8px; }}
    h2       {{ color: #1e40af; margin-top: 28px; }}
    .meta    {{ color: #6b7280; margin-bottom: 24px; font-size: 14px; }}
    .section {{ background: #f8fafc; border-left: 4px solid #2563eb;
               padding: 12px 16px; margin: 12px 0; border-radius: 4px; }}
    .dur     {{ font-size: 0.85em; color: #6b7280; font-weight: normal; }}
    .notes   {{ font-style: italic; color: #4b5563; margin-top: 8px; }}
    .diff    {{ background: #fffbeb; border-left: 4px solid #f59e0b;
               padding: 12px 16px; margin: 8px 0; border-radius: 4px; }}
  </style>
</head>
<body>
  <h1>{plan.topic}</h1>
  <p class="meta">
    <strong>Level:</strong> {plan.level} &nbsp;|&nbsp;
    <strong>Subject:</strong> {plan.subject} &nbsp;|&nbsp;
    <strong>Duration:</strong> {c.get("duration", "45 minutes")}
  </p>
  <h2>Learning Objectives</h2>
  <ul>{objectives_html}</ul>
  <h2>Materials Needed</h2>
  <ul>{materials_html}</ul>
  <h2>Lesson Sections</h2>
  {sections_html}
  <h2>Homework</h2>
  <p>{c.get("homework", "")}</p>
  <h2>Differentiation</h2>
  <div class="diff">
    <p><strong>For struggling students:</strong>
      {c.get("differentiation", {}).get("for_struggling", "")}
    </p>
    <p><strong>For advanced students:</strong>
      {c.get("differentiation", {}).get("for_advanced", "")}
    </p>
  </div>
</body>
</html>"""

    try:
        from weasyprint import HTML as WeasyHTML
        pdf_bytes = WeasyHTML(string=html).write_pdf()
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f'attachment; filename="lesson_plan_{plan_id}.pdf"'
            },
        )
    except ImportError:
        return StreamingResponse(
            io.BytesIO(html.encode()),
            media_type="text/html",
        )