
import os
import json
import uuid
from io import BytesIO
from xml.sax.saxutils import escape

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    send_file
)

from werkzeug.utils import secure_filename

from analyzer.resume_parser import extract_resume_profile
from analyzer.engine import analyze_resume

from database.db import (
    init_db,
    save_analysis,
    get_history,
    get_analysis
)


from html import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    KeepTogether
)


# =====================================
# FLASK CONFIGURATION
# =====================================

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    "resumeiq-development-secret"
)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx", "txt"}


# =====================================
# DATABASE INITIALIZATION
# =====================================

init_db()


# =====================================
# FILE VALIDATION
# =====================================

def allowed_file(filename):

    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower()
        in ALLOWED_EXTENSIONS
    )


# =====================================
# HOME / RESUME ANALYSIS
# =====================================

@app.route("/", methods=["GET", "POST"])
def index():

    if request.method == "POST":

        file = request.files.get("resume")

        job_description = request.form.get(
            "job_description", ""
        ).strip()

        if not file or not file.filename:
            flash("Please upload your resume.")
            return redirect(url_for("index"))

        if not allowed_file(file.filename):
            flash("Only PDF, DOCX and TXT files are supported.")
            return redirect(url_for("index"))

        if len(job_description) < 60:
            flash("Please enter a complete job description.")
            return redirect(url_for("index"))

        original_filename = secure_filename(file.filename)

        extension = original_filename.rsplit(".", 1)[1].lower()

        unique_filename = uuid.uuid4().hex + "." + extension

        file_path = os.path.join(
            UPLOAD_FOLDER,
            unique_filename
        )

        try:

            file.save(file_path)

            # Extract Resume Profile

            profile = extract_resume_profile(file_path)

            resume_text = profile["full_text"]

            # AI Analysis

            result = analyze_resume(
                resume_text,
                job_description
            )

            # Attach Profile

            result["profile"] = {
                "email": profile["email"],
                "phone": profile["phone"],
                "linkedin": profile["linkedin"],
                "github": profile["github"],
                "sections": profile["sections"],
                "word_count": profile["word_count"],
                "character_count": profile["character_count"]
            }

            result["filename"] = original_filename

            # Save Analysis

            analysis_id = save_analysis(
                original_filename,
                result
            )

            return render_template(
                "result.html",
                result=result,
                analysis_id=analysis_id
            )

        except Exception as error:

            app.logger.exception(
                "Resume analysis failed"
            )

            flash(f"Analysis Error: {error}")

            return redirect(url_for("index"))

        finally:

            if os.path.exists(file_path):
                os.remove(file_path)

    return render_template("index.html")


# =====================================
# ANALYSIS HISTORY
# =====================================

@app.route("/history")
def history():

    items = get_history()

    return render_template(
        "history.html",
        items=items
    )


# =====================================
# PDF HELPER FUNCTIONS
# =====================================

def safe_text(value):

    return escape(str(value or "N/A"))


def make_paragraph(text, style):

    return Paragraph(
        safe_text(text),
        style
    )


def make_list(items, style):

    if not items:
        return [make_paragraph("None detected", style)]

    return [
        make_paragraph("• " + item, style)
        for item in items
    ]


# ==============================================
# RESUMEIQ V4 - PREMIUM DARK PDF REPORT
# ==============================================

