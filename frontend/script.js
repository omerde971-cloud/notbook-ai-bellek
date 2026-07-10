const API = "/api/memories";

const grid = document.getElementById("grid");
const emptyState = document.getElementById("emptyState");
const searchInput = document.getElementById("searchInput");
const categoryFilter = document.getElementById("categoryFilter");
const addBtn = document.getElementById("addBtn");
const modalOverlay = document.getElementById("modalOverlay");
const cancelBtn = document.getElementById("cancelBtn");
const saveBtn = document.getElementById("saveBtn");
const fieldTitle = document.getElementById("fieldTitle");
const fieldContent = document.getElementById("fieldContent");
const fieldTags = document.getElementById("fieldTags");
const fieldCategory = document.getElementById("fieldCategory");
const toast = document.getElementById("toast");

let allMemories = [];
let toastTimer = null;

function showToast(msg) {
  toast.textContent = msg;
  toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => (toast.hidden = true), 2200);
}

function escapeHtml(str) {
  const div = document.createElement("div");
  div.textContent = str ?? "";
  return div.innerHTML;
}

function renderCategories(memories) {
  const cats = [...new Set(memories.map((m) => m.category).filter(Boolean))].sort();
  const current = categoryFilter.value;
  categoryFilter.innerHTML = '<option value="">Tüm kategoriler</option>';
  cats.forEach((c) => {
    const opt = document.createElement("option");
    opt.value = c;
    opt.textContent = c;
    categoryFilter.appendChild(opt);
  });
  categoryFilter.value = cats.includes(current) ? current : "";
}

function renderMemories(memories) {
  grid.innerHTML = "";
  emptyState.hidden = memories.length !== 0;

  memories.forEach((m, i) => {
    const card = document.createElement("div");
    card.className = "card";
    card.style.animationDelay = `${Math.min(i * 40, 400)}ms`;

    const tags = (m.tags || "")
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean);

    card.innerHTML = `
      <div class="card-header">
        <h3 class="card-title">${escapeHtml(m.title)}</h3>
        <span class="card-category">${escapeHtml(m.category || "genel")}</span>
      </div>
      <div class="card-content">${escapeHtml(m.content)}</div>
      <div class="card-tags">${tags.map((t) => `<span class="tag">#${escapeHtml(t)}</span>`).join("")}</div>
      <div class="card-footer">
        <span class="card-date">${escapeHtml(m.updated_at || m.created_at || "")}</span>
        <button class="card-delete" data-id="${m.id}">Sil</button>
      </div>
    `;
    grid.appendChild(card);
  });

  grid.querySelectorAll(".card-delete").forEach((btn) => {
    btn.addEventListener("click", () => deleteMemory(btn.dataset.id));
  });
}

async function loadMemories() {
  const res = await fetch(API);
  allMemories = await res.json();
  renderCategories(allMemories);
  applyFilters();
}

function applyFilters() {
  const q = searchInput.value.trim().toLowerCase();
  const cat = categoryFilter.value;
  let filtered = allMemories;
  if (cat) filtered = filtered.filter((m) => m.category === cat);
  if (q) {
    filtered = filtered.filter(
      (m) =>
        m.title.toLowerCase().includes(q) ||
        m.content.toLowerCase().includes(q) ||
        (m.tags || "").toLowerCase().includes(q)
    );
  }
  renderMemories(filtered);
}

async function deleteMemory(id) {
  await fetch(`${API}/${id}`, { method: "DELETE" });
  showToast("Kayıt silindi");
  loadMemories();
}

function openModal() {
  fieldTitle.value = "";
  fieldContent.value = "";
  fieldTags.value = "";
  fieldCategory.value = "";
  modalOverlay.hidden = false;
  fieldTitle.focus();
}

function closeModal() {
  modalOverlay.hidden = true;
}

async function saveMemory() {
  const title = fieldTitle.value.trim();
  const content = fieldContent.value.trim();
  if (!title || !content) {
    showToast("Başlık ve içerik zorunlu");
    return;
  }
  await fetch(API, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      title,
      content,
      tags: fieldTags.value.trim(),
      category: fieldCategory.value.trim() || "genel",
    }),
  });
  closeModal();
  showToast("Kayıt eklendi");
  loadMemories();
}

searchInput.addEventListener("input", applyFilters);
categoryFilter.addEventListener("change", applyFilters);
addBtn.addEventListener("click", openModal);
cancelBtn.addEventListener("click", closeModal);
saveBtn.addEventListener("click", saveMemory);
modalOverlay.addEventListener("click", (e) => {
  if (e.target === modalOverlay) closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !modalOverlay.hidden) closeModal();
});

loadMemories();
