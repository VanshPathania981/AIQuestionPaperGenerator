
import json
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable,
)


# ==========================================
# PDF DESIGN CONFIGURATION
# ==========================================

PRIMARY_COLOR = colors.HexColor("#172554")
SECONDARY_COLOR = colors.HexColor("#334155")
ACCENT_COLOR = colors.HexColor("#2563EB")
LIGHT_BACKGROUND = colors.HexColor("#EFF4FA")
BORDER_COLOR = colors.HexColor("#CBD5E1")
TEXT_COLOR = colors.HexColor("#1E293B")


PAGE_WIDTH, PAGE_HEIGHT = A4

LEFT_MARGIN = 0.65 * inch
RIGHT_MARGIN = 0.65 * inch
TOP_MARGIN = 0.55 * inch
BOTTOM_MARGIN = 0.65 * inch


# ==========================================
# SAFE TEXT HANDLING
# ==========================================

def safe_text(value):
    """
    Escape special XML characters before inserting
    dynamic content into ReportLab Paragraphs.
    """

    text = str(value if value is not None else "")

    return escape(text).replace("\n", "<br/>")


# ==========================================
# PDF PAGE FOOTER
# ==========================================

def add_page_number(canvas, doc):

    canvas.saveState()

    canvas.setStrokeColor(BORDER_COLOR)
    canvas.setLineWidth(0.5)

    canvas.line(
        LEFT_MARGIN,
        0.48 * inch,
        PAGE_WIDTH - RIGHT_MARGIN,
        0.48 * inch,
    )

    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(SECONDARY_COLOR)

    canvas.drawString(
        LEFT_MARGIN,
        0.30 * inch,
        "AI Question Paper Generator",
    )

    canvas.drawRightString(
        PAGE_WIDTH - RIGHT_MARGIN,
        0.30 * inch,
        f"Page {doc.page}",
    )

    canvas.restoreState()


# ==========================================
# COMMON PDF STYLES
# ==========================================

