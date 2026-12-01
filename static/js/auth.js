/* Authentication (Login & Register) Form Handling */

document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const fillDemoBtn = document.getElementById("fillDemoBtn");

  if (fillDemoBtn) {
    fillDemoBtn.addEventListener("click", () => {
      document.getElementById("loginEmail").value = "demo@smartfinance.local";
      document.getElementById("loginPassword").value = "Demo@1234";
    });
  }

  if (loginForm) {
    loginForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      showInlineError("authError", "");

      const email = document.getElementById("loginEmail").value.trim();
      const password = document.getElementById("loginPassword").value;
      if (!email || !password) {
        showInlineError("authError", "Please enter both email and password.");
        return;
      }

      const btn = document.getElementById("loginSubmitBtn");
      setButtonLoading(btn, true, "Signing in...");
      try {
        await apiRequest("/api/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password }),
        });
        window.location.href = "/dashboard";
      } catch (err) {
        showInlineError("authError", err.message);
      } finally {
        setButtonLoading(btn, false);
      }
    });
  }

  if (registerForm) {
    registerForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      showInlineError("authError", "");

      const full_name = document.getElementById("regName").value.trim();
      const email = document.getElementById("regEmail").value.trim();
      const user_type = document.getElementById("regUserType").value;
      const currency = document.getElementById("regCurrency").value;
      const password = document.getElementById("regPassword").value;
      const confirmPassword = document.getElementById("regConfirmPassword").value;

      if (full_name.length < 2) {
        showInlineError("authError", "Please enter your full name (at least 2 characters).");
        return;
      }
      if (!email.includes("@")) {
        showInlineError("authError", "Please enter a valid email address.");
        return;
      }
      if (password.length < 6) {
        showInlineError("authError", "Password must be at least 6 characters long.");
        return;
      }
      if (password !== confirmPassword) {
        showInlineError("authError", "Passwords do not match.");
        return;
      }

      const btn = document.getElementById("registerSubmitBtn");
      setButtonLoading(btn, true, "Creating account...");
      try {
        await apiRequest("/api/auth/register", {
          method: "POST",
          body: JSON.stringify({ full_name, email, user_type, currency, password }),
        });
        window.location.href = "/dashboard";
      } catch (err) {
        showInlineError("authError", err.message);
      } finally {
        setButtonLoading(btn, false);
      }
    });
  }
});
