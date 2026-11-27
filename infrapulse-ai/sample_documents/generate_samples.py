"""
Sample data generator for NH-XYZ Highway Expansion demonstration.
Creates fictional infrastructure project documents as text files, then converts to PDF.
Run this script after the backend is set up.
"""
import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

SAMPLE_DOCS_DIR = Path(__file__).parent


WEEK_46_PROGRESS = """
NH-XYZ HIGHWAY EXPANSION PROJECT
Weekly Progress Report — Week 46 (November 10–16, 2026)
Prepared by: Project Management Office
Reporting Period: 2026-W46
Date: November 16, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI. NH-XYZ Highway Expansion does not represent a real project.]

1. EXECUTIVE OVERVIEW
This report covers activities from November 10 to November 16, 2026 for the NH-XYZ Highway Expansion project.

Overall project completion stands at 54% as of this reporting period. Construction activities remain on the critical path with the main carriageway extension progressing as planned.

2. PROGRESS SUMMARY
- Overall Project Completion: 54%
- Main Carriageway: 61% complete
- Bridge Construction (Section B-7): 38% complete
- Drainage Works: 72% complete
- Earthworks: 95% complete (substantially complete)
- Utility Relocation: 48% complete

3. BUDGET STATUS
- Total Approved Budget: USD 48,500,000
- Expenditure to Date: USD 25,340,000 (52.2% of budget)
- Budget variance: Within acceptable tolerance (+0.8% over schedule-based projection)
- No budget overrun reported this period.

4. MATERIAL AND SUPPLY STATUS
- Cement supply: Normal. All deliveries on schedule.
- Steel reinforcement bars: Stock levels adequate (3-week buffer maintained).
- Aggregate supply: Normal.
- Bitumen: Sufficient inventory for planned works.

5. MILESTONES
- Milestone M-01 (Earthworks Completion): Expected December 5, 2026 — On track
- Milestone M-02 (Bridge Deck Completion, Section B-7): Expected January 15, 2027 — On track
- Milestone M-03 (Main Carriageway Layer 1): Expected December 20, 2026 — On track
- Project Planned Completion: May 30, 2027

6. REGULATORY AND ENVIRONMENTAL STATUS
- Environmental Clearance Certificate (ECC): Application submitted October 2026. Approval still PENDING from the Regional Environmental Authority. No response received. Expected decision: December 2026.
- Road Safety Audit (Phase 2): Scheduled for December 2026.
- Utility Shifting Approvals: All obtained.

7. WORKFORCE
- Workers on site: 342
- Equipment deployed: 28 heavy machinery units
- No labor disputes or safety incidents this week.

8. RISKS AND ISSUES
- Risk R-001: Environmental clearance approval delay. If ECC is not received by December 2026, certain earthworks in the eastern section cannot proceed, potentially delaying the project by 4–6 weeks.
- Risk R-002: Monsoon-season soil instability in Section C. Currently being monitored.
- No new safety incidents reported.

9. UPCOMING ACTIVITIES (WEEK 47)
- Continue main carriageway works
- Begin bridge deck formwork at Section B-7
- Submit follow-up correspondence to environmental authority regarding ECC
- Internal review meeting on contractor payment certificates
"""

WEEK_46_CONTRACTOR = """
NH-XYZ HIGHWAY EXPANSION
Contractor Weekly Update — Week 46
Contractor: Greenfield Infrastructure Ltd.
Reporting Period: 2026-W46
Date: November 16, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

SITE ACTIVITIES THIS WEEK:

Carriageway Works:
- Subbase compaction completed in Chainage 12+500 to 15+200 (2.7 km).
- Wet mix macadam (WMM) layer applied at Chainage 10+000 to 12+500.
- Currently 61% of main carriageway subbase is complete.

Bridge Works — Section B-7:
- Pile cap construction at Pier P-3 is 60% complete.
- Formwork preparation underway for Pier P-4.
- Bridge progress: 38% overall.

Drainage:
- Box culvert installed at Chainage 14+800.
- Side drain construction progressing at Chainage 11+000 to 13+500.

MATERIAL STATUS:
All materials are adequately stocked. Cement delivered as scheduled on November 12.
No supply issues encountered this week.

WORKFORCE AND EQUIPMENT:
- Labor deployed: 342 workers across all sections.
- Equipment: 12 excavators, 8 compactors, 5 concrete pumps, 3 cranes.

PROGRESS: 54% overall project completion as reported.

SAFETY: Zero lost-time incidents this week. Daily toolbox talks conducted.

CONCERNS:
None reported for this period.
"""

