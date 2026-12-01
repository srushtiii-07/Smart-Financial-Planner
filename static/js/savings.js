/* Savings Goals CRUD, Contributions, and Automatic Savings Calculations */

let loadedGoals = [];

document.addEventListener("DOMContentLoaded", () => {
  loadGoals();

  document.getElementById("openAddGoalBtn").addEventListener("click", () => openGoalModal());
  document.getElementById("goalForm").addEventListener("submit", handleSaveGoal);
  document.getElementById("contributeForm").addEventListener("submit", handleContribute);

  ["goalTarget", "goalCurrent", "goalDeadline"].forEach((id) => {
    document.getElementById(id).addEventListener("input", updateGoalLivePreview);
  });
});

async function loadGoals() {
  const grid = document.getElementById("goalsGrid");
  grid.innerHTML = `<div class="card loading-placeholder">Loading savings goals...</div>`;

  try {
    const data = await apiRequest("/api/savings-goals");
    loadedGoals = data.goals || [];
    renderGoalsSummary(data.summary);
    renderGoalsGrid(loadedGoals);
  } catch (err) {
    grid.innerHTML = `<div class="alert-box alert-error">${escapeHtml(err.message)}</div>`;
  }
}

function renderGoalsSummary(summary) {
  document.getElementById("goalsTotalTarget").textContent = formatCurrency(summary.total_target);
  document.getElementById("goalsTotalSaved").textContent = formatCurrency(summary.total_saved);
  document.getElementById("goalsTotalRemaining").textContent = formatCurrency(summary.total_remaining);
  document.getElementById("goalsRequiredMonthly").textContent =
    `${formatCurrency(summary.total_required_monthly)} / mo`;
}

function renderGoalsGrid(goals) {
  const grid = document.getElementById("goalsGrid");
  if (!goals.length) {
    grid.innerHTML = `
      <div class="card empty-state">
        <p>You have not created any savings goals yet. Set a target amount and deadline to get an automatic savings schedule.</p>
        <button type="button" class="btn btn-primary btn-sm" onclick="openGoalModal()">+ Create First Goal</button>
      </div>
    `;
    return;
  }

  grid.innerHTML = goals
    .map((g) => {
      const badgeCls =
        g.schedule_status === "completed"
          ? "badge-success"
          : g.schedule_status === "overdue"
            ? "badge-danger"
            : "badge-primary";
      const badgeText =
        g.schedule_status === "completed"
          ? "Completed"
          : g.schedule_status === "overdue"
            ? "Past Due"
            : `${g.days_remaining} days left`;

      return `
        <article class="card">
          <div class="goal-card-header">
            <div>
              <h3>${escapeHtml(g.title)}</h3>
              <span class="recent-meta">Deadline: ${escapeHtml(g.deadline)}</span>
            </div>
            <span class="badge ${badgeCls}">${escapeHtml(badgeText)}</span>
          </div>

          <div class="progress-track">
            <div class="progress-fill ${g.schedule_status === "completed" ? "progress-ok" : "progress-primary"}" style="width:${g.progress_percent}%"></div>
          </div>

          <div style="display:flex;justify-content:space-between;font-size:0.86rem;">
            <span><strong>${formatCurrency(g.current_amount)}</strong> saved</span>
            <span>Target: <strong>${formatCurrency(g.target_amount)}</strong> (${g.progress_percent}%)</span>
          </div>

          <div class="goal-auto-grid">
            <div>
              <div class="mini-stat-label">Daily Need</div>
              <div class="mini-stat-value">${formatCurrency(g.required_daily)}</div>
            </div>
            <div>
              <div class="mini-stat-label">Weekly Need</div>
              <div class="mini-stat-value">${formatCurrency(g.required_weekly)}</div>
            </div>
            <div>
              <div class="mini-stat-label">Monthly Need</div>
              <div class="mini-stat-value text-primary">${formatCurrency(g.required_monthly)}</div>
            </div>
          </div>

          <p class="recent-meta" style="margin:10px 0 0;">${escapeHtml(g.recommendation)}</p>
          ${g.notes ? `<p class="recent-meta" style="margin:4px 0 0;"><em>Note: ${escapeHtml(g.notes)}</em></p>` : ""}

          <div class="card-actions">
            ${g.schedule_status !== "completed"
              ? `<button type="button" class="btn btn-primary btn-sm" onclick="openContributeModal(${g.id})">+ Add Deposit</button>`
              : ""}
            <button type="button" class="btn btn-outline btn-sm" onclick="editGoal(${g.id})">Edit</button>
            <button type="button" class="btn btn-danger-outline btn-sm" onclick="deleteGoal(${g.id})">Delete</button>
          </div>
        </article>
      `;
    })
    .join("");
}

