/* Monthly Financial Reports with Date Filters and PDF Export */

document.addEventListener("DOMContentLoaded", () => {
  const monthInput = document.getElementById("reportMonth");
  monthInput.value = currentMonthISO();

  monthInput.addEventListener("change", () => {
    document.getElementById("reportStartDate").value = "";
    document.getElementById("reportEndDate").value = "";
    loadReport();
  });

  document.getElementById("reportFilterForm").addEventListener("submit", (e) => {
    e.preventDefault();
    loadReport();
  });

  document.getElementById("reportCurrentMonthBtn").addEventListener("click", () => {
    monthInput.value = currentMonthISO();
    document.getElementById("reportStartDate").value = "";
    document.getElementById("reportEndDate").value = "";
    loadReport();
  });

  document.getElementById("exportPdfBtn").addEventListener("click", exportReportPdf);

  loadReport();
});

function buildReportQueryParams() {
  const startDate = document.getElementById("reportStartDate").value;
  const endDate = document.getElementById("reportEndDate").value;
  const month = document.getElementById("reportMonth").value || currentMonthISO();

  const params = new URLSearchParams();
  if (startDate && endDate) {
    params.set("start_date", startDate);
    params.set("end_date", endDate);
  } else {
    params.set("month", month);
  }
  return params;
}

async function loadReport() {
  const startDate = document.getElementById("reportStartDate").value;
  const endDate = document.getElementById("reportEndDate").value;
  if ((startDate && !endDate) || (!startDate && endDate)) {
    showToast("Please enter both custom Start Date and End Date.", "warning");
    return;
  }

  const params = buildReportQueryParams();
  try {
    const data = await apiRequest(`/api/reports/monthly?${params.toString()}`);
    renderReportSummary(data);
    renderReportCategories(data.category_breakdown);
    renderReportBudgets(data.budgets);
    renderReportTransactions(data.transactions);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderReportSummary(data) {
  const s = data.summary;
  document.getElementById("repIncome").textContent = formatCurrency(s.total_income);
  document.getElementById("repExpenses").textContent = formatCurrency(s.total_expenses);

  const netEl = document.getElementById("repNetSavings");
  netEl.textContent = formatCurrency(s.net_savings);
  netEl.classList.toggle("text-danger", s.net_savings < 0);
  netEl.classList.toggle("text-success", s.net_savings >= 0);

  document.getElementById("repSavingsRate").textContent = `${s.savings_rate}%`;
  document.getElementById("repDateRangeLabel").textContent =
    `Period: ${data.start_date} to ${data.end_date} (${s.transaction_count} transactions)`;
}

function renderReportCategories(items) {
  const container = document.getElementById("repCategoryTable");
  if (!items || !items.length) {
    container.innerHTML = `<div class="empty-state"><p>No expenses recorded for this period.</p></div>`;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Category</th>
          <th class="text-right">Count</th>
          <th class="text-right">Spent</th>
          <th class="text-right">Share</th>
        </tr>
      </thead>
      <tbody>
        ${items
          .map(
            (c) => `
          <tr>
            <td>
              <span class="cat-dot" style="background:${escapeHtml(c.color)}"></span>
              ${escapeHtml(c.category_name)}
            </td>
            <td class="text-right">${c.transaction_count}</td>
            <td class="text-right"><strong>${formatCurrency(c.total_amount)}</strong></td>
            <td class="text-right">${c.share_percent}%</td>
          </tr>
        `
          )
          .join("")}
      </tbody>
    </table>
  `;
}

function renderReportBudgets(budgets) {
  const container = document.getElementById("repBudgetTable");
  if (!budgets || !budgets.length) {
    container.innerHTML = `<div class="empty-state"><p>No single-month budgets configured for this period.</p></div>`;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Category</th>
          <th class="text-right">Limit</th>
          <th class="text-right">Spent</th>
          <th class="text-right">Used</th>
        </tr>
      </thead>
      <tbody>
        ${budgets
          .map((b) => {
            const cls =
              b.alert_level === "exceeded"
                ? "badge-danger"
                : b.alert_level === "warning"
                  ? "badge-warning"
                  : "badge-success";
            return `
              <tr>
                <td>${escapeHtml(b.category_name)}</td>
                <td class="text-right">${formatCurrency(b.monthly_limit)}</td>
                <td class="text-right">${formatCurrency(b.spent_amount)}</td>
                <td class="text-right"><span class="badge ${cls}">${b.percentage}%</span></td>
              </tr>
            `;
          })
          .join("")}
      </tbody>
    </table>
  `;
}

function renderReportTransactions(txns) {
  const container = document.getElementById("repTransactionsTable");
  if (!txns || !txns.length) {
    container.innerHTML = `<div class="empty-state"><p>No transactions found in this period.</p></div>`;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Type</th>
          <th>Category</th>
          <th>Description</th>
          <th>Method</th>
          <th class="text-right">Amount</th>
        </tr>
      </thead>
      <tbody>
        ${txns
          .map((tx) => {
            const cls = tx.type === "income" ? "text-success" : "text-danger";
            const sign = tx.type === "income" ? "+" : "-";
            return `
              <tr>
                <td>${escapeHtml(tx.transaction_date)}</td>
                <td><span class="badge ${tx.type === "income" ? "badge-success" : "badge-danger"}">${escapeHtml(tx.type)}</span></td>
                <td>${escapeHtml(tx.category_name)}</td>
                <td>${escapeHtml(tx.description)}</td>
                <td>${escapeHtml(tx.payment_method)}</td>
                <td class="text-right"><strong class="${cls}">${sign}${formatCurrency(tx.amount)}</strong></td>
              </tr>
            `;
          })
          .join("")}
      </tbody>
    </table>
  `;
}

function exportReportPdf() {
  const params = buildReportQueryParams();
  window.location.href = `/api/reports/monthly/pdf?${params.toString()}`;
}