WEEK_46_FINANCIAL = """
NH-XYZ HIGHWAY EXPANSION
Financial Progress Report — Week 46
Prepared by: Finance Department
Reporting Period: 2026-W46
Report Date: November 17, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

1. BUDGET SUMMARY
Total Contract Value: USD 48,500,000
Total Expenditure to Date: USD 25,340,000
Remaining Budget: USD 23,160,000
Expenditure as % of Contract: 52.2%
Projected Final Cost: USD 48,700,000 (slight overrun projected)

2. PAYMENT CERTIFICATES
- Payment Certificate No. 18 (October 2026): USD 2,100,000 — Processed
- Payment Certificate No. 19 (November 2026): USD 1,850,000 — Submitted, under review

3. CONTINGENCY
Contingency utilized: USD 180,000 of USD 1,500,000 (12% utilized)

4. VARIATIONS/CHANGE ORDERS
- Variation Order VO-05: Additional drainage at Chainage 13+400 — USD 95,000 — Approved
- Variation Order VO-06: Revised retaining wall design at Section C — USD 148,000 — Under Review

5. KEY OBSERVATIONS
Budget performance remains within acceptable tolerance. The slight projected overrun of USD 200,000 is attributable to unforeseen utility relocation costs in Section A. No significant financial risk at this stage.
"""

WEEK_47_PROGRESS = """
NH-XYZ HIGHWAY EXPANSION PROJECT
Weekly Progress Report — Week 47 (November 17–23, 2026)
Prepared by: Project Management Office
Reporting Period: 2026-W47
Date: November 23, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI. NH-XYZ Highway Expansion does not represent a real project.]

1. EXECUTIVE OVERVIEW
This report covers the period November 17–23, 2026. This week saw accelerated carriageway progress offset by a new material supply disruption and an ongoing environmental clearance challenge.

Overall project completion: 61% (increased from 54% last week — a gain of 7 percentage points).

2. PROGRESS SUMMARY
- Overall Project Completion: 61% (previous week: 54%)
- Main Carriageway: 70% complete (previous week: 61%)
- Bridge Construction (Section B-7): 44% complete (previous week: 38%)
- Drainage Works: 75% complete (previous week: 72%)
- Earthworks: 96% complete
- Utility Relocation: 55% complete

3. BUDGET STATUS
- Total Approved Budget: USD 48,500,000
- Expenditure to Date: USD 27,100,000 (55.9% of budget)
- Weekly expenditure: USD 1,760,000
- NOTE: Projected final cost has been revised upward to USD 49,200,000 due to material price escalation and additional utility relocation works. This represents a projected overrun of USD 700,000 (1.4% of contract value).

4. MATERIAL AND SUPPLY STATUS
⚠ CRITICAL ISSUE: Cement supply disruption.
Our primary cement supplier (Himalaya Cement Ltd.) has notified us that production at their facility has been temporarily suspended due to a kiln maintenance emergency. Expected resumption: December 1, 2026.
- Current cement stock on site: 8 days of supply.
- If supply is not restored by November 30, bridge and culvert concrete works will be forced to halt.
- Alternative supplier identified (Eastern Cements) but at a 12% higher unit price.
- Contractor has submitted a formal notification of potential delay.

Steel reinforcement: Normal. No issues.
Bitumen: Normal.

5. MILESTONES
- Milestone M-01 (Earthworks Completion): Expected December 5, 2026 — On track
- Milestone M-02 (Bridge Deck Completion, Section B-7): Now expected February 5, 2027 (previously January 15, 2027). Delay of 21 days due to cement supply risk and weather conditions.
- Milestone M-03 (Main Carriageway Layer 1): Expected December 20, 2026 — Monitoring closely.
- Project Planned Completion: Under review. Contractor has requested a revised completion schedule assessment.

6. REGULATORY AND ENVIRONMENTAL STATUS
- Environmental Clearance Certificate (ECC): Still PENDING. The Regional Environmental Authority has requested additional documentation (soil impact study for eastern section embankment). Documentation being prepared. New expected approval date: January 2027.
- This delay extends the ECC risk. Works in Section E (eastern approach) cannot commence until ECC is received.

7. SAFETY
- One minor incident reported: Worker sustained a minor laceration at Section B-7. First aid administered. Not a lost-time injury.
- Safety audit scheduled for November 28.

8. CONTRACTOR REQUEST
Contractor Greenfield Infrastructure Ltd. has formally requested a contract time extension of 3 weeks due to: (1) cement supply disruption and (2) extended environmental clearance timeline. This requires formal management review and decision.

9. RISKS AND ISSUES
- Risk R-001: Environmental clearance — ESCALATED. Original expected approval was December 2026; now revised to January 2027. This directly affects Section E commencement.
- Risk R-003 (NEW): Cement supply disruption — HIGH severity. 8 days of on-site stock remaining. If not resolved by November 30, concrete works will halt.
- Risk R-004 (NEW): Budget overrun — MEDIUM. Revised cost projection indicates USD 700,000 overrun (1.4%).
- Risk R-002: Monsoon soil instability in Section C — Ongoing monitoring. No deterioration.

10. UPCOMING ACTIVITIES (WEEK 48)
- Emergency procurement meeting with Eastern Cements (alternative supplier)
- Management decision required on contractor time extension request
- Complete bridge deck formwork at Section B-7
- Submit soil impact study to Environmental Authority
"""