function updateGoalLivePreview() {
  const preview = document.getElementById("goalLivePreview");
  const target = Number(document.getElementById("goalTarget").value || 0);
  const current = Number(document.getElementById("goalCurrent").value || 0);
  const deadlineStr = document.getElementById("goalDeadline").value;

  if (target <= 0 || !deadlineStr) {
    preview.classList.add("hidden");
    return;
  }

  const remaining = Math.max(target - current, 0);
  const today = new Date();
  today.setHours(0, 0, 0, 0);
  const deadline = new Date(`${deadlineStr}T00:00:00`);
  const days = Math.round((deadline - today) / (1000 * 60 * 60 * 24));

  preview.classList.remove("hidden");
  if (remaining <= 0) {
    preview.innerHTML = `<strong>Goal Preview:</strong> Target already met!`;
  } else if (days <= 0) {
    preview.innerHTML = `<strong>Goal Preview:</strong> Choose a future deadline to calculate monthly savings.`;
  } else {
    const monthly = remaining / Math.max(days / 30, 1);
    const weekly = remaining / Math.max(days / 7, 1);
    const daily = remaining / days;
    preview.innerHTML = `
      <strong>Automatic Calculation Preview:</strong>
      Remaining ${formatCurrency(remaining)} over ${days} days &rarr;
      <strong>${formatCurrency(monthly)}/month</strong> &middot;
      ${formatCurrency(weekly)}/week &middot;
      ${formatCurrency(daily)}/day
    `;
  }
}

function openGoalModal(goal = null) {
  showInlineError("goalFormError", "");
  document.getElementById("goalModalTitle").textContent = goal ? "Edit Savings Goal" : "Create Savings Goal";
  document.getElementById("goalId").value = goal ? String(goal.id) : "";
  document.getElementById("goalTitle").value = goal ? goal.title : "";
  document.getElementById("goalTarget").value = goal ? String(goal.target_amount) : "";
  document.getElementById("goalCurrent").value = goal ? String(goal.current_amount) : "0";

  if (goal) {
    document.getElementById("goalDeadline").value = goal.deadline;
  } else {
    const future = new Date();
    future.setMonth(future.getMonth() + 6);
    document.getElementById("goalDeadline").value = future.toISOString().slice(0, 10);
  }
  document.getElementById("goalNotes").value = goal ? goal.notes : "";
  updateGoalLivePreview();
  openModal("goalModal");
}

function editGoal(id) {
  const goal = loadedGoals.find((g) => g.id === id);
  if (goal) openGoalModal(goal);
}

async function handleSaveGoal(e) {
  e.preventDefault();
  showInlineError("goalFormError", "");

  const goalId = document.getElementById("goalId").value;
  const payload = {
    title: document.getElementById("goalTitle").value.trim(),
    target_amount: document.getElementById("goalTarget").value,
    current_amount: document.getElementById("goalCurrent").value || 0,
    deadline: document.getElementById("goalDeadline").value,
    notes: document.getElementById("goalNotes").value.trim(),
  };

  if (payload.title.length < 2) {
    showInlineError("goalFormError", "Please enter a clear goal title.");
    return;
  }
  if (!payload.target_amount || Number(payload.target_amount) <= 0) {
    showInlineError("goalFormError", "Target amount must be greater than zero.");
    return;
  }
  if (!payload.deadline) {
    showInlineError("goalFormError", "Please choose a target deadline.");
    return;
  }

  const btn = document.getElementById("goalSaveBtn");
  setButtonLoading(btn, true, "Saving...");
  try {
    const url = goalId ? `/api/savings-goals/${goalId}` : "/api/savings-goals";
    const method = goalId ? "PUT" : "POST";
    const res = await apiRequest(url, { method, body: JSON.stringify(payload) });
    closeModal("goalModal");
    showToast(res.message, "success");
    await loadGoals();
  } catch (err) {
    showInlineError("goalFormError", err.message);
  } finally {
    setButtonLoading(btn, false);
  }
}

function openContributeModal(goalId) {
  const goal = loadedGoals.find((g) => g.id === goalId);
  if (!goal) return;
  showInlineError("contributeError", "");
  document.getElementById("contributeGoalId").value = String(goal.id);
  document.getElementById("contributeGoalLabel").textContent =
    `${goal.title} — Remaining: ${formatCurrency(goal.remaining_amount)}`;
  document.getElementById("contributeAmount").value = "";
  openModal("contributeModal");
}

async function handleContribute(e) {
  e.preventDefault();
  showInlineError("contributeError", "");

  const goalId = document.getElementById("contributeGoalId").value;
  const amount = document.getElementById("contributeAmount").value;
  if (!amount || Number(amount) <= 0) {
    showInlineError("contributeError", "Please enter a deposit amount greater than zero.");
    return;
  }

  const btn = document.getElementById("contributeSaveBtn");
  setButtonLoading(btn, true, "Adding...");
  try {
    const res = await apiRequest(`/api/savings-goals/${goalId}/contribute`, {
      method: "POST",
      body: JSON.stringify({ amount }),
    });
    closeModal("contributeModal");
    showToast(res.message, "success");
    await loadGoals();
  } catch (err) {
    showInlineError("contributeError", err.message);
  } finally {
    setButtonLoading(btn, false);
  }
}

async function deleteGoal(id) {
  if (!window.confirm("Delete this savings goal?")) return;
  try {
    const res = await apiRequest(`/api/savings-goals/${id}`, { method: "DELETE" });
    showToast(res.message, "success");
    await loadGoals();
  } catch (err) {
    showToast(err.message, "error");
  }
}
