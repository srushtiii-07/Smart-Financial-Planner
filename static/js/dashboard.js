/* Dashboard KPIs, Chart.js Graphs, Alerts, Recent Transactions & Savings Progress */

let trendChartInstance = null;
let categoryChartInstance = null;

document.addEventListener("DOMContentLoaded", () => {
  const monthInput = document.getElementById("dashboardMonth");
  monthInput.value = currentMonthISO();

  monthInput.addEventListener("change", () => loadDashboard(monthInput.value));
  loadDashboard(monthInput.value);
});

async function loadDashboard(month) {
  try {
    const data = await apiRequest(`/api/dashboard?month=${encodeURIComponent(month)}`);
    renderKPIs(data.kpis);
    renderBudgetAlerts(data.budget_alerts);
    renderTrendChart(data.monthly_trend);
    renderCategoryChart(data.expense_by_category);
    renderRecentTransactions(data.recent_transactions);
    renderGoalProgress(data.savings_goals);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderKPIs(kpis) {
  document.getElementById("kpiIncome").textContent = formatCurrency(kpis.total_income);
  document.getElementById("kpiExpenses").textContent = formatCurrency(kpis.total_expenses);
  document.getElementById("kpiSavings").textContent = formatCurrency(kpis.total_savings);
  document.getElementById("kpiNetSavingsNote").textContent =
    `Net monthly savings: ${formatCurrency(kpis.net_monthly_savings)}`;

  const remEl = document.getElementById("kpiRemainingBudget");
  remEl.textContent = formatCurrency(kpis.remaining_budget);
  remEl.classList.toggle("text-danger", kpis.remaining_budget < 0);

  document.getElementById("kpiBudgetNote").textContent = kpis.budget_configured
    ? `Out of ${formatCurrency(kpis.total_budget_limit)} budgeted`
    : "No category budgets set yet (showing net cash flow)";
}

function renderBudgetAlerts(alerts) {
  const container = document.getElementById("dashboardAlerts");
  if (!alerts || alerts.length === 0) {
    container.innerHTML = "";
    container.classList.add("hidden");
    return;
  }

  container.classList.remove("hidden");
  container.innerHTML = alerts
    .map((a) => {
      const cls = a.alert_level === "exceeded" ? "alert-exceeded" : "alert-warning";
      const tag = a.alert_level === "exceeded" ? "Budget Exceeded" : "80%+ Alert";
      return `
        <div class="alert-box ${cls}">
          <div>
            <strong>${escapeHtml(tag)} — ${escapeHtml(a.category_name)}:</strong>
            ${escapeHtml(a.alert_message)}
            (${formatCurrency(a.spent_amount)} of ${formatCurrency(a.monthly_limit)})
          </div>
          <a href="/budgets" class="btn btn-outline btn-sm">Review Budget</a>
        </div>
      `;
    })
    .join("");
}

function renderTrendChart(series) {
  const canvas = document.getElementById("incomeExpenseChart");
  const emptyEl = document.getElementById("trendEmptyState");
  const hasAnyValue = series.some((s) => s.income > 0 || s.expense > 0);

  if (!hasAnyValue) {
    canvas.classList.add("hidden");
    emptyEl.classList.remove("hidden");
    if (trendChartInstance) trendChartInstance.destroy();
    return;
  }

  canvas.classList.remove("hidden");
  emptyEl.classList.add("hidden");

  if (trendChartInstance) trendChartInstance.destroy();
  trendChartInstance = new Chart(canvas, {
    type: "bar",
    data: {
      labels: series.map((s) => s.label),
      datasets: [
        {
          label: "Income",
          data: series.map((s) => s.income),
          backgroundColor: "#10B981",
          borderRadius: 6,
        },
        {
          label: "Expenses",
          data: series.map((s) => s.expense),
          backgroundColor: "#EF4444",
          borderRadius: 6,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom" },
      },
      scales: {
        y: { beginAtZero: true },
      },
    },
  });
}

function renderCategoryChart(categories) {
  const canvas = document.getElementById("expenseCategoryChart");
  const emptyEl = document.getElementById("categoryEmptyState");

  if (!categories || categories.length === 0) {
    canvas.classList.add("hidden");
    emptyEl.classList.remove("hidden");
    if (categoryChartInstance) categoryChartInstance.destroy();
    return;
  }

  canvas.classList.remove("hidden");
  emptyEl.classList.add("hidden");

  if (categoryChartInstance) categoryChartInstance.destroy();
  categoryChartInstance = new Chart(canvas, {
    type: "doughnut",
    data: {
      labels: categories.map((c) => c.category_name),
      datasets: [
        {
          data: categories.map((c) => c.total_amount),
          backgroundColor: categories.map((c) => c.color || "#2563EB"),
          borderWidth: 2,
          borderColor: "#ffffff",
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: {
        legend: { position: "bottom" },
      },
    },
  });
}

function renderRecentTransactions(txns) {
  const container = document.getElementById("recentTransactionsList");
  if (!txns || txns.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <p>No transactions recorded yet.</p>
        <a href="/transactions" class="btn btn-outline btn-sm">Add Your First Transaction</a>
      </div>
    `;
    return;
  }

  container.innerHTML = `<div class="recent-list">${txns
    .map((tx) => {
      const sign = tx.type === "income" ? "+" : "-";
      const amtClass = tx.type === "income" ? "text-success" : "text-danger";
      return `
        <div class="recent-item">
          <div>
            <div><strong>${escapeHtml(tx.description)}</strong></div>
            <div class="recent-meta">
              <span class="cat-dot" style="background:${escapeHtml(tx.category_color)}"></span>
              ${escapeHtml(tx.category_name)} &middot; ${escapeHtml(tx.transaction_date)}
            </div>
          </div>
          <strong class="${amtClass}">${sign}${formatCurrency(tx.amount)}</strong>
        </div>
      `;
    })
    .join("")}</div>`;
}

function renderGoalProgress(goals) {
  const container = document.getElementById("dashboardGoalsList");
  if (!goals || goals.length === 0) {
    container.innerHTML = `
      <div class="empty-state">
        <p>No savings goals yet. Set a target and deadline to get automatic savings calculations.</p>
        <a href="/savings" class="btn btn-outline btn-sm">Create Savings Goal</a>
      </div>
    `;
    return;
  }

  container.innerHTML = `<div class="recent-list">${goals
    .slice(0, 4)
    .map((g) => {
      const badgeCls = g.schedule_status === "completed" ? "badge-success" : "badge-primary";
      return `
        <div class="recent-item" style="display:block;">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <strong>${escapeHtml(g.title)}</strong>
            <span class="badge ${badgeCls}">${g.progress_percent}%</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill progress-primary" style="width:${g.progress_percent}%"></div>
          </div>
          <div class="recent-meta" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:6px;">
            <span>${formatCurrency(g.current_amount)} / ${formatCurrency(g.target_amount)}</span>
            <span>Need ${formatCurrency(g.required_monthly)}/mo &middot; Due ${escapeHtml(g.deadline)}</span>
          </div>
        </div>
      `;
    })
    .join("")}</div>`;
}