WEEK_47_CONTRACTOR = """
NH-XYZ HIGHWAY EXPANSION
Contractor Weekly Update — Week 47
Contractor: Greenfield Infrastructure Ltd.
Reporting Period: 2026-W47
Date: November 23, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

SITE ACTIVITIES THIS WEEK:

Carriageway Works:
- Wet mix macadam (WMM) application completed at Chainage 10+000 to 15+500 (5.5 km this week).
- Carriageway progress accelerated due to favorable weather.
- Main carriageway now 70% complete.

Bridge Works — Section B-7:
- Pile cap construction at Pier P-3 completed.
- Pier column reinforcement placed at P-4.
- Bridge progress: 44% overall.

MATERIAL SITUATION — URGENT:
⚠ Cement supply suspended by Himalaya Cement Ltd. due to kiln emergency.
On-site stock: approximately 8 days remaining.
Alternative supplier Eastern Cements has been contacted. Lead time: 7-10 days. Unit cost: 12% higher than current contract rate.
If alternative source is not approved by November 27, concrete works will halt from December 1.

FORMAL NOTIFICATION:
Greenfield Infrastructure Ltd. hereby formally notifies the Project Owner of a Force Majeure-type supply disruption. We request:
1. Approval to procure cement from Eastern Cements at revised rates.
2. Contract time extension of 3 weeks.
3. Cost variation for price differential (estimated USD 85,000).

PROGRESS NOTE:
Overall project completion: 61% as of November 23.

NOTE ON INCONSISTENCY (for demonstration):
[The contractor's internal tracking system shows 63% overall completion based on a different measurement methodology that includes preliminary works. The official progress figure remains 61% as per the agreed measurement basis.]

SAFETY: One minor laceration incident at Section B-7. No lost-time injury.
"""

WEEK_47_FINANCIAL = """
NH-XYZ HIGHWAY EXPANSION
Financial Report — Week 47
Prepared by: Finance Department
Reporting Period: 2026-W47
Report Date: November 24, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

1. BUDGET UPDATE
Total Contract Value: USD 48,500,000
Expenditure to Date (End W47): USD 27,100,000
Weekly Expenditure: USD 1,760,000
Expenditure as % of Contract: 55.9%

Projected Final Cost (Revised): USD 49,200,000
Projected Overrun: USD 700,000 (1.44% of contract)

Causes of projected overrun:
- Utility relocation (unforeseen scope): USD 320,000
- Material price escalation (steel, aggregate): USD 230,000
- Potential cement premium (alternative supplier): USD 85,000 (pending approval)
- Remaining contingency buffer: USD 1,320,000 available

NOTE: The main progress report states a projected overrun of USD 700,000. Finance records indicate the projected overrun is USD 700,000 based on current information. These figures are consistent.

2. PAYMENT STATUS
- PC-19 (November 2026): USD 1,850,000 — Approved and processing
- PC-20 expected: December 15, 2026

3. VARIATION ORDERS
- VO-06 (Retaining wall revision): USD 148,000 — APPROVED this week
- VO-07 (Cement price differential, Eastern Cements): USD 85,000 — PENDING management approval

4. RISK
Financial risk has increased from LOW to MEDIUM this period due to cement supply disruption and potential cost variation.
"""

