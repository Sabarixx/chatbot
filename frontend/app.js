/**
 * app.js — SchoolGPT Frontend Logic
 * 
 * Handles:
 * - Sending questions to the FastAPI backend
 * - Rendering bot answers with citations
 * - File uploads (PDF and Excel)
 * - Mode switching (auto / academic / school)
 * - UI interactions (typing indicator, sidebar toggle)
 */

// ─── Configuration ────────────────────────────────────────────────────────────
const API_BASE = "http://localhost:8000/api";

// ─── State ───────────────────────────────────────────────────────────────────
let currentMode = "auto";
let isLoading = false;
const sessionId = "session_" + Date.now() + "_" + Math.random().toString(36).substring(2, 11);


// ─── DOM References ───────────────────────────────────────────────────────────
const chatMessages    = document.getElementById("chatMessages");
const chatInput       = document.getElementById("chatInput");
const sendBtn         = document.getElementById("sendBtn");
const typingIndicator = document.getElementById("typingIndicator");
const headerMode      = document.getElementById("headerMode");
const uploadStatus    = document.getElementById("uploadStatus");
const countAcademic   = document.getElementById("countAcademic");
const countSchool     = document.getElementById("countSchool");
const sidebar         = document.getElementById("sidebar");

// ─── Init ────────────────────────────────────────────────────────────────────
document.addEventListener("DOMContentLoaded", () => {
  fetchStats();
  setupEventListeners();
});

// ─── Event Listeners ─────────────────────────────────────────────────────────
function setupEventListeners() {

  // Send on Enter (Shift+Enter = newline)
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  });

  // Auto-resize textarea as user types
  chatInput.addEventListener("input", () => {
    chatInput.style.height = "auto";
    chatInput.style.height = Math.min(chatInput.scrollHeight, 120) + "px";
  });

  // Send button click
  sendBtn.addEventListener("click", sendMessage);

  // Mode buttons
  document.querySelectorAll(".mode-btn").forEach(btn => {
    btn.addEventListener("click", () => {
      document.querySelectorAll(".mode-btn").forEach(b => b.classList.remove("active"));
      btn.classList.add("active");
      currentMode = btn.dataset.mode;
      updateHeaderMode();
    });
  });

  // Quick chip questions
  document.querySelectorAll(".chip").forEach(chip => {
    chip.addEventListener("click", () => {
      chatInput.value = chip.dataset.q;
      chatInput.dispatchEvent(new Event("input"));
      sendMessage();
    });
  });

  // Sidebar toggle (desktop)
  document.getElementById("sidebarToggle").addEventListener("click", () => {
    sidebar.classList.toggle("collapsed");
  });

  // Sidebar toggle (mobile)
  document.getElementById("sidebarToggleMobile")?.addEventListener("click", () => {
    sidebar.classList.toggle("open");
  });

  // PDF upload
  document.getElementById("pdfInput").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) uploadFile(file, "pdf");
  });

  // Excel/CSV upload
  document.getElementById("excelInput").addEventListener("change", (e) => {
    const file = e.target.files[0];
    if (file) uploadFile(file, "excel");
  });
}

// ─── Mode Header Text ─────────────────────────────────────────────────────────
function updateHeaderMode() {
  const modeTexts = {
    auto:     "🔮 Auto Mode — Ask anything",
    academic: "📚 Academic Mode — Textbook Q&A",
    school:   "🏫 School Mode — School Intelligence",
  };
  headerMode.textContent = modeTexts[currentMode] || modeTexts.auto;
}

