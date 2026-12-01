/* ============================================================================
   Shared API Fetch Helper, Formatting, Modals, Sidebar, and Toast Helpers
   ============================================================================ */

const CURRENCY_LOCALES = {
  INR: "en-IN",
  USD: "en-US",
  EUR: "de-DE",
  GBP: "en-GB",
};

function formatCurrency(amount) {
  const cfg = window.APP_CONFIG || { currencyCode: "INR", currencySymbol: "₹" };
  const code = cfg.currencyCode || "INR";
  const locale = CURRENCY_LOCALES[code] || "en-US";
  const value = Number(amount || 0);
  try {
    return new Intl.NumberFormat(locale, {
      style: "currency",
      currency: code,
      minimumFractionDigits: 2,
      maximumFractionDigits: 2,
    }).format(value);
  } catch {
    return `${cfg.currencySymbol || "₹"}${value.toFixed(2)}`;
  }
}

function escapeHtml(str) {
  if (str === null || str === undefined) return "";
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function currentMonthISO() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  return `${y}-${m}`;
}

function todayISO() {
  const now = new Date();
  const y = now.getFullYear();
  const m = String(now.getMonth() + 1).padStart(2, "0");
  const d = String(now.getDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

async function apiRequest(url, options = {}) {
  const config = {
    credentials: "same-origin",
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  };

  const response = await fetch(url, config);
  let data = null;
  const contentType = response.headers.get("content-type") || "";
  if (contentType.includes("application/json")) {
    data = await response.json();
  }

  if (response.status === 401 && !url.includes("/api/auth/login") && !url.includes("/api/auth/register")) {
    window.location.href = "/login";
    throw new Error("Session expired. Please sign in again.");
  }

  if (!response.ok) {
    const message = (data && data.error) || `Request failed (${response.status})`;
    throw new Error(message);
  }

  return data;
}

function showToast(message, type = "info") {
  const container = document.getElementById("toastContainer");
  if (!container) return;

  const toast = document.createElement("div");
  toast.className = `toast toast-${type}`;
  toast.textContent = message;
  container.appendChild(toast);

  setTimeout(() => {
    toast.remove();
  }, 4200);
}

function setButtonLoading(btn, isLoading, loadingLabel = "Saving...") {
  if (!btn) return;
  const textSpan = btn.querySelector(".btn-text");
  if (isLoading) {
    btn.disabled = true;
    btn.dataset.origText = textSpan ? textSpan.textContent : btn.textContent;
    if (textSpan) {
      textSpan.innerHTML = `<span class="spinner" aria-hidden="true"></span> ${escapeHtml(loadingLabel)}`;
    } else {
      btn.textContent = loadingLabel;
    }
  } else {
    btn.disabled = false;
    const orig = btn.dataset.origText;
    if (orig) {
      if (textSpan) textSpan.textContent = orig;
      else btn.textContent = orig;
    }
  }
}

function showInlineError(elId, message) {
  const el = document.getElementById(elId);
  if (!el) return;
  if (!message) {
    el.textContent = "";
    el.classList.add("hidden");
  } else {
    el.textContent = message;
    el.classList.remove("hidden");
  }
}

function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.remove("hidden");
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) modal.classList.add("hidden");
}

// Global shell interactions (mobile sidebar, modal close buttons, logout)
document.addEventListener("DOMContentLoaded", () => {
  const sidebar = document.getElementById("sidebar");
  const overlay = document.getElementById("sidebarOverlay");
  const openBtn = document.getElementById("openSidebarBtn");
  const closeBtn = document.getElementById("closeSidebarBtn");

  const toggleSidebar = (open) => {
    if (!sidebar || !overlay) return;
    sidebar.classList.toggle("open", open);
    overlay.classList.toggle("open", open);
  };

  if (openBtn) openBtn.addEventListener("click", () => toggleSidebar(true));
  if (closeBtn) closeBtn.addEventListener("click", () => toggleSidebar(false));
  if (overlay) overlay.addEventListener("click", () => toggleSidebar(false));

  document.querySelectorAll("[data-close-modal]").forEach((el) => {
    el.addEventListener("click", () => closeModal(el.dataset.closeModal));
  });

  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", async () => {
      try {
        await apiRequest("/api/auth/logout", { method: "POST" });
        window.location.href = "/login";
      } catch (err) {
        showToast(err.message, "error");
      }
    });
  }
});