WEEK_47_ENVIRONMENTAL = """
NH-XYZ HIGHWAY EXPANSION
Environmental Status Report — Week 47
Environmental Coordinator: Dr. Priya Sharma
Reporting Period: 2026-W47
Date: November 23, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

ENVIRONMENTAL CLEARANCE STATUS:
The Environmental Clearance Certificate (ECC) application for the NH-XYZ Highway Expansion remains under review by the Regional Environmental Authority (REA).

New Development:
On November 20, 2026, the REA issued a letter requesting supplementary information:
- Soil percolation test results for eastern embankment (Section E, Chainage 18+000 to 20+500)
- Updated groundwater impact assessment
- Revised dust suppression plan for winter operations

Timeline Impact:
Based on the REA's request, we now estimate ECC approval will not be received before January 2027 (previously expected December 2026).
This will delay commencement of all earthworks in Section E by approximately 4–6 weeks beyond original schedule.

Mitigation Actions Taken:
- Soil testing contractor engaged. Results expected by December 10, 2026.
- Groundwater assessment underway.
- Dust suppression plan revision in preparation.

Air Quality Monitoring:
- PM10 levels at monitoring stations: Within permissible limits (all stations).
- Noise levels: Compliant at Chainage 11+000 and 14+500 receptor points.

Waste Management:
- Construction waste disposal: On track with approved waste management plan.
- No environmental incidents reported this week.

Recommendation:
Management should formally notify the environmental authority of the project timeline impact and request expedited review given the January 2027 estimate.
"""

WEEK_47_MEETING_MINUTES = """
NH-XYZ HIGHWAY EXPANSION
Project Review Meeting — Minutes
Meeting Date: November 22, 2026
Location: Project Site Office
Reporting Period Reference: 2026-W47

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

ATTENDEES:
- Mr. Rajesh Kapoor, Project Director (Chair)
- Ms. Anita Desai, Deputy Project Manager
- Mr. Samuel Osei, Site Engineer
- Dr. Priya Sharma, Environmental Coordinator
- Mr. John Davies (Greenfield Infrastructure Ltd., Contractor Representative)
- Ms. Lakshmi Nair, Finance Manager

AGENDA AND KEY DECISIONS:

1. PROGRESS REVIEW
Mr. Osei confirmed overall project completion of 61% as of November 23, 2026. Progress of 7 percentage points recorded this week due to accelerated carriageway works.

Decision: Progress trajectory is satisfactory. No corrective action required at this stage.

2. CEMENT SUPPLY CRISIS
Mr. Davies presented the contractor's formal notification of cement supply suspension by Himalaya Cement Ltd.
Current on-site stock: 8 days.

DECISION REQUIRED:
The project director must approve procurement from Eastern Cements at a 12% premium. The deadline for this decision is November 27, 2026 to avoid work stoppage.

Action: Mr. Kapoor to escalate to Owner's representative for approval by November 27.
Action: Finance to process VO-07 approval for USD 85,000 cement price differential.

3. CONTRACTOR TIME EXTENSION REQUEST
Mr. Davies presented the request for a 3-week time extension citing (1) cement supply disruption and (2) ECC delay.

Decision: The time extension request is noted. Management will review and issue a formal response within 7 days. The contract provides for time extension due to events outside contractor control.

Action: Legal/contract team to review force majeure applicability.

4. ENVIRONMENTAL CLEARANCE
Dr. Sharma confirmed the REA's request for supplementary information and revised timeline of January 2027.

Decision: Expedited completion of soil testing and groundwater assessment required.
Action: Dr. Sharma to submit all supplementary documents to REA by December 15, 2026.

5. BUDGET
Ms. Nair confirmed revised cost projection of USD 49,200,000, a 1.44% overrun.
Decision: Contingency is adequate to cover projected overrun. Owner to be formally notified per contract terms.

6. AOB
- Safety: Minor laceration incident noted. HSSE team to review and issue revised toolbox talk on hand safety.

NEXT MEETING: November 29, 2026
"""