@app.route("/report/<int:analysis_id>")
def download_report(analysis_id):

    record = get_analysis(analysis_id)

    if not record:
        flash("Analysis report not found.")
        return redirect(url_for("history"))

    result = json.loads(record["details"])
    profile = result.get("profile", {})

    buffer = BytesIO()

    # ==========================================
    # THEME COLORS
    # ==========================================

    BG = colors.HexColor("#0B1220")
    PANEL = colors.HexColor("#17243B")
    PANEL_ALT = colors.HexColor("#1D2B45")

    PURPLE = colors.HexColor("#8B5CF6")
    BLUE = colors.HexColor("#6366F1")

    WHITE = colors.HexColor("#F8FAFC")
    MUTED = colors.HexColor("#94A3B8")

    GREEN = colors.HexColor("#10B981")
    RED = colors.HexColor("#F87171")

    BORDER = colors.HexColor("#334155")

    # ==========================================
    # DOCUMENT
    # ==========================================

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=15 * mm,
        leftMargin=15 * mm,
        topMargin=17 * mm,
        bottomMargin=17 * mm,
        title="ResumeIQ V4 Premium Report",
        author="ResumeIQ"
    )

    styles = getSampleStyleSheet()

    # ==========================================
    # CUSTOM TEXT STYLES
    # ==========================================

    title_style = ParagraphStyle(
        "DarkTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=26,
        leading=30,
        textColor=WHITE,
        alignment=1,
        spaceAfter=4
    )

    subtitle_style = ParagraphStyle(
        "DarkSubtitle",
        parent=styles["Normal"],
        fontSize=8,
        leading=12,
        textColor=MUTED,
        alignment=1
    )

    heading_style = ParagraphStyle(
        "DarkHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=12,
        leading=16,
        textColor=WHITE,
        spaceBefore=9,
        spaceAfter=7
    )

    normal_style = ParagraphStyle(
        "DarkNormal",
        parent=styles["Normal"],
        fontSize=8,
        leading=12,
        textColor=WHITE,
        wordWrap="CJK"
    )

    muted_style = ParagraphStyle(
        "DarkMuted",
        parent=styles["Normal"],
        fontSize=7,
        leading=10,
        textColor=MUTED
    )

    accent_style = ParagraphStyle(
        "DarkAccent",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=9,
        leading=13,
        textColor=PURPLE
    )

    score_style = ParagraphStyle(
        "DarkScore",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        leading=22,
        textColor=WHITE,
        alignment=1
    )

    small_white = ParagraphStyle(
        "SmallWhite",
        parent=normal_style,
        fontSize=7,
        leading=10
    )

    # ==========================================
    # HELPER FUNCTIONS
    # ==========================================

    def safe(value):

        return escape(str(value or "Not available"))

    def para(value, style=normal_style):

        return Paragraph(
            safe(value),
            style
        )

    def compact_list(values):

        if not values:
            return "None detected"

        return ", ".join(
            str(value) for value in values
        )

    def section(title, content):

        header = Table(
            [[Paragraph(safe(title), accent_style)]],
            colWidths=[178 * mm]
        )

        header.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PANEL_ALT),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6)
            ])
        )

        body = Table(
            [[content]],
            colWidths=[178 * mm]
        )

        body.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), PANEL),
                ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
                ("LEFTPADDING", (0, 0), (-1, -1), 9),
                ("RIGHTPADDING", (0, 0), (-1, -1), 9),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP")
            ])
        )

        return [header, body, Spacer(1, 7)]

    # ==========================================
    # PAGE BACKGROUND AND FOOTER
    # ==========================================

    def draw_page(canvas_obj, document):

        canvas_obj.saveState()

        canvas_obj.setFillColor(BG)

        canvas_obj.rect(
            0,
            0,
            A4[0],
            A4[1],
            fill=1,
            stroke=0
        )

        # Top accent line

        canvas_obj.setFillColor(PURPLE)

        canvas_obj.rect(
            0,
            A4[1] - 3,
            A4[0],
            3,
            fill=1,
            stroke=0
        )

        # Footer

        canvas_obj.setStrokeColor(BORDER)

        canvas_obj.line(
            15 * mm,
            13 * mm,
            A4[0] - 15 * mm,
            13 * mm
        )

        canvas_obj.setFillColor(MUTED)

        canvas_obj.setFont(
            "Helvetica",
            7
        )

        canvas_obj.drawString(
            15 * mm,
            8 * mm,
            "ResumeIQ V4 | AI Resume Analysis"
        )

        canvas_obj.drawRightString(
            A4[0] - 15 * mm,
            8 * mm,
            f"Page {document.page}"
        )

        canvas_obj.restoreState()

    # ==========================================
    # STORY
    # ==========================================

    story = []

    # ==========================================
    # PAGE 1 - RESUME OVERVIEW
    # ==========================================

    story.append(Spacer(1, 5))

    story.append(
        para(
            "ResumeIQ V4",
            title_style
        )
    )

    story.append(
        para(
            "PREMIUM AI-POWERED RESUME ANALYSIS REPORT",
            subtitle_style
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        para(
            "RESUME: " + record["filename"],
            muted_style
        )
    )

    story.append(Spacer(1, 8))

    story.append(
        para(
            "01 / OVERALL PERFORMANCE",
            heading_style
        )
    )

    # Score cards

    score_items = [

        (
            "OVERALL MATCH",
            result.get("overall_score")
        ),

        (
            "SKILL MATCH",
            result.get("skill_score")
        ),

        (
            "SEMANTIC MATCH",
            result.get("semantic_score")
        ),

        (
            "KEYWORD COVERAGE",
            result.get("keyword_score")
        )

    ]

    score_cards = []

    for label, value in score_items:

        display_value = (
            f"{value}/100"
            if value is not None
            else "N/A"
        )

        card_content = [

            Paragraph(
                safe(label),
                muted_style
            ),

            Spacer(1, 5),

            Paragraph(
                safe(display_value),
                score_style
            )

        ]

        if isinstance(value, (int, float)):

            bar = Table(
                [[""]],
                colWidths=[
                    max(1, min(100, value)) * 0.38 * mm
                ],
                rowHeights=[3]
            )

            bar.setStyle(
                TableStyle([
                    ("BACKGROUND", (0, 0), (-1, -1), PURPLE)
                ])
            )

            card_content.append(Spacer(1, 5))
            card_content.append(bar)

        score_cards.append(card_content)

    score_table = Table(
        [score_cards],
        colWidths=[44.5 * mm] * 4
    )

    score_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PANEL),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 5),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("TOPPADDING", (0, 0), (-1, -1), 9),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 9)
        ])
    )

    story.append(score_table)

    # ==========================================
    # RESUME PROFILE
    # ==========================================

    story.append(
        para(
            "02 / RESUME PROFILE",
            heading_style
        )
    )

    profile_rows = [

        ["EMAIL", compact_list(profile.get("email", []))],

        ["PHONE", compact_list(profile.get("phone", []))],

        ["LINKEDIN", compact_list(profile.get("linkedin", []))],

        ["GITHUB", compact_list(profile.get("github", []))],

        ["WORD COUNT", str(profile.get("word_count", "N/A"))],

        ["CHARACTERS", str(profile.get("character_count", "N/A"))]

    ]

    profile_data = []

    for label, value in profile_rows:

        profile_data.append([
            para(label, muted_style),
            para(value, small_white)
        ])

    profile_table = Table(
        profile_data,
        colWidths=[37 * mm, 141 * mm]
    )

    profile_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PANEL),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.3, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5)
        ])
    )

    story.append(profile_table)

    # ==========================================
    # SKILLS ANALYSIS
    # ==========================================

    story.append(
        para(
            "03 / SKILLS ANALYSIS",
            heading_style
        )
    )

    skill_sections = [

        ("MATCHED REQUIRED SKILLS",
         result.get("matched_skills", []),
         GREEN),

        ("MISSING REQUIRED SKILLS",
         result.get("missing_skills", []),
         RED),

        ("MATCHED PREFERRED SKILLS",
         result.get("optional_matched", []),
         GREEN),

        ("MISSING PREFERRED SKILLS",
         result.get("optional_missing", []),
         MUTED)

    ]

    skill_cells = []

    for title, values, color in skill_sections:

        skill_text = compact_list(values)

        content = [
            Paragraph(
                safe(title),
                ParagraphStyle(
                    "SkillHeading" + title[:4],
                    parent=muted_style,
                    textColor=color,
                    fontName="Helvetica-Bold"
                )
            ),

            Spacer(1, 4),

            Paragraph(
                safe(skill_text),
                small_white
            )
        ]

        skill_cells.append(content)

    skill_table = Table(
        [
            [skill_cells[0], skill_cells[1]],
            [skill_cells[2], skill_cells[3]]
        ],
        colWidths=[89 * mm, 89 * mm]
    )

    skill_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), PANEL),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8)
        ])
    )

    story.append(skill_table)

    # ==========================================
    # RESUME SECTIONS
    # ==========================================

    story.append(
        para(
            "04 / RESUME SECTION CHECK",
            heading_style
        )
    )

    found = compact_list(
        result.get("found_sections", [])
    )

    missing = compact_list(
        result.get("missing_sections", [])
    )

    section_content = [
        Paragraph("DETECTED SECTIONS", accent_style),
        Spacer(1, 3),
        para(found, small_white),
        Spacer(1, 7),
        Paragraph("SECTIONS TO REVIEW", accent_style),
        Spacer(1, 3),
        para(missing, small_white)
    ]

    story.extend(
        section(
            "RESUME STRUCTURE",
            section_content
        )
    )

    # ==========================================
    # PAGE 2 - CAREER INTELLIGENCE
    # ==========================================

    story.append(PageBreak())

    story.append(Spacer(1, 5))

    story.append(
        para(
            "Career Intelligence",
            title_style
        )
    )

    story.append(
        para(
            "JOB MATCHING / RECOMMENDATIONS / IMPROVEMENTS",
            subtitle_style
        )
    )

    story.append(Spacer(1, 8))

    # ==========================================
    # IMPORTANT KEYWORDS
    # ==========================================

    story.append(
        para(
            "05 / JOB KEYWORD ANALYSIS",
            heading_style
        )
    )

    keyword_content = [

        Paragraph(
            "IMPORTANT JOB KEYWORDS",
            accent_style
        ),

        Spacer(1, 4),

        para(
            compact_list(
                result.get("important_keywords", [])
            ),
            small_white
        ),

        Spacer(1, 8),

        Paragraph(
            "MATCHED KEYWORDS",
            ParagraphStyle(
                "MatchedHeading",
                parent=accent_style,
                textColor=GREEN
            )
        ),

        Spacer(1, 4),

        para(
            compact_list(
                result.get("matched_keywords", [])
            ),
            small_white
        )

    ]

    story.extend(
        section(
            "KEYWORD COVERAGE",
            keyword_content
        )
    )

    # ==========================================
    # JOB ROLE RECOMMENDATIONS
    # ==========================================

    story.append(
        para(
            "06 / SUGGESTED JOB ROLES",
            heading_style
        )
    )

    role_data = [[

        para("JOB ROLE", muted_style),

        para("MATCH", muted_style),

        para("MATCHED SKILLS", muted_style)

    ]]

    for role in result.get("role_recommendations", []):

        role_name = role.get("role", "Unknown")

        if role.get("target_role"):

            role_name += " (TARGET)"

        role_data.append([

            para(role_name, small_white),

            Paragraph(
                safe(str(role.get("score", 0)) + "%"),
                accent_style
            ),

            para(
                compact_list(
                    role.get("matched", [])
                ),
                small_white
            )

        ])

    role_table = Table(
        role_data,
        colWidths=[49 * mm, 22 * mm, 107 * mm],
        repeatRows=1
    )

    role_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), PANEL_ALT),
            ("BACKGROUND", (0, 1), (-1, -1), PANEL),
            ("BOX", (0, 0), (-1, -1), 0.5, BORDER),
            ("INNERGRID", (0, 0), (-1, -1), 0.4, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, -1), "CENTER"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7)
        ])
    )

    story.append(role_table)

    story.append(Spacer(1, 8))

    # ==========================================
    # TARGET JOB ROLE
    # ==========================================

    target_role = result.get("target_role")

    target_content = [

        Paragraph(
            "TARGET JOB ROLE",
            muted_style
        ),

        Spacer(1, 4),

        Paragraph(
            safe(target_role or "Not identified"),
            accent_style
        )

    ]

    story.extend(
        section(
            "CAREER TARGET",
            target_content
        )
    )

    # ==========================================
    # AI IMPROVEMENT SUGGESTIONS
    # ==========================================

    story.append(
        para(
            "07 / AI IMPROVEMENT SUGGESTIONS",
            heading_style
        )
    )

    suggestions = result.get("suggestions", [])

    suggestion_content = []

    if suggestions:

        for number, suggestion in enumerate(
            suggestions,
            start=1
        ):

            suggestion_content.append(
                Paragraph(
                    f"<font color='#A78BFA'><b>{number}.</b></font> "
                    + safe(suggestion),
                    small_white
                )
            )

            suggestion_content.append(
                Spacer(1, 5)
            )

    else:

        suggestion_content.append(
            para(
                "No suggestions available.",
                small_white
            )
        )

    story.extend(
        section(
            "PERSONALIZED RECOMMENDATIONS",
            suggestion_content
        )
    )

    # ==========================================
    # ANALYSIS METHOD
    # ==========================================

    story.append(
        para(
            "08 / ANALYSIS INFORMATION",
            heading_style
        )
    )

    method = result.get(
        "semantic_method",
        "Not specified"
    )

    note = result.get(
        "analysis_note",
        "Scores are estimates for decision support."
    )

    info_content = [

        Paragraph(
            "MATCHING METHOD: " + safe(method),
            small_white
        ),

        Spacer(1, 4),

        Paragraph(
            safe(note),
            muted_style
        )

    ]

    story.extend(
        section(
            "TECHNICAL DETAILS",
            info_content
        )
    )

    # ==========================================
    # DISCLAIMER
    # ==========================================

    story.append(
        Spacer(1, 5)
    )

    disclaimer = Paragraph(
        "<b>DISCLAIMER</b><br/>"
        "This report provides automated estimates for "
        "career decision support. It is not an official "
        "ATS score, hiring prediction or guarantee of employment. "
        "Only include skills and experience that you genuinely possess.",
        muted_style
    )

    story.append(disclaimer)

    # ==========================================
    # BUILD PDF
    # ==========================================

    doc.build(
        story,
        onFirstPage=draw_page,
        onLaterPages=draw_page
    )

    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="ResumeIQ_V4_Premium_Dark_Report.pdf",
        mimetype="application/pdf"
    )



# =====================================
# FILE SIZE ERROR
# =====================================

@app.errorhandler(413)
def file_too_large(error):

    flash("Maximum file size is 8 MB.")

    return redirect(url_for("index"))


# =====================================
# RUN APPLICATION
# =====================================

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )
