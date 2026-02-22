from fpdf import FPDF
from datetime import datetime


SEVERITY_COLORS = {
    "high":   (220, 53,  69),
    "medium": (255, 193, 7),
    "low":    (40,  167, 69),
}


class InspectionReport(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 14)
        self.set_fill_color(30, 30, 30)
        self.set_text_color(255, 255, 255)
        self.cell(0, 12, "SmartInspect AI – Quality Inspection Report", ln=True, fill=True, align="C")
        self.set_text_color(0, 0, 0)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128)
        self.cell(0, 10, f"Generated on {datetime.now().strftime('%Y-%m-%d %H:%M')}  |  Page {self.page_no()}", align="C")


def generate_pdf_report(defects: list[dict], rca_results: list[dict], output_path: str):
    """Generate a structured PDF inspection report."""
    pdf = InspectionReport()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # ── Summary Section ────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(0, 8, "Executive Summary", ln=True, fill=True)
    pdf.ln(2)

    pdf.set_font("Helvetica", "", 10)
    total = len(defects)
    high   = sum(1 for d in defects if d.get("severity") == "high")
    medium = sum(1 for d in defects if d.get("severity") == "medium")
    low    = sum(1 for d in defects if d.get("severity") == "low")

    pdf.cell(0, 6, f"Total Defects Detected: {total}", ln=True)
    pdf.set_text_color(*SEVERITY_COLORS["high"])
    pdf.cell(0, 6, f"  High Severity:   {high}", ln=True)
    pdf.set_text_color(*SEVERITY_COLORS["medium"])
    pdf.cell(0, 6, f"  Medium Severity: {medium}", ln=True)
    pdf.set_text_color(*SEVERITY_COLORS["low"])
    pdf.cell(0, 6, f"  Low Severity:    {low}", ln=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(6)

    # ── Defect Table ───────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.cell(0, 8, "Defect Details", ln=True, fill=True)
    pdf.ln(2)

    # Table header
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(60, 60, 60)
    pdf.set_text_color(255, 255, 255)
    col_widths = [8, 45, 30, 25, 82]
    headers = ["#", "Defect Type", "Location", "Severity", "Description"]
    for w, h in zip(col_widths, headers):
        pdf.cell(w, 7, h, border=1, fill=True, align="C")
    pdf.ln()
    pdf.set_text_color(0, 0, 0)

    # Table rows
    pdf.set_font("Helvetica", "", 8)
    for i, defect in enumerate(defects):
        severity = defect.get("severity", "low")
        r, g, b = SEVERITY_COLORS.get(severity, (200, 200, 200))
        fill_color = (255, int(255 - (255 - g) * 0.3), int(255 - (255 - b) * 0.3)) if severity != "high" else (255, 220, 220)
        pdf.set_fill_color(*fill_color)

        row = [
            str(i + 1),
            str(defect.get("defect_type", "N/A"))[:40],
            str(defect.get("location", "N/A"))[:25],
            severity.capitalize(),
            str(defect.get("description", "N/A"))[:80],
        ]
        for w, val in zip(col_widths, row):
            pdf.cell(w, 6, val, border=1, fill=True)
        pdf.ln()

    pdf.ln(8)

    # ── RCA Section ────────────────────────────────────────────────────────────
    pdf.set_font("Helvetica", "B", 12)
    pdf.set_fill_color(240, 240, 240)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 8, "Root Cause Analysis", ln=True, fill=True)
    pdf.ln(2)

    for i, result in enumerate(rca_results):
        severity = result.get("severity", "low")
        r, g, b = SEVERITY_COLORS.get(severity, (100, 100, 100))

        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(r, g, b)
        pdf.cell(0, 6, f"Defect #{i+1} – {result.get('defect_type', 'Unknown')} ({severity.capitalize()})", ln=True)
        pdf.set_text_color(0, 0, 0)

        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(30, 5, "Root Cause:", ln=False)
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 5, result.get("root_cause", "N/A"))

        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(30, 5, "Recommendation:", ln=False)
        pdf.set_font("Helvetica", "", 9)
        pdf.multi_cell(0, 5, result.get("recommendation", "N/A"))
        pdf.ln(3)

    pdf.output(output_path)
    print(f"Report saved to {output_path}")
