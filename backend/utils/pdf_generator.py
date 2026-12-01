"""Monthly financial report PDF generator using fpdf2."""

from datetime import datetime
from fpdf import FPDF
from fpdf.enums import XPos, YPos

CURRENCY_PDF_PREFIX = {
    "INR": "INR ",
    "USD": "USD ",
    "EUR": "EUR ",
    "GBP": "GBP ",
}

NEXT_LINE = {"new_x": XPos.LMARGIN, "new_y": YPos.NEXT}


def _safe_text(text):
    """Sanitize text for Latin-1 built-in PDF fonts."""
    if text is None:
        return ""
    return str(text).encode("latin-1", errors="replace").decode("latin-1")


def _fmt_money(amount, currency="INR"):
    prefix = CURRENCY_PDF_PREFIX.get(currency, f"{currency} ")
    return f"{prefix}{float(amount or 0):,.2f}"


class _FinanceReportPDF(FPDF):
    """Custom PDF template with branded header and footer."""

    def __init__(self, report_title, date_range_label):
        super().__init__()
        self.report_title = report_title
        self.date_range_label = date_range_label

    def header(self):
        self.set_fill_color(30, 58, 138)
        self.rect(0, 0, 210, 26, style="F")
        self.set_text_color(255, 255, 255)
        self.set_font("Helvetica", "B", 14)
        self.set_xy(12, 6)
        self.cell(0, 7, _safe_text(self.report_title), **NEXT_LINE)
        self.set_font("Helvetica", "", 9)
        self.set_x(12)
        self.cell(0, 5, _safe_text(f"Period: {self.date_range_label}"), **NEXT_LINE)
        self.set_text_color(30, 41, 59)
        self.ln(8)

    def footer(self):
        self.set_y(-14)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(100, 116, 139)
        generated_at = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.cell(
            0,
            8,
            _safe_text(
                f"Generated on {generated_at} | Smart Financial Literacy & Budget Planner | Page {self.page_no()}"
            ),
            align="C",
        )


