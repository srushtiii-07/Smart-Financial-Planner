/* Monthly Budgets & 80% / 100% Overspending Alerts */

let expenseCategories = [];
let loadedBudgets = [];

document.addEventListener("DOMContentLoaded", async () => {
  const monthFilter = document.getElementById("budgetMonthFilter");
  monthFilter.value = currentMonthISO();

  await loadExpenseCategories();
  await loadBudgets();

  monthFilter.addEventListener("change", loadBudgets);
  document.getElementById("openAddBudgetBtn").addEventListener("click", () => openBudgetModal());
  document.getElementById("budgetForm").addEventListener("submit", handleSaveBudget);
});

async function loadExpenseCategories() {
  try {
    const data = await apiRequest("/api/categories?type=expense");
    expenseCategories = data.categories || [];
    const select = document.getElementById("budgetCategory");
    select.innerHTML = expenseCategories
      .map((c) => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
      .join("");
  } catch (err) {
    showToast(err.message, "error");
  }
}

async function loadBudgets() {
  const month = document.getElementById("budgetMonthFilter").value || currentMonthISO();
  const grid = document.getElementById("budgetsGrid");
  grid.innerHTML = `<div class="card loading-placeholder">Loading monthly budgets...</div>`;

  try {
    const data = await apiRequest(`/api/budgets?month=${encodeURIComponent(month)}`);
    loadedBudgets = data.budgets || [];
    renderBudgetSummary(data.summary);
    renderBudgetAlerts(data.alerts);
    renderBudgetsGrid(loadedBudgets);
  } catch (err) {
    grid.innerHTML = `<div class="alert-box alert-error">${escapeHtml(err.message)}</div>`;
  }
}

function renderBudgetSummary(summary) {
  document.getElementById("sumTotalBudget").textContent = formatCurrency(summary.total_budget);
  document.getElementById("sumTotalSpent").textContent = formatCurrency(summary.total_spent);
  const remEl = document.getElementById("sumRemainingBudget");
  remEl.textContent = formatCurrency(summary.remaining_budget);
  remEl.classList.toggle("text-danger", summary.remaining_budget < 0);
  remEl.classList.toggle("text-success", summary.remaining_budget >= 0);
  document.getElementById("sumAlertCount").textContent = String(summary.alert_count);
}

function renderBudgetAlerts(alerts) {
  const panel = document.getElementById("budgetAlertsPanel");
  if (!alerts || alerts.length === 0) {
    panel.innerHTML = "";
    panel.classList.add("hidden");
    return;
  }

  panel.classList.remove("hidden");
  panel.innerHTML = alerts
    .map((a) => {
      const cls = a.alert_level === "exceeded" ? "alert-exceeded" : "alert-warning";
      const title = a.alert_level === "exceeded" ? "100%+ Exceeded" : "80%+ Warning";
      return `
        <div class="alert-box ${cls}">
          <div>
            <strong>${escapeHtml(title)} (${escapeHtml(a.category_name)}):</strong>
            ${escapeHtml(a.alert_message)}
          </div>
          <span><strong>${a.percentage}%</strong> used</span>
        </div>
      `;
    })
    .join("");
}

function renderBudgetsGrid(items) {
  const grid = document.getElementById("budgetsGrid");
  if (!items.length) {
    grid.innerHTML = `
      <div class="card empty-state">
        <p>No monthly budgets set for this month yet.</p>
        <button type="button" class="btn btn-primary btn-sm" onclick="openBudgetModal()">+ Set First Category Budget</button>
      </div>
    `;
    return;
  }

  grid.innerHTML = items
    .map((b) => {
      const barCls =
        b.alert_level === "exceeded"
          ? "progress-exceeded"
          : b.alert_level === "warning"
            ? "progress-warning"
            : "progress-ok";
      const badgeCls =
        b.alert_level === "exceeded"
          ? "badge-danger"
          : b.alert_level === "warning"
            ? "badge-warning"
            : "badge-success";
      const badgeLabel =
        b.alert_level === "exceeded"
          ? "Limit Exceeded"
          : b.alert_level === "warning"
            ? "80%+ Warning"
            : "On Track";
      const barWidth = Math.min(b.percentage, 100);

      return `
        <article class="card">
          <div class="budget-card-header">
            <div>
              <h3>
                <span class="cat-dot" style="background:${escapeHtml(b.category_color)}"></span>
                ${escapeHtml(b.category_name)}
              </h3>
              <span class="recent-meta">Month: ${escapeHtml(b.budget_month)}</span>
            </div>
            <span class="badge ${badgeCls}">${escapeHtml(badgeLabel)}</span>
          </div>

          <div class="progress-track">
            <div class="progress-fill ${barCls}" style="width:${barWidth}%"></div>
          </div>

          <div style="display:flex;justify-content:space-between;font-size:0.84rem;">
            <span><strong>${b.percentage}%</strong> used</span>
            <span>${b.alert_message ? escapeHtml(b.alert_message) : "Within healthy limit"}</span>
          </div>

          <div class="budget-stats">
            <div>
              <div class="mini-stat-label">Limit</div>
              <div class="mini-stat-value">${formatCurrency(b.monthly_limit)}</div>
            </div>
            <div>
              <div class="mini-stat-label">Spent</div>
              <div class="mini-stat-value text-danger">${formatCurrency(b.spent_amount)}</div>
            </div>
            <div>
              <div class="mini-stat-label">Remaining</div>
              <div class="mini-stat-value ${b.remaining_amount < 0 ? "text-danger" : "text-success"}">
                ${formatCurrency(b.remaining_amount)}
              </div>
            </div>
          </div>

          <div class="card-actions">
            <button type="button" class="btn btn-outline btn-sm" onclick="editBudget(${b.id})">Edit Limit</button>
            <button type="button" class="btn btn-danger-outline btn-sm" onclick="deleteBudget(${b.id})">Remove</button>
          </div>
        </article>
      `;
    })
    .join("");
}

function openBudgetModal(budget = null) {
  showInlineError("budgetFormError", "");
  document.getElementById("budgetModalTitle").textContent = budget ? "Edit Budget Limit" : "Set Monthly Budget";
  document.getElementById("budgetId").value = budget ? String(budget.id) : "";

  const catSelect = document.getElementById("budgetCategory");
  const monthField = document.getElementById("budgetMonth");
  if (budget) {
    catSelect.value = String(budget.category_id);
    catSelect.disabled = true;
    monthField.value = budget.budget_month;
    monthField.disabled = true;
    document.getElementById("budgetLimit").value = String(budget.monthly_limit);
  } else {
    catSelect.disabled = false;
    monthField.disabled = false;
    monthField.value = document.getElementById("budgetMonthFilter").value || currentMonthISO();
    document.getElementById("budgetLimit").value = "";
  }
  openModal("budgetModal");
}

function editBudget(id) {
  const b = loadedBudgets.find((item) => item.id === id);
  if (b) openBudgetModal(b);
}

async function handleSaveBudget(e) {
  e.preventDefault();
  showInlineError("budgetFormError", "");

  const budgetId = document.getElementById("budgetId").value;
  const limitVal = document.getElementById("budgetLimit").value;
  if (!limitVal || Number(limitVal) <= 0) {
    showInlineError("budgetFormError", "Monthly limit must be greater than zero.");
    return;
  }

  const btn = document.getElementById("budgetSaveBtn");
  setButtonLoading(btn, true, "Saving...");
  try {
    if (budgetId) {
      const res = await apiRequest(`/api/budgets/${budgetId}`, {
        method: "PUT",
        body: JSON.stringify({ monthly_limit: limitVal }),
      });
      showToast(res.message, "success");
    } else {
      const payload = {
        category_id: Number(document.getElementById("budgetCategory").value),
        budget_month: document.getElementById("budgetMonth").value,
        monthly_limit: limitVal,
      };
      const res = await apiRequest("/api/budgets", {
        method: "POST",
        body: JSON.stringify(payload),
      });
      showToast(res.message, "success");
    }
    closeModal("budgetModal");
    await loadBudgets();
  } catch (err) {
    showInlineError("budgetFormError", err.message);
  } finally {
    setButtonLoading(btn, false);
  }
}

async function deleteBudget(id) {
  if (!window.confirm("Remove this monthly budget?")) return;
  try {
    const res = await apiRequest(`/api/budgets/${id}`, { method: "DELETE" });
    showToast(res.message, "success");
    await loadBudgets();
  } catch (err) {
    showToast(err.message, "error");
  }
}