def get_pdf_styles():

    styles = getSampleStyleSheet()

    styles.add(
        ParagraphStyle(
            name="CollegeHeader",
            parent=styles["Title"],
            fontName="Helvetica-Bold",
            fontSize=17,
            leading=21,
            alignment=TA_CENTER,
            textColor=PRIMARY_COLOR,
            spaceAfter=5,
        )
    )

    styles.add(
        ParagraphStyle(
            name="UniversityHeader",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=11,
            leading=15,
            alignment=TA_CENTER,
            textColor=SECONDARY_COLOR,
            spaceAfter=8,
        )
    )

    styles.add(
        ParagraphStyle(
            name="ExamTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=15,
            leading=19,
            alignment=TA_CENTER,
            textColor=PRIMARY_COLOR,
            spaceBefore=8,
            spaceAfter=12,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SectionHeading",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11,
            leading=15,
            textColor=colors.white,
            backColor=PRIMARY_COLOR,
            borderPadding=8,
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True,
        )
    )

    styles.add(
        ParagraphStyle(
            name="QuestionText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            textColor=TEXT_COLOR,
            spaceAfter=5,
        )
    )

    styles.add(
        ParagraphStyle(
            name="OptionText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=14,
            leftIndent=20,
            textColor=SECONDARY_COLOR,
            spaceAfter=3,
        )
    )

    styles.add(
        ParagraphStyle(
            name="AnswerText",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=10,
            leading=15,
            leftIndent=12,
            textColor=TEXT_COLOR,
            spaceAfter=6,
        )
    )

    styles.add(
        ParagraphStyle(
            name="SmallInfo",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=SECONDARY_COLOR,
        )
    )

    styles.add(
        ParagraphStyle(
            name="InfoLabel",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=11,
            textColor=PRIMARY_COLOR,
        )
    )

    styles.add(
        ParagraphStyle(
            name="InfoValue",
            parent=styles["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=TEXT_COLOR,
        )
    )

    styles.add(
        ParagraphStyle(
            name="AnswerKeyTitle",
            parent=styles["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            alignment=TA_CENTER,
            textColor=PRIMARY_COLOR,
            spaceBefore=10,
            spaceAfter=12,
        )
    )

    return styles


# ==========================================
# NORMALIZE MCQ OPTIONS
# ==========================================

def normalize_options(options):

    if not options:
        return []

    if isinstance(options, str):

        try:
            options = json.loads(options)

        except (ValueError, TypeError):
            return []

    if not isinstance(options, (list, tuple)):
        return []

    return list(options)


# ==========================================
# COMMON INSTITUTION HEADER
# ==========================================

def add_institution_header(story, institution, styles):

    story.append(
        Paragraph(
            safe_text(institution.college_name),
            styles["CollegeHeader"],
        )
    )

    story.append(
        Paragraph(
            safe_text(institution.university_name),
            styles["UniversityHeader"],
        )
    )

    story.append(
        HRFlowable(
            width="100%",
            thickness=1.2,
            color=ACCENT_COLOR,
            spaceBefore=3,
            spaceAfter=12,
        )
    )


# ==========================================
# EXAM INFORMATION TABLE
# ==========================================

def add_exam_information(
    story,
    subject,
    exam_date,
    duration,
    total_marks,
    styles,
):

    subject_name = safe_text(subject.name)
    subject_code = safe_text(subject.subject_code)

    data = [
        [
            Paragraph("SUBJECT", styles["InfoLabel"]),
            Paragraph("SUBJECT CODE", styles["InfoLabel"]),
        ],
        [
            Paragraph(subject_name, styles["InfoValue"]),
            Paragraph(subject_code, styles["InfoValue"]),
        ],
        [
            Paragraph("EXAMINATION DATE", styles["InfoLabel"]),
            Paragraph("DURATION", styles["InfoLabel"]),
        ],
        [
            Paragraph(
                safe_text(exam_date),
                styles["InfoValue"],
            ),
            Paragraph(
                safe_text(duration),
                styles["InfoValue"],
            ),
        ],
        [
            Paragraph("MAXIMUM MARKS", styles["InfoLabel"]),
            Paragraph("CANDIDATE NAME", styles["InfoLabel"]),
        ],
        [
            Paragraph(
                safe_text(total_marks),
                styles["InfoValue"],
            ),
            Paragraph(
                "________________________________",
                styles["InfoValue"],
            ),
        ],
    ]

    table = Table(
        data,
        colWidths=[3.46 * inch, 3.46 * inch],
    )

    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), colors.white),
                ("BACKGROUND", (0, 0), (-1, 0), LIGHT_BACKGROUND),
                ("BACKGROUND", (0, 2), (-1, 2), LIGHT_BACKGROUND),
                ("BACKGROUND", (0, 4), (-1, 4), LIGHT_BACKGROUND),

                ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),

                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),

                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )

    story.append(table)
    story.append(Spacer(1, 15))


# ==========================================
# QUESTION SECTION CONFIGURATION
# ==========================================

SECTIONS = [
    ("SECTION A - MULTIPLE CHOICE QUESTIONS", "MCQ"),
    ("SECTION B - SHORT ANSWER QUESTIONS", "SHORT_ANSWER"),
    ("SECTION C - LONG ANSWER QUESTIONS", "LONG_ANSWER"),
]


# ==========================================
# GENERATE QUESTION PAPER PDF
# ==========================================

def generate_pdf(
    institution,
    subject,
    exam_title,
    exam_date,
    duration,
    total_marks,
    questions,
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
        title=str(exam_title),
        author="AI Question Paper Generator",
    )

    styles = get_pdf_styles()

    story = []

    # 1. Institution header
    add_institution_header(
        story,
        institution,
        styles,
    )

    # 2. Examination title
    story.append(
        Paragraph(
            safe_text(exam_title),
            styles["ExamTitle"],
        )
    )

    # 3. Examination information
    add_exam_information(
        story,
        subject,
        exam_date,
        duration,
        total_marks,
        styles,
    )

    # 4. Questions grouped by section
    question_number = 1

    for section_title, question_type in SECTIONS:

        section_questions = [
            question
            for question in questions
            if (
                (question.get("question_type") or "").upper()
                == question_type
            )
        ]

        if not section_questions:
            continue

        section_marks = sum(
            int(question.get("marks") or 0)
            for question in section_questions
        )

        section_heading = (
            f"{section_title} "
            f"({section_marks} Marks)"
        )

        story.append(
            Paragraph(
                safe_text(section_heading),
                styles["SectionHeading"],
            )
        )

        for question in section_questions:

            marks = question.get("marks", 0)

            question_content = (
                f"<b>Q{question_number}.</b> "
                f"{safe_text(question.get('question_text', ''))}"
            )

            marks_content = (
                f"<b>[{safe_text(marks)} Marks]</b>"
            )

            question_table = Table(
                [
                    [
                        Paragraph(
                            question_content,
                            styles["QuestionText"],
                        ),
                        Paragraph(
                            marks_content,
                            ParagraphStyle(
                                name=f"Marks{question_number}",
                                parent=styles["QuestionText"],
                                alignment=TA_RIGHT,
                            ),
                        ),
                    ]
                ],
                colWidths=[5.75 * inch, 1.17 * inch],
            )

            question_table.setStyle(
                TableStyle(
                    [
                        ("VALIGN", (0, 0), (-1, -1), "TOP"),
                        ("LEFTPADDING", (0, 0), (-1, -1), 2),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
                        ("TOPPADDING", (0, 0), (-1, -1), 3),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ]
                )
            )

            story.append(question_table)

            # MCQ options
            options = normalize_options(
                question.get("options")
            )

            for index, option in enumerate(options):

                option_label = chr(65 + index)

                story.append(
                    Paragraph(
                        f"{option_label}. {safe_text(option)}",
                        styles["OptionText"],
                    )
                )

            story.append(Spacer(1, 10))

            question_number += 1

    # 5. Build PDF
    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    buffer.seek(0)

    return buffer


