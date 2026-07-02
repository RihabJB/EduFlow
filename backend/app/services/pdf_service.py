from io import BytesIO

from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)


def generate_student_report(
    student,
    average,
    grades,
    subject_performance,
):
    buffer = BytesIO()

    doc = SimpleDocTemplate(buffer)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            "<b>EduFlow</b>",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            "Student Academic Report",
            styles["Heading2"]
        )
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            f"<b>Name:</b> {student.first_name} {student.last_name}",
            styles["BodyText"]
        )
    )

    elements.append(
        Paragraph(
            f"<b>Average:</b> {average}",
            styles["BodyText"]
        )
    )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "<b>Grades</b>",
            styles["Heading3"]
        )
    )

    for grade in grades:

        elements.append(
            Paragraph(
                f"Subject ID {grade.subject_id} : {grade.value}",
                styles["BodyText"]
            )
        )

    elements.append(Spacer(1, 20))

    elements.append(
        Paragraph(
            "<b>Subject Performance</b>",
            styles["Heading3"]
        )
    )

    for subject in subject_performance:

        elements.append(
            Paragraph(
                f"{subject['subject']} : {subject['average']}",
                styles["BodyText"]
            )
        )

    doc.build(elements)

    buffer.seek(0)

    return buffer