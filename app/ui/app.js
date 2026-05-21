const uploadForm = document.querySelector("#upload-form");
const pdfInput = document.querySelector("#pdf-input");
const uploadStatus = document.querySelector("#upload-status");
const documentsEl = document.querySelector("#documents");
const refreshButton = document.querySelector("#refresh-documents");
const queryForm = document.querySelector("#query-form");
const questionInput = document.querySelector("#question");
const topKInput = document.querySelector("#top-k");
const minScoreInput = document.querySelector("#min-score");
const answerEl = document.querySelector("#answer");

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, (char) => {
    const entities = {
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#039;",
    };
    return entities[char];
  });
}

function setBusy(button, busy, label) {
  button.disabled = busy;
  if (label) {
    button.textContent = label;
  }
}

async function fetchJson(url, options = {}) {
  const response = await fetch(url, options);
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(payload.detail || "Request failed");
  }
  return payload;
}

async function loadDocuments() {
  documentsEl.innerHTML = '<p class="status">Loading documents...</p>';
  try {
    const payload = await fetchJson("/api/v1/documents");
    if (!payload.documents.length) {
      documentsEl.innerHTML = '<p class="status">No PDFs indexed yet.</p>';
      return;
    }

    documentsEl.innerHTML = payload.documents
      .map(
        (doc) => `
          <article class="document">
            <strong>${escapeHtml(doc.filename)}</strong>
            <p class="meta">${doc.pages} page${doc.pages === 1 ? "" : "s"} · ${doc.chunks} chunks</p>
            <p class="meta">${escapeHtml(doc.document_id)}</p>
          </article>
        `
      )
      .join("");
  } catch (error) {
    documentsEl.innerHTML = `<p class="status error">${escapeHtml(error.message)}</p>`;
  }
}

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const files = Array.from(pdfInput.files || []);
  if (!files.length) {
    uploadStatus.textContent = "Choose at least one PDF first.";
    return;
  }

  const button = uploadForm.querySelector("button");
  setBusy(button, true, "Indexing...");
  uploadStatus.textContent = `Indexing ${files.length} file${files.length === 1 ? "" : "s"}...`;

  try {
    const formData = new FormData();
    files.forEach((file) => formData.append("files", file));
    const payload = await fetchJson("/api/v1/documents/ingest/batch", {
      method: "POST",
      body: formData,
    });
    const chunks = payload.reduce((total, item) => total + item.chunks_indexed, 0);
    uploadStatus.textContent = `Indexed ${payload.length} document${payload.length === 1 ? "" : "s"} with ${chunks} chunks.`;
    pdfInput.value = "";
    await loadDocuments();
  } catch (error) {
    uploadStatus.textContent = error.message;
    uploadStatus.classList.add("error");
  } finally {
    setBusy(button, false, "Index documents");
  }
});

queryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = queryForm.querySelector("button");
  setBusy(button, true, "Thinking...");
  answerEl.className = "answer";
  answerEl.innerHTML = '<p class="status">Retrieving sources and drafting an answer...</p>';

  try {
    const payload = await fetchJson("/api/v1/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question: questionInput.value,
        top_k: Number(topKInput.value),
        min_score: Number(minScoreInput.value),
      }),
    });

    const citations = payload.contexts
      .map(
        (context, index) => `
          <article class="citation">
            <div class="citation-meta">
              <strong>${index + 1}. ${escapeHtml(context.filename)}</strong>
              <span>page ${context.page}</span>
              <span class="score">score ${context.score.toFixed(4)}</span>
            </div>
            <blockquote>${escapeHtml(context.text)}</blockquote>
          </article>
        `
      )
      .join("");

    answerEl.innerHTML = `
      <article class="answer-card">
        <h3>Answer</h3>
        <p>${escapeHtml(payload.answer)}</p>
        <p class="meta">Model: ${escapeHtml(payload.model)} · ${payload.latency_ms} ms</p>
      </article>
      <section class="citations">
        <h3>Retrieved Sources</h3>
        ${citations}
      </section>
    `;
  } catch (error) {
    answerEl.innerHTML = `<p class="status error">${escapeHtml(error.message)}</p>`;
  } finally {
    setBusy(button, false, "Ask");
  }
});

refreshButton.addEventListener("click", loadDocuments);
loadDocuments();
