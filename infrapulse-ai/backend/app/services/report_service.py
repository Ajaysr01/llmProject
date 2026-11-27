"""PDF report generation using ReportLab."""
import io
from datetime import datetime
from typing import Optional
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY


# Color palette
NAVY = colors.HexColor("#0f172a")
BLUE = colors.HexColor("#2563eb")
LIGHT_BLUE = colors.HexColor("#dbeafe")
GRAY = colors.HexColor("#64748b")
LIGHT_GRAY = colors.HexColor("#f1f5f9")
RED = colors.HexColor("#dc2626")
AMBER = colors.HexColor("#d97706")
GREEN = colors.HexColor("#16a34a")
WHITE = colors.white


def get_styles():
    styles = getSampleStyleSheet()
    custom = {
        "title": ParagraphStyle("title", parent=styles["Title"],
            fontSize=22, textColor=NAVY, spaceAfter=6, fontName="Helvetica-Bold"),
        "subtitle": ParagraphStyle("subtitle", parent=styles["Normal"],
            fontSize=12, textColor=GRAY, spaceAfter=12),
        "section_heading": ParagraphStyle("section_heading", parent=styles["Heading1"],
            fontSize=14, textColor=NAVY, fontName="Helvetica-Bold",
            spaceBefore=14, spaceAfter=6, borderPadding=(4, 0, 4, 0)),
        "sub_heading": ParagraphStyle("sub_heading", parent=styles["Heading2"],
            fontSize=11, textColor=BLUE, fontName="Helvetica-Bold",
            spaceBefore=8, spaceAfter=4),
        "body": ParagraphStyle("body", parent=styles["Normal"],
            fontSize=9.5, textColor=colors.HexColor("#1e293b"),
            leading=14, spaceAfter=4, alignment=TA_JUSTIFY),
        "bullet": ParagraphStyle("bullet", parent=styles["Normal"],
            fontSize=9.5, textColor=colors.HexColor("#1e293b"),
            leading=14, spaceAfter=3, leftIndent=12, bulletIndent=0),
        "source": ParagraphStyle("source", parent=styles["Normal"],
            fontSize=8, textColor=GRAY, leading=11, spaceAfter=2),
        "badge_high": ParagraphStyle("badge_high", parent=styles["Normal"],
            fontSize=9, textColor=RED, fontName="Helvetica-Bold"),
        "badge_medium": ParagraphStyle("badge_medium", parent=styles["Normal"],
            fontSize=9, textColor=AMBER, fontName="Helvetica-Bold"),
        "badge_low": ParagraphStyle("badge_low", parent=styles["Normal"],
            fontSize=9, textColor=GREEN, fontName="Helvetica-Bold"),
        "footer": ParagraphStyle("footer", parent=styles["Normal"],
            fontSize=8, textColor=GRAY, alignment=TA_CENTER),
    }
    return custom


def severity_style(sev: str, styles: dict):
    sev = (sev or "").lower()
    if sev == "high":
        return styles["badge_high"]
    if sev == "medium":
        return styles["badge_medium"]
    return styles["badge_low"]


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(GRAY)
    page_num = canvas.getPageNumber()
    canvas.drawCentredString(A4[0] / 2, 1.5 * cm, f"Page {page_num} | InfraPulse AI — Confidential")
    canvas.restoreState()