// ─── Send Message ─────────────────────────────────────────────────────────────
async function sendMessage() {
  const question = chatInput.value.trim();
  if (!question || isLoading) return;

  // Append user message
  appendMessage("user", question);

  // Clear input
  chatInput.value = "";
  chatInput.style.height = "auto";

  // Show typing indicator
  setLoading(true);

  try {
    const response = await fetch(`${API_BASE}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, mode: currentMode, session_id: sessionId }),
    });

    if (!response.ok) {
      throw new Error(`Server error: ${response.status}`);
    }

    const data = await response.json();
    appendBotMessage(data);

  } catch (err) {
    appendBotMessage({
      answer: `⚠️ Could not connect to the SchoolGPT server.\n\nMake sure you've started the backend:\n\`cd backend && uvicorn main:app --reload\`\n\nError: ${err.message}`,
      citations: [],
      mode_used: "error",
      chunks_found: 0
    });
  } finally {
    setLoading(false);
  }
}

// ─── Append User Message ──────────────────────────────────────────────────────
function appendMessage(role, text) {
  const div = document.createElement("div");
  div.className = `message ${role === "user" ? "user-message" : "bot-message"}`;

  const avatar = role === "user" ? "👤" : "🎓";
  div.innerHTML = `
    <div class="message-avatar">${avatar}</div>
    <div class="message-content">
      <div class="message-bubble">
        <p>${escapeHtml(text).replace(/\n/g, "<br>")}</p>
      </div>
      <span class="message-time">${getTime()}</span>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom();
}

// ─── Append Bot Message (with citations) ─────────────────────────────────────
function appendBotMessage(data) {
  const div = document.createElement("div");
  div.className = "message bot-message";

  // Format the answer text (convert markdown-like patterns)
  const formattedAnswer = formatAnswer(data.answer);

  // Mode badge
  const modeBadge = data.mode_used !== "error"
    ? `<span class="mode-badge ${data.mode_used}">${data.mode_used === "academic" ? "📚 Academic" : "🏫 School"}</span>`
    : "";

  // Citations
  let citationsHtml = "";
  if (data.citations && data.citations.length > 0) {
    const citationItems = data.citations.map(c => {
      if (c.book) {
        // Academic citation
        return `<div class="citation-item">
          📖 <span><strong>${c.book}</strong>${c.chapter ? " — " + c.chapter : ""}${c.page ? " (Page " + c.page + ")" : ""}</span>
        </div>`;
      } else {
        // School data citation
        return `<div class="citation-item school-source">
          📁 <span><strong>${c.source_file}</strong>${c.category ? " (" + c.category + ")" : ""}</span>
        </div>`;
      }
    }).join("");

    citationsHtml = `
      <div class="citations-box">
        <p class="citations-title">📎 Sources (${data.citations.length})</p>
        ${citationItems}
      </div>
    `;
  }

  div.innerHTML = `
    <div class="message-avatar">🎓</div>
    <div class="message-content">
      <div class="message-bubble">
        ${formattedAnswer}
        ${modeBadge}
        ${citationsHtml}
      </div>
      <span class="message-time">${getTime()} · ${data.chunks_found} chunks searched</span>
    </div>
  `;

  chatMessages.appendChild(div);
  scrollToBottom();
}

// ─── Format Answer Text ───────────────────────────────────────────────────────
function formatAnswer(text) {
  if (!text) return "<p>No response.</p>";

  // Convert **bold** to <strong>
  text = text.replace(/\*\*(.*?)\*\*/g, "<strong>$1</strong>");

  // Convert *italic* to <em>
  text = text.replace(/\*(.*?)\*/g, "<em>$1</em>");

  // Convert `code` to <code>
  text = text.replace(/`([^`]+)`/g, "<code>$1</code>");

  // Convert numbered lists
  text = text.replace(/^\d+\.\s+(.+)$/gm, "<li>$1</li>");
  text = text.replace(/(<li>.*<\/li>\n?)+/g, "<ol>$&</ol>");

  // Convert bullet lists
  text = text.replace(/^[-•]\s+(.+)$/gm, "<li>$1</li>");

  // Convert paragraphs (double newlines)
  const paragraphs = text.split(/\n\n+/);
  return paragraphs
    .map(p => p.trim())
    .filter(p => p)
    .map(p => `<p>${p.replace(/\n/g, "<br>")}</p>`)
    .join("");
}

// ─── File Upload ──────────────────────────────────────────────────────────────
async function uploadFile(file, type) {
  setUploadStatus(`⏳ Uploading ${file.name}...`, "loading");

  const formData = new FormData();
  formData.append("file", file);

  let endpoint = "";
  if (type === "pdf") {
    const pdfType = document.getElementById("pdfType").value;
    formData.append("data_type", pdfType);
    endpoint = `${API_BASE}/upload/pdf`;
  } else {
    const category = document.getElementById("excelCategory").value;
    formData.append("data_category", category);
    endpoint = `${API_BASE}/upload/excel`;
  }

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      body: formData,
    });

    const data = await response.json();

    if (response.ok) {
      setUploadStatus(`✅ ${file.name} — ${data.chunks_created} chunks embedded!`, "success");
      fetchStats(); // Refresh stats
      // Show success in chat
      appendBotMessage({
        answer: `📤 Successfully uploaded **${file.name}**!\n\n${data.chunks_created} text chunks have been embedded into the database. You can now ask questions about this content.`,
        citations: [],
        mode_used: type === "pdf" ? "academic" : "school",
        chunks_found: 0
      });
    } else {
      setUploadStatus(`❌ Error: ${data.detail}`, "error");
    }
  } catch (err) {
    setUploadStatus(`❌ Upload failed: ${err.message}`, "error");
  }

  // Reset file input
  document.getElementById(type === "pdf" ? "pdfInput" : "excelInput").value = "";
}

// ─── Fetch Stats ──────────────────────────────────────────────────────────────
async function fetchStats() {
  try {
    const response = await fetch(`${API_BASE}/stats`);
    const data = await response.json();

    const collections = data.collections || {};
    const academicCount = collections["cbse_textbooks"] || 0;
    const schoolCount = collections["school_intelligence"] || 0;

    countAcademic.textContent = academicCount > 0 ? `${academicCount} chunks` : "Empty";
    countSchool.textContent = schoolCount > 0 ? `${schoolCount} chunks` : "Empty";

    // Update status indicator
    const statusEl = document.getElementById("statusIndicator");
    statusEl.querySelector("span:last-child").textContent = "API Connected";
    statusEl.querySelector(".status-dot").className = "status-dot online";

  } catch (err) {
    countAcademic.textContent = "—";
    countSchool.textContent = "—";
    const statusEl = document.getElementById("statusIndicator");
    statusEl.querySelector("span:last-child").textContent = "Server Offline";
    statusEl.querySelector(".status-dot").className = "status-dot";
    statusEl.querySelector(".status-dot").style.background = "#f87171";
  }
}

// ─── Loading State ────────────────────────────────────────────────────────────
function setLoading(state) {
  isLoading = state;
  sendBtn.disabled = state;
  typingIndicator.style.display = state ? "flex" : "none";
  if (state) scrollToBottom();
}

// ─── Upload Status ────────────────────────────────────────────────────────────
function setUploadStatus(msg, type) {
  uploadStatus.textContent = msg;
  uploadStatus.className = `upload-status ${type}`;
  if (type !== "loading") {
    setTimeout(() => {
      uploadStatus.textContent = "";
      uploadStatus.className = "upload-status";
    }, 5000);
  }
}

// ─── Helpers ──────────────────────────────────────────────────────────────────
function scrollToBottom() {
  setTimeout(() => {
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }, 50);
}

function getTime() {
  return new Date().toLocaleTimeString("en-IN", { hour: "2-digit", minute: "2-digit" });
}

function escapeHtml(text) {
  const div = document.createElement("div");
  div.appendChild(document.createTextNode(text));
  return div.innerHTML;
}

// Refresh stats every 30 seconds
setInterval(fetchStats, 30000);
