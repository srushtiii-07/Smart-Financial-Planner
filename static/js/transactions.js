/* Transactions CRUD, Filters, and Live Budget Alert Feedback */

let allCategories = [];
let loadedTransactions = [];

document.addEventListener("DOMContentLoaded", async () => {
  await loadCategories();
  await loadTransactions();

  document.getElementById("openAddTxBtn").addEventListener("click", () => openTxModal());
  document.getElementById("txType").addEventListener("change", () => populateTxCategories());

  document.getElementById("txFilterForm").addEventListener("submit", (e) => {
    e.preventDefault();
    loadTransactions();
  });

  document.getElementById("resetFilterBtn").addEventListener("click", () => {
    document.getElementById("txFilterForm").reset();
    loadTransactions();
  });

  document.getElementById("txForm").addEventListener("submit", handleSaveTransaction);
});

async function loadCategories() {
  try {
    const data = await apiRequest("/api/categories");
    allCategories = data.categories || [];
    const filterSelect = document.getElementById("filterCategory");
    filterSelect.innerHTML = `<option value="">All Categories</option>` +
      allCategories.map((c) => `<option value="${c.id}">${escapeHtml(c.name)} (${escapeHtml(c.type)})</option>`).join("");
    populateTxCategories();
  } catch (err) {
    showToast(err.message, "error");
  }
}

function populateTxCategories(selectedId = null) {
  const txType = document.getElementById("txType").value;
  const select = document.getElementById("txCategory");
  const filtered = allCategories.filter((c) => c.type === txType);
  select.innerHTML = filtered
    .map((c) => `<option value="${c.id}">${escapeHtml(c.name)}</option>`)
    .join("");
  if (selectedId) select.value = String(selectedId);
}

async function loadTransactions() {
  const container = document.getElementById("txTableContainer");
  container.innerHTML = `<div class="loading-placeholder">Loading transactions...</div>`;

  const params = new URLSearchParams();
  const fType = document.getElementById("filterType").value;
  const fCat = document.getElementById("filterCategory").value;
  const fStart = document.getElementById("filterStartDate").value;
  const fEnd = document.getElementById("filterEndDate").value;
  const fSearch = document.getElementById("filterSearch").value.trim();

  if (fType) params.set("type", fType);
  if (fCat) params.set("category_id", fCat);
  if (fStart) params.set("start_date", fStart);
  if (fEnd) params.set("end_date", fEnd);
  if (fSearch) params.set("search", fSearch);

  try {
    const data = await apiRequest(`/api/transactions?${params.toString()}`);
    loadedTransactions = data.transactions || [];
    renderTxSummary(data.summary);
    renderTxTable(loadedTransactions);
  } catch (err) {
    container.innerHTML = `<div class="alert-box alert-error">${escapeHtml(err.message)}</div>`;
  }
}

function renderTxSummary(summary) {
  document.getElementById("txTotalIncome").textContent = formatCurrency(summary.total_income);
  document.getElementById("txTotalExpenses").textContent = formatCurrency(summary.total_expenses);
  const netEl = document.getElementById("txNetBalance");
  netEl.textContent = formatCurrency(summary.net_balance);
  netEl.classList.toggle("text-danger", summary.net_balance < 0);
  netEl.classList.toggle("text-success", summary.net_balance >= 0);
  document.getElementById("txCount").textContent = String(summary.count);
}

function renderTxTable(items) {
  const container = document.getElementById("txTableContainer");
  if (!items.length) {
    container.innerHTML = `
      <div class="empty-state">
        <p>No transactions match your current filter.</p>
        <button type="button" class="btn btn-primary btn-sm" onclick="openTxModal()">+ Add Transaction</button>
      </div>
    `;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Description</th>
          <th>Category</th>
          <th>Method</th>
          <th>Type</th>
          <th class="text-right">Amount</th>
          <th class="text-right">Actions</th>
        </tr>
      </thead>
      <tbody>
        ${items
          .map((tx) => {
            const typeBadge = tx.type === "income" ? "badge-success" : "badge-danger";
            const amtCls = tx.type === "income" ? "text-success" : "text-danger";
            const sign = tx.type === "income" ? "+" : "-";
            return `
              <tr>
                <td>${escapeHtml(tx.transaction_date)}</td>
                <td><strong>${escapeHtml(tx.description)}</strong></td>
                <td>
                  <span class="cat-dot" style="background:${escapeHtml(tx.category_color)}"></span>
                  ${escapeHtml(tx.category_name)}
                </td>
                <td>${escapeHtml(tx.payment_method)}</td>
                <td><span class="badge ${typeBadge}">${escapeHtml(tx.type)}</span></td>
                <td class="text-right"><strong class="${amtCls}">${sign}${formatCurrency(tx.amount)}</strong></td>
                <td class="text-right">
                  <button type="button" class="btn btn-outline btn-sm" onclick="editTransaction(${tx.id})">Edit</button>
                  <button type="button" class="btn btn-danger-outline btn-sm" onclick="deleteTransaction(${tx.id})">Delete</button>
                </td>
              </tr>
            `;
          })
          .join("")}
      </tbody>
    </table>
  `;
}

function openTxModal(tx = null) {
  showInlineError("txFormError", "");
  document.getElementById("txModalTitle").textContent = tx ? "Edit Transaction" : "Add Transaction";
  document.getElementById("txId").value = tx ? String(tx.id) : "";
  document.getElementById("txType").value = tx ? tx.type : "expense";
  populateTxCategories(tx ? tx.category_id : null);
  document.getElementById("txAmount").value = tx ? String(tx.amount) : "";
  document.getElementById("txDate").value = tx ? tx.transaction_date : todayISO();
  document.getElementById("txDescription").value = tx ? tx.description : "";
  document.getElementById("txMethod").value = tx ? tx.payment_method : "UPI / Bank";
  openModal("txModal");
}

function editTransaction(id) {
  const tx = loadedTransactions.find((item) => item.id === id);
  if (tx) openTxModal(tx);
}

async function handleSaveTransaction(e) {
  e.preventDefault();
  showInlineError("txFormError", "");

  const txId = document.getElementById("txId").value;
  const payload = {
    type: document.getElementById("txType").value,
    category_id: Number(document.getElementById("txCategory").value),
    amount: document.getElementById("txAmount").value,
    transaction_date: document.getElementById("txDate").value,
    description: document.getElementById("txDescription").value.trim(),
    payment_method: document.getElementById("txMethod").value,
  };

  if (!payload.amount || Number(payload.amount) <= 0) {
    showInlineError("txFormError", "Please enter an amount greater than 0.");
    return;
  }
  if (payload.description.length < 2) {
    showInlineError("txFormError", "Please enter a brief description.");
    return;
  }
  if (!payload.transaction_date) {
    showInlineError("txFormError", "Please select a valid date.");
    return;
  }

  const btn = document.getElementById("txSaveBtn");
  setButtonLoading(btn, true, "Saving...");

  try {
    const url = txId ? `/api/transactions/${txId}` : "/api/transactions";
    const method = txId ? "PUT" : "POST";
    const res = await apiRequest(url, { method, body: JSON.stringify(payload) });

    closeModal("txModal");
    showToast(res.message, "success");
    renderTriggeredBudgetAlert(res.budget_alert);
    await loadTransactions();
  } catch (err) {
    showInlineError("txFormError", err.message);
  } finally {
    setButtonLoading(btn, false);
  }
}

function renderTriggeredBudgetAlert(alert) {
  const banner = document.getElementById("txBudgetAlertBanner");
  if (!alert) {
    banner.classList.add("hidden");
    banner.innerHTML = "";
    return;
  }
  const cls = alert.alert_level === "exceeded" ? "alert-exceeded" : "alert-warning";
  const prefix = alert.alert_level === "exceeded" ? "Budget Exceeded" : "Budget Warning (80%+)";
  banner.classList.remove("hidden");
  banner.innerHTML = `
    <div class="alert-box ${cls}">
      <div>
        <strong>${escapeHtml(prefix)} — ${escapeHtml(alert.category_name)}:</strong>
        ${escapeHtml(alert.alert_message)} (${formatCurrency(alert.spent_amount)} / ${formatCurrency(alert.monthly_limit)})
      </div>
      <a href="/budgets" class="btn btn-outline btn-sm">View Budgets</a>
    </div>
  `;
  showToast(`${prefix}: ${alert.category_name} (${alert.percentage}%)`, "warning");
}

async function deleteTransaction(id) {
  if (!window.confirm("Are you sure you want to delete this transaction?")) return;
  try {
    const res = await apiRequest(`/api/transactions/${id}`, { method: "DELETE" });
    showToast(res.message, "success");
    await loadTransactions();
  } catch (err) {
    showToast(err.message, "error");
  }
}