def generate_digest_pdf(
    project_name: str,
    project_location: str,
    reporting_period: str,
    week_start: str,
    week_end: str,
    digest_content: dict,
    generated_at: Optional[datetime] = None,
) -> bytes:
    """Generate a professional PDF digest. Returns PDF bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=2.5 * cm,
        leftMargin=2.5 * cm,
        topMargin=2.5 * cm,
        bottomMargin=2.5 * cm,
    )

    styles = get_styles()
    story = []
    generated_at = generated_at or datetime.utcnow()

    # ─── HEADER ───────────────────────────────────────────────────────────────
    # Branding bar (table with colored background)
    header_data = [[
        Paragraph("InfraPulse AI", ParagraphStyle("brand", fontSize=16,
            textColor=WHITE, fontName="Helvetica-Bold")),
        Paragraph("Weekly Executive Digest", ParagraphStyle("brand2", fontSize=11,
            textColor=LIGHT_BLUE, alignment=TA_LEFT)),
    ]]
    header_table = Table(header_data, colWidths=["50%", "50%"])
    header_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("PADDING", (0, 0), (-1, -1), 12),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(header_table)
    story.append(Spacer(1, 0.4 * cm))

    # Project info
    story.append(Paragraph(project_name, styles["title"]))
    story.append(Paragraph(f"📍 {project_location}", styles["subtitle"]))

    meta_data = [[
        Paragraph(f"<b>Reporting Period:</b> {reporting_period}", styles["body"]),
        Paragraph(f"<b>Period:</b> {week_start} to {week_end}", styles["body"]),
        Paragraph(f"<b>Generated:</b> {generated_at.strftime('%Y-%m-%d %H:%M UTC')}", styles["body"]),
    ]]
    meta_table = Table(meta_data, colWidths=["33%", "33%", "34%"])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), LIGHT_GRAY),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 0.6 * cm))
    story.append(HRFlowable(width="100%", thickness=2, color=BLUE))
    story.append(Spacer(1, 0.4 * cm))

    # ─── EXECUTIVE SUMMARY ───────────────────────────────────────────────────
    exec_summary = digest_content.get("executive_summary", "")
    if exec_summary:
        story.append(Paragraph("Executive Summary", styles["section_heading"]))
        story.append(Paragraph(exec_summary, styles["body"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── OVERALL STATUS ──────────────────────────────────────────────────────
    overall = digest_content.get("overall_project_status", {})
    if overall:
        story.append(Paragraph("Overall Project Status", styles["section_heading"]))
        status_color = {
            "On Track": GREEN, "At Risk": AMBER,
            "Delayed": AMBER, "Critical": RED
        }.get(overall.get("status", ""), GRAY)

        status_items = []
        if overall.get("status"):
            status_items.append(["Status", overall["status"]])
        if overall.get("current_completion_percentage") is not None:
            status_items.append(["Current Completion", f"{overall['current_completion_percentage']}%"])
        if overall.get("previous_completion_percentage") is not None:
            status_items.append(["Previous Completion", f"{overall['previous_completion_percentage']}%"])
        if overall.get("progress_this_week"):
            status_items.append(["Progress This Week", overall["progress_this_week"]])
        if overall.get("key_concern"):
            status_items.append(["Key Concern", overall["key_concern"]])

        if status_items:
            st = Table(status_items, colWidths=["35%", "65%"])
            st.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (0, -1), LIGHT_GRAY),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("PADDING", (0, 0), (-1, -1), 7),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
                ("TEXTCOLOR", (1, 0), (1, 0), status_color),
                ("FONTNAME", (1, 0), (1, 0), "Helvetica-Bold"),
            ]))
            story.append(st)
        story.append(Spacer(1, 0.3 * cm))

    # ─── KEY DEVELOPMENTS ────────────────────────────────────────────────────
    key_devs = digest_content.get("key_developments", [])
    if key_devs:
        story.append(Paragraph("Key Developments This Week", styles["section_heading"]))
        for dev in key_devs:
            story.append(Paragraph(f"• <b>{dev.get('title', '')}</b>", styles["bullet"]))
            story.append(Paragraph(f"  {dev.get('description', '')}", styles["body"]))
            if dev.get("source"):
                story.append(Paragraph(f"  Source: {dev['source']}", styles["source"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── PROGRESS AND MILESTONES ─────────────────────────────────────────────
    milestones = digest_content.get("progress_and_milestones", [])
    if milestones:
        story.append(Paragraph("Progress and Milestones", styles["section_heading"]))
        ms_data = [["Milestone", "Status", "Details"]]
        for ms in milestones:
            status_text = ms.get("status", "").replace("_", " ").title()
            ms_data.append([
                Paragraph(ms.get("milestone", ""), styles["body"]),
                Paragraph(status_text, styles["body"]),
                Paragraph(ms.get("detail", ""), styles["body"]),
            ])
        ms_table = Table(ms_data, colWidths=["30%", "20%", "50%"])
        ms_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ]))
        story.append(ms_table)
        story.append(Spacer(1, 0.3 * cm))

    # ─── BUDGET & SCHEDULE ───────────────────────────────────────────────────
    budget_schedule = digest_content.get("budget_and_schedule", {})
    if budget_schedule:
        story.append(Paragraph("Budget and Schedule", styles["section_heading"]))
        story.append(Paragraph(
            f"<b>Budget Status:</b> {budget_schedule.get('budget_status', 'N/A')} | "
            f"<b>Schedule Status:</b> {budget_schedule.get('schedule_status', 'N/A')}",
            styles["body"]
        ))
        for detail in budget_schedule.get("details", []):
            story.append(Paragraph(f"• {detail}", styles["bullet"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── RISKS ───────────────────────────────────────────────────────────────
    risks = digest_content.get("new_and_escalating_risks", [])
    if risks:
        story.append(Paragraph("New and Escalating Risks", styles["section_heading"]))
        risk_data = [["Severity", "Status", "Risk", "Potential Impact"]]
        for risk in risks:
            risk_data.append([
                Paragraph(risk.get("severity", "").upper(), styles[f"badge_{risk.get('severity', 'low').lower()}"]),
                Paragraph(risk.get("status", "").title(), styles["body"]),
                Paragraph(risk.get("risk", ""), styles["body"]),
                Paragraph(risk.get("impact", ""), styles["body"]),
            ])
        risk_table = Table(risk_data, colWidths=["12%", "12%", "43%", "33%"])
        risk_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ]))
        story.append(risk_table)
        story.append(Spacer(1, 0.3 * cm))

    # ─── UNRESOLVED ISSUES ───────────────────────────────────────────────────
    unresolved = digest_content.get("unresolved_issues", [])
    if unresolved:
        story.append(Paragraph("Unresolved Issues", styles["section_heading"]))
        for issue in unresolved:
            weeks = issue.get("weeks_unresolved")
            weeks_str = f" ({weeks} week(s) unresolved)" if weeks else ""
            story.append(Paragraph(f"• <b>{issue.get('issue', '')}</b>{weeks_str}", styles["bullet"]))
            if issue.get("last_status"):
                story.append(Paragraph(f"  Status: {issue['last_status']}", styles["body"]))
            if issue.get("source"):
                story.append(Paragraph(f"  Source: {issue['source']}", styles["source"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── INCONSISTENCIES ─────────────────────────────────────────────────────
    inconsistencies = digest_content.get("cross_document_inconsistencies", [])
    if inconsistencies:
        story.append(Paragraph("Cross-Document Inconsistencies", styles["section_heading"]))
        for inc in inconsistencies:
            story.append(Paragraph(f"• <b>{inc.get('topic', '')}</b>: {inc.get('finding', '')}", styles["bullet"]))
            sources = inc.get("sources", [])
            if sources:
                story.append(Paragraph(f"  Sources: {' | '.join(sources)}", styles["source"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── DECISIONS REQUIRED ──────────────────────────────────────────────────
    decisions = digest_content.get("decisions_required", [])
    if decisions:
        story.append(Paragraph("Decisions Requiring Management Attention", styles["section_heading"]))
        for dec in decisions:
            urgency = dec.get("urgency", "").replace("_", " ").title()
            story.append(Paragraph(
                f"• <b>{dec.get('decision', '')}</b> [<i>{urgency}</i>]",
                styles["bullet"]
            ))
            if dec.get("context"):
                story.append(Paragraph(f"  {dec['context']}", styles["body"]))
        story.append(Spacer(1, 0.3 * cm))

    # ─── RECOMMENDED ACTIONS ─────────────────────────────────────────────────
    actions = digest_content.get("recommended_actions", [])
    if actions:
        story.append(Paragraph("Recommended Actions", styles["section_heading"]))
        for action in actions:
            responsible = action.get("responsible") or "Not specified"
            timeline = action.get("timeline") or "ASAP"
            story.append(Paragraph(
                f"• {action.get('action', '')} — <i>{responsible}</i> | <i>{timeline}</i>",
                styles["bullet"]
            ))
        story.append(Spacer(1, 0.3 * cm))

    # ─── SOURCES ─────────────────────────────────────────────────────────────
    sources = digest_content.get("supporting_sources", [])
    if sources:
        story.append(PageBreak())
        story.append(Paragraph("Supporting Sources", styles["section_heading"]))
        source_data = [["Document", "Type", "Period", "Contribution"]]
        for src in sources:
            source_data.append([
                Paragraph(src.get("filename", ""), styles["source"]),
                Paragraph(src.get("type", ""), styles["source"]),
                Paragraph(src.get("reporting_period", ""), styles["source"]),
                Paragraph(src.get("key_contributions", ""), styles["source"]),
            ])
        src_table = Table(source_data, colWidths=["28%", "15%", "15%", "42%"])
        src_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("PADDING", (0, 0), (-1, -1), 5),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e2e8f0")),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, LIGHT_GRAY]),
        ]))
        story.append(src_table)

    # ─── DATA LIMITATIONS ────────────────────────────────────────────────────
    limitations = digest_content.get("data_limitations")
    if limitations:
        story.append(Spacer(1, 0.4 * cm))
        story.append(HRFlowable(width="100%", thickness=0.5, color=GRAY))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph(f"<i>Data Limitations: {limitations}</i>", styles["source"]))

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    return buffer.getvalue()