WEEK_47_RISK = """
NH-XYZ HIGHWAY EXPANSION
Risk Assessment Report — Week 47
Risk Manager: Ms. Fatima Al-Hassan
Reporting Period: 2026-W47
Date: November 24, 2026

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

RISK REGISTER UPDATE

RISK ID: R-001
Category: Regulatory / Environmental
Description: Environmental Clearance Certificate (ECC) delay. The REA has requested additional information, pushing estimated approval to January 2027.
Previous Status (W46): Pending — MEDIUM
Current Status (W47): ESCALATED — HIGH
Impact: Works in Section E (eastern approach, Chainage 18+000–20+500) cannot commence without ECC. Estimated delay impact: 4–6 weeks on Section E works, potential knock-on effect on project completion.
Mitigation: Expedite supplementary documentation. Submit by December 15, 2026. Request formal expedited review.
Owner: Dr. Priya Sharma

RISK ID: R-003 (NEW THIS WEEK)
Category: Supply Chain
Description: Cement supply disruption. Primary supplier (Himalaya Cement Ltd.) has suspended production due to kiln maintenance emergency. On-site stock: 8 days.
Current Status: NEW — HIGH
Impact: If supply not restored or alternative not approved by November 30, concrete works will halt from December 1. Bridge works (Section B-7) and culvert construction affected.
Mitigation: (1) Approve alternative supplier (Eastern Cements) urgently. (2) Consider temporary suspension of cement-dependent works if supply gap occurs.
Owner: Mr. John Davies (Contractor), Mr. Rajesh Kapoor (Decision Authority)
Decision Deadline: November 27, 2026

RISK ID: R-004 (NEW THIS WEEK)
Category: Financial / Budget
Description: Budget overrun projection. Revised project cost estimate is USD 49,200,000 against contract value of USD 48,500,000.
Current Status: NEW — MEDIUM
Impact: USD 700,000 projected overrun. Remaining contingency is USD 1,320,000, which is sufficient to absorb this overrun.
Mitigation: Continue to monitor expenditure. No additional mitigation required at this stage.
Owner: Ms. Lakshmi Nair

RISK ID: R-002
Category: Environmental / Geotechnical
Description: Monsoon-season soil instability in Section C.
Current Status: ONGOING — LOW
Mitigation: Continued monitoring. No deterioration observed this week.

OVERALL RISK RATING FOR PROJECT THIS WEEK: MEDIUM-HIGH
(Elevated from MEDIUM last week due to cement supply crisis and ECC escalation)
"""

WEEK_47_MATERIAL_DELAY = """
NH-XYZ HIGHWAY EXPANSION
Material Delay Notification
From: Greenfield Infrastructure Ltd.
To: NH-XYZ Project Management Office
Date: November 20, 2026
Reference: GIL/MAT/2026/047

[DISCLAIMER: This is fictional demonstration data for InfraPulse AI.]

SUBJECT: Formal Notification — Cement Supply Disruption

Dear Project Team,

We write to formally notify you of a critical material supply disruption affecting the NH-XYZ Highway Expansion project.

DETAILS:
On November 19, 2026, Himalaya Cement Ltd. (our primary cement supplier under Contract Ref. HCL/NH-XYZ/2026) notified us that their manufacturing facility at Raipur has experienced an emergency kiln failure requiring immediate maintenance. Production has been suspended with effect from November 19, 2026.

Himalaya Cement Ltd.'s estimated production resumption date: December 1, 2026 (subject to review).

CURRENT SITE INVENTORY:
Cement (OPC 53-grade): 480 bags (approximately 24 tonnes)
Estimated consumption rate: 3 tonnes per day (at current workload)
Estimated days of supply remaining: 8 days (exhausted approximately November 28, 2026)

IMPACT:
Works requiring cement (concrete):
- Bridge pile caps and columns (Section B-7) — will halt by November 28 if supply not restored.
- Box culvert works — will halt by November 28.
- Drainage invert lining works — will halt by November 28.
Estimated volume of concrete works affected per week: approximately 180 m³.

PROPOSED MITIGATION:
We have identified Eastern Cements Pvt. Ltd. as an alternative supplier. Their product meets IS 269:2015 specifications (OPC 53-grade). Lead time: 7 days from order placement.
Unit cost of Eastern Cements: USD 8.40/bag vs. current USD 7.50/bag (12% premium).
Estimated additional cost for replacement supply period (4 weeks): USD 85,000.

REQUEST:
We formally request:
1. Approval to place an emergency order with Eastern Cements Pvt. Ltd.
2. Processing of Variation Order for cost differential (VO-07).
3. Recognition of this event as a Force Majeure supply disruption for time extension purposes.

DECISION REQUIRED BY: November 27, 2026 to avoid work stoppage.

Yours sincerely,
Mr. John Davies
Site Manager, Greenfield Infrastructure Ltd.
"""