def build_monthly_report_pdf(user, report_data):
    """Generate a complete monthly financial report PDF and return raw bytes."""
    currency = user.get("currency", "INR")
    start_date = report_data["start_date"]
    end_date = report_data["end_date"]

    pdf = _FinanceReportPDF(
        "Smart Financial Literacy & Budget Planner - Financial Report",
        f"{start_date} to {end_date}",
    )
    pdf.set_auto_page_break(auto=True, margin=18)
    pdf.add_page()

    # User metadata bar
    pdf.set_font("Helvetica", "B", 10)
    pdf.cell(0, 6, _safe_text(f"Prepared for: {user['full_name']} ({user['email']})"), **NEXT_LINE)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(71, 85, 105)
    pdf.cell(0, 5, _safe_text(f"Profile Type: {user.get('user_type', 'citizen').title()} | Currency: {currency}"), **NEXT_LINE)
    pdf.set_text_color(30, 41, 59)
    pdf.ln(4)

    # Summary KPI cards
    summary = report_data["summary"]
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Financial Summary", **NEXT_LINE)
    pdf.set_fill_color(241, 245, 249)
    pdf.set_draw_color(203, 213, 225)

    kpis = [
        ("Total Income", _fmt_money(summary["total_income"], currency)),
        ("Total Expenses", _fmt_money(summary["total_expenses"], currency)),
        ("Net Savings", _fmt_money(summary["net_savings"], currency)),
        ("Savings Rate", f"{summary['savings_rate']}%"),
    ]
    col_w = 46
    start_x = pdf.get_x()
    start_y = pdf.get_y()
    for idx, (label, val) in enumerate(kpis):
        x = start_x + idx * (col_w + 2)
        pdf.set_xy(x, start_y)
        pdf.set_font("Helvetica", "", 8)
        pdf.cell(col_w, 6, _safe_text(label), border="TLR", fill=True, align="C")
        pdf.set_xy(x, start_y + 6)
        pdf.set_font("Helvetica", "B", 10)
        pdf.cell(col_w, 8, _safe_text(val), border="BLR", fill=True, align="C")
    pdf.set_y(start_y + 18)

    # Expense Breakdown by Category
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Expense Breakdown by Category", **NEXT_LINE)
    categories = report_data.get("category_breakdown", [])
    if not categories:
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 6, "No expense transactions recorded in this date range.", **NEXT_LINE)
    else:
        pdf.set_fill_color(226, 232, 240)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(85, 7, "Category", border=1, fill=True)
        pdf.cell(30, 7, "Count", border=1, fill=True, align="C")
        pdf.cell(45, 7, "Total Spent", border=1, fill=True, align="R")
        pdf.cell(30, 7, "Share", border=1, fill=True, align="R", **NEXT_LINE)

        pdf.set_font("Helvetica", "", 9)
        for item in categories:
            pdf.cell(85, 6.5, _safe_text(item["category_name"])[:40], border=1)
            pdf.cell(30, 6.5, str(item["transaction_count"]), border=1, align="C")
            pdf.cell(45, 6.5, _safe_text(_fmt_money(item["total_amount"], currency)), border=1, align="R")
            pdf.cell(30, 6.5, f"{item['share_percent']}%", border=1, align="R", **NEXT_LINE)
    pdf.ln(4)

    # Budget Performance (if month budgets exist)
    budgets = report_data.get("budgets", [])
    if budgets:
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 7, "Monthly Budget Status", **NEXT_LINE)
        pdf.set_fill_color(226, 232, 240)
        pdf.set_font("Helvetica", "B", 9)
        pdf.cell(65, 7, "Category", border=1, fill=True)
        pdf.cell(38, 7, "Budget Limit", border=1, fill=True, align="R")
        pdf.cell(38, 7, "Spent", border=1, fill=True, align="R")
        pdf.cell(25, 7, "Used %", border=1, fill=True, align="R")
        pdf.cell(24, 7, "Status", border=1, fill=True, align="C", **NEXT_LINE)

        pdf.set_font("Helvetica", "", 9)
        for b in budgets:
            status_label = b["alert_level"].upper()
            pdf.cell(65, 6.5, _safe_text(b["category_name"])[:30], border=1)
            pdf.cell(38, 6.5, _safe_text(_fmt_money(b["monthly_limit"], currency)), border=1, align="R")
            pdf.cell(38, 6.5, _safe_text(_fmt_money(b["spent_amount"], currency)), border=1, align="R")
            pdf.cell(25, 6.5, f"{b['percentage']}%", border=1, align="R")
            pdf.cell(24, 6.5, status_label, border=1, align="C", **NEXT_LINE)
        pdf.ln(4)

    # Transactions Table
    pdf.set_font("Helvetica", "B", 11)
    pdf.cell(0, 7, "Transactions in Selected Period", **NEXT_LINE)
    txns = report_data.get("transactions", [])
    if not txns:
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 6, "No transactions found for the selected dates.", **NEXT_LINE)
    else:
        pdf.set_fill_color(226, 232, 240)
        pdf.set_font("Helvetica", "B", 8.5)
        pdf.cell(24, 7, "Date", border=1, fill=True)
        pdf.cell(20, 7, "Type", border=1, fill=True)
        pdf.cell(42, 7, "Category", border=1, fill=True)
        pdf.cell(66, 7, "Description", border=1, fill=True)
        pdf.cell(38, 7, "Amount", border=1, fill=True, align="R", **NEXT_LINE)

        pdf.set_font("Helvetica", "", 8.5)
        for tx in txns:
            t_date = tx["transaction_date"]
            if hasattr(t_date, "strftime"):
                t_date = t_date.strftime("%Y-%m-%d")
            pdf.cell(24, 6, _safe_text(t_date), border=1)
            pdf.cell(20, 6, _safe_text(tx["type"].title()), border=1)
            pdf.cell(42, 6, _safe_text(tx["category_name"])[:22], border=1)
            pdf.cell(66, 6, _safe_text(tx["description"])[:36], border=1)
            pdf.cell(38, 6, _safe_text(_fmt_money(tx["amount"], currency)), border=1, align="R", **NEXT_LINE)

    return bytes(pdf.output())