# ==========================================
# GENERATE ANSWER KEY PDF
# ==========================================

def generate_answer_key_pdf(
    institution,
    questions,
    exam_title,
    total_marks,
):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=RIGHT_MARGIN,
        leftMargin=LEFT_MARGIN,
        topMargin=TOP_MARGIN,
        bottomMargin=BOTTOM_MARGIN,
        title=f"{exam_title} - Answer Key",
        author="AI Question Paper Generator",
    )

    styles = get_pdf_styles()

    story = []

    # 1. Institution header
    add_institution_header(
        story,
        institution,
        styles,
    )

    # 2. Answer key heading
    story.append(
        Paragraph(
            "ANSWER KEY",
            styles["AnswerKeyTitle"],
        )
    )

    story.append(
        Paragraph(
            safe_text(exam_title),
            ParagraphStyle(
                name="AnswerExamTitle",
                parent=styles["Normal"],
                fontName="Helvetica-Bold",
                fontSize=12,
                alignment=TA_CENTER,
                textColor=SECONDARY_COLOR,
                spaceAfter=8,
            ),
        )
    )

    story.append(
        Paragraph(
            f"<b>Maximum Marks:</b> {safe_text(total_marks)}",
            styles["SmallInfo"],
        )
    )

    story.append(Spacer(1, 15))

    # 3. Answers grouped by section
    question_number = 1

    for section_title, question_type in SECTIONS:

        section_questions = [
            question
            for question in questions
            if (
                (question.get("question_type") or "").upper()
                == question_type
            )
        ]

        if not section_questions:
            continue

        section_marks = sum(
            int(question.get("marks") or 0)
            for question in section_questions
        )

        story.append(
            Paragraph(
                safe_text(
                    f"{section_title} - ANSWERS "
                    f"({section_marks} Marks)"
                ),
                styles["SectionHeading"],
            )
        )

        for question in section_questions:

            marks = question.get("marks", 0)

            question_text = safe_text(
                question.get("question_text", "")
            )

            answer_text = safe_text(
                question.get("answer") or "Answer not provided"
            )

            # Question
            story.append(
                Paragraph(
                    f"<b>Q{question_number}.</b> {question_text}",
                    styles["QuestionText"],
                )
            )

            # MCQ options
            options = normalize_options(
                question.get("options")
            )

            for index, option in enumerate(options):

                option_label = chr(65 + index)

                story.append(
                    Paragraph(
                        f"{option_label}. {safe_text(option)}",
                        styles["OptionText"],
                    )
                )

            # Answer
            story.append(
                Paragraph(
                    f"<b>Answer:</b> {answer_text}",
                    styles["AnswerText"],
                )
            )

            # Marks
            story.append(
                Paragraph(
                    f"<b>Marks: {safe_text(marks)}</b>",
                    styles["AnswerText"],
                )
            )

            story.append(
                HRFlowable(
                    width="100%",
                    thickness=0.4,
                    color=BORDER_COLOR,
                    spaceBefore=4,
                    spaceAfter=12,
                )
            )

            question_number += 1

    # 4. Build answer key PDF
    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number,
    )

    buffer.seek(0)

    return buffer