def create_sample_pdfs():
    """Create sample documents as PDF files."""
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        import io

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("title", parent=styles["Title"], fontSize=14, spaceAfter=12)
        body_style = ParagraphStyle("body", parent=styles["Normal"], fontSize=9.5, leading=14, spaceAfter=6)

        documents = [
            ("week46_progress_report.pdf", WEEK_46_PROGRESS),
            ("week46_contractor_update.pdf", WEEK_46_CONTRACTOR),
            ("week46_financial_report.pdf", WEEK_46_FINANCIAL),
            ("week47_progress_report.pdf", WEEK_47_PROGRESS),
            ("week47_contractor_update.pdf", WEEK_47_CONTRACTOR),
            ("week47_financial_report.pdf", WEEK_47_FINANCIAL),
            ("week47_environmental_report.pdf", WEEK_47_ENVIRONMENTAL),
            ("week47_meeting_minutes.pdf", WEEK_47_MEETING_MINUTES),
            ("week47_risk_assessment.pdf", WEEK_47_RISK),
            ("week47_material_delay_notification.pdf", WEEK_47_MATERIAL_DELAY),
        ]

        created = []
        for filename, content in documents:
            filepath = SAMPLE_DOCS_DIR / filename
            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4,
                                    rightMargin=2*cm, leftMargin=2*cm,
                                    topMargin=2*cm, bottomMargin=2*cm)
            story = []
            # Split by lines and add paragraphs
            for line in content.strip().split("\n"):
                line = line.strip()
                if not line:
                    story.append(Spacer(1, 0.2*cm))
                    continue
                # First non-empty line as title
                if not story or all(isinstance(e, Spacer) for e in story):
                    story.append(Paragraph(line, title_style))
                else:
                    # Make section headers bold
                    if line.startswith(("1.", "2.", "3.", "4.", "5.", "6.", "7.", "8.", "9.", "10.")) and line[2:3] == " " and line.upper() == line:
                        story.append(Paragraph(f"<b>{line}</b>", body_style))
                    elif line.startswith("⚠") or line.startswith("NOTE") or line.startswith("DECISION") or line.startswith("RISK ID"):
                        story.append(Paragraph(f"<b>{line}</b>", body_style))
                    else:
                        story.append(Paragraph(line, body_style))

            doc.build(story)
            with open(filepath, "wb") as f:
                f.write(buffer.getvalue())
            created.append(str(filepath))
            print(f"  Created: {filename}")

        return created

    except ImportError as e:
        print(f"Warning: Could not create PDFs ({e}). Creating text files instead.")
        # Fallback: create text files
        documents = [
            ("week46_progress_report.txt", WEEK_46_PROGRESS),
            ("week46_contractor_update.txt", WEEK_46_CONTRACTOR),
            ("week46_financial_report.txt", WEEK_46_FINANCIAL),
            ("week47_progress_report.txt", WEEK_47_PROGRESS),
            ("week47_contractor_update.txt", WEEK_47_CONTRACTOR),
            ("week47_financial_report.txt", WEEK_47_FINANCIAL),
            ("week47_environmental_report.txt", WEEK_47_ENVIRONMENTAL),
            ("week47_meeting_minutes.txt", WEEK_47_MEETING_MINUTES),
            ("week47_risk_assessment.txt", WEEK_47_RISK),
            ("week47_material_delay_notification.txt", WEEK_47_MATERIAL_DELAY),
        ]
        created = []
        for filename, content in documents:
            filepath = SAMPLE_DOCS_DIR / filename
            with open(filepath, "w") as f:
                f.write(content)
            created.append(str(filepath))
            print(f"  Created: {filename}")
        return created


if __name__ == "__main__":
    print("=" * 60)
    print("InfraPulse AI — Sample Data Generator")
    print("NH-XYZ Highway Expansion (Fictional Demonstration Data)")
    print("=" * 60)
    print()
    print("Creating sample documents...")
    created = create_sample_pdfs()
    print(f"\n✅ Created {len(created)} sample documents in: {SAMPLE_DOCS_DIR}")
    print()
    print("Next steps:")
    print("1. Start the backend: cd backend && uvicorn app.main:app --reload")
    print("2. Create a project via the UI or API (POST /api/projects)")
    print("3. Upload week46 documents first, then week47 documents")
    print("4. Generate digests for W46 and W47")
    print("5. Compare the two digests to see temporal intelligence in action")
