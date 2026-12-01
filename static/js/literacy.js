/* Financial Literacy Articles & Practical Money-Saving Tips */

let loadedArticles = [];
let categoriesPopulated = false;

document.addEventListener("DOMContentLoaded", () => {
  loadLiteracy();

  let searchTimer = null;
  document.getElementById("literacySearch").addEventListener("input", () => {
    clearTimeout(searchTimer);
    searchTimer = setTimeout(loadLiteracy, 250);
  });
  document.getElementById("literacyCategory").addEventListener("change", loadLiteracy);
  document.getElementById("tipsAudience").addEventListener("change", loadLiteracy);
});

async function loadLiteracy() {
  const search = document.getElementById("literacySearch").value.trim();
  const category = document.getElementById("literacyCategory").value;
  const audience = document.getElementById("tipsAudience").value;

  const params = new URLSearchParams();
  if (search) params.set("search", search);
  if (category && category !== "All") params.set("category", category);
  if (audience && audience !== "All") params.set("audience", audience);

  try {
    const data = await apiRequest(`/api/literacy?${params.toString()}`);
    loadedArticles = data.articles || [];

    if (!categoriesPopulated && data.categories) {
      const catSelect = document.getElementById("literacyCategory");
      catSelect.innerHTML = `<option value="All">All Topics</option>` +
        data.categories.map((c) => `<option value="${escapeHtml(c)}">${escapeHtml(c)}</option>`).join("");
      categoriesPopulated = true;
    }

    renderArticles(loadedArticles);
    renderTips(data.tips || []);
  } catch (err) {
    showToast(err.message, "error");
  }
}

function renderArticles(articles) {
  const grid = document.getElementById("articlesGrid");
  if (!articles.length) {
    grid.innerHTML = `
      <div class="card empty-state">
        <p>No educational articles matched your search.</p>
      </div>
    `;
    return;
  }

  grid.innerHTML = articles
    .map(
      (a) => `
      <article class="card article-card">
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span class="badge badge-primary">${escapeHtml(a.category)}</span>
            <span class="recent-meta">${escapeHtml(a.read_time)}</span>
          </div>
          <h3>${escapeHtml(a.title)}</h3>
          <p>${escapeHtml(a.summary)}</p>
        </div>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:8px;">
          <span class="recent-meta">For: ${escapeHtml(a.audience)}</span>
          <button type="button" class="btn btn-outline btn-sm" onclick="openArticle(${a.id})">Read Guide</button>
        </div>
      </article>
    `
    )
    .join("");
}

function renderTips(tips) {
  const stack = document.getElementById("tipsList");
  if (!tips.length) {
    stack.innerHTML = `
      <div class="card empty-state">
        <p>No saving tips found for this audience.</p>
      </div>
    `;
    return;
  }

  stack.innerHTML = tips
    .map((t) => {
      const badgeCls =
        t.impact_level === "High"
          ? "badge-success"
          : t.impact_level === "Quick Win"
            ? "badge-primary"
            : "badge-warning";
      return `
        <article class="card tip-card">
          <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
            <span class="badge ${badgeCls}">${escapeHtml(t.impact_level)}</span>
            <span class="recent-meta">${escapeHtml(t.audience)}</span>
          </div>
          <h3>${escapeHtml(t.title)}</h3>
          <p>${escapeHtml(t.tip_text)}</p>
        </article>
      `;
    })
    .join("");
}

function openArticle(articleId) {
  const article = loadedArticles.find((a) => a.id === articleId);
  if (!article) return;

  document.getElementById("articleModalBadge").textContent = article.category;
  document.getElementById("articleModalTitle").textContent = article.title;
  document.getElementById("articleModalMeta").textContent =
    `${article.audience} • ${article.read_time}`;
  document.getElementById("articleModalBody").textContent = article.content;
  openModal("articleModal");
}
