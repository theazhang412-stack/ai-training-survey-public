const form = document.querySelector("#optimizer-form");
const experienceInput = document.querySelector("#experience");
const targetRoleInput = document.querySelector("#target-role");
const toneInput = document.querySelector("#tone");
const submitButton = document.querySelector("#submit-button");
const sampleButton = document.querySelector("#sample-button");
const statusPill = document.querySelector("#status-pill");
const resultsContainer = document.querySelector("#results");
const emptyState = document.querySelector("#empty-state");
const historyList = document.querySelector("#history-list");
const historyCount = document.querySelector("#history-count");

const sampleText =
  "我在一家跨境电商公司做运营实习，主要负责整理店铺销售数据和用户反馈，每天做日报给主管，也会和产品同学沟通哪些问题比较影响转化，后来帮团队把反馈分类方式改了一下，大家看问题更快。";

function setStatus(text, state = "ready") {
  statusPill.textContent = text;
  statusPill.className = `status-pill ${state === "ready" ? "" : state}`.trim();
}

function clearResults() {
  resultsContainer.innerHTML = "";
  emptyState.hidden = false;
}

function renderError(message) {
  emptyState.hidden = true;
  resultsContainer.innerHTML = `<div class="error-message">${message}</div>`;
  setStatus("Error", "error");
}

function renderResults(results) {
  emptyState.hidden = true;
  resultsContainer.innerHTML = results
    .map(
      (item, index) => `
        <article class="result-card">
          <span class="result-index">${index + 1}</span>
          <p class="bullet">${escapeHtml(item.bullet)}</p>
          <p class="star">${escapeHtml(item.star)}</p>
        </article>
      `,
    )
    .join("");
  setStatus("Done");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function formatDate(value) {
  return new Intl.DateTimeFormat("zh-CN", {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

function renderHistory(records) {
  historyCount.textContent = `${records.length} 条`;

  if (records.length === 0) {
    historyList.innerHTML = '<p class="history-state">暂无历史记录。</p>';
    return;
  }

  historyList.innerHTML = records
    .map(
      (record) => `
        <article class="history-item">
          <div class="history-meta">
            <span>#${record.id}</span>
            <time datetime="${escapeHtml(record.created_at)}">${escapeHtml(formatDate(record.created_at))}</time>
          </div>
          <div class="history-content">
            <div>
              <span class="history-label">中文原话</span>
              <p>${escapeHtml(record.raw_text)}</p>
            </div>
            <div>
              <span class="history-label">英文结果</span>
              <p class="history-result">${escapeHtml(record.ai_result)}</p>
            </div>
          </div>
        </article>
      `,
    )
    .join("");
}

async function loadHistory() {
  try {
    const response = await fetch("/api/history");
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "Unable to load history.");
    }

    renderHistory(payload);
  } catch (error) {
    historyList.innerHTML = `<p class="history-state error-message">${escapeHtml(error.message)}</p>`;
  }
}

sampleButton.addEventListener("click", () => {
  experienceInput.value = sampleText;
  targetRoleInput.value = "Business Analyst Intern";
  toneInput.value = "impact-focused";
  experienceInput.focus();
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearResults();
  setStatus("Working", "loading");
  submitButton.disabled = true;

  try {
    const response = await fetch("/api/optimize", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        experience: experienceInput.value.trim(),
        target_role: targetRoleInput.value.trim() || null,
        tone: toneInput.value,
      }),
    });

    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "Request failed.");
    }

    renderResults(payload.results);
  } catch (error) {
    renderError(error.message || "Unable to optimize this experience.");
  } finally {
    submitButton.disabled = false;
  }
});

loadHistory();
