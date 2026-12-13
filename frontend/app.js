(() => {
  "use strict";

  
   const state = {
  chatId: null,
  studyMode: true,
  workspaceProfile: "enterprise",
  selectedSources: new Set(),
  streaming: false,
  hardwareData: null,
};


  const els = {
    sidebar: document.getElementById("sidebar"),
    sidebarBackdrop: document.getElementById("sidebarBackdrop"),
    openSidebarBtn: document.getElementById("openSidebarBtn"),
    closeSidebarBtn: document.getElementById("closeSidebarBtn"),
    newChatBtn: document.getElementById("newChatBtn"),
    reindexBtn: document.getElementById("reindexBtn"),
    dropZone: document.getElementById("dropZone"),
    fileUploadInput: document.getElementById("fileUploadInput"),
    indexStats: document.getElementById("indexStats"),
    docList: document.getElementById("docList"),
    chatList: document.getElementById("chatList"),
    hwBadge: document.getElementById("hwBadge"),
    llmDot: document.getElementById("llmDot"),
    hwSummary: document.getElementById("hwSummary"),
    hwDrawer: document.getElementById("hwDrawer"),
    closeHwDrawer: document.getElementById("closeHwDrawer"),
    hwDetailsGrid: document.getElementById("hwDetailsGrid"),
    modelSelect: document.getElementById("modelSelect"),
    studyModeToggle: document.getElementById("studyModeToggle"),
    studyModeLabel: document.getElementById("studyModeLabel"),
    profilePills: document.querySelectorAll(".profile-pill"),
    materialsSectionLabel: document.getElementById("materialsSectionLabel"),
    savedSessionsLabel: document.getElementById("savedSessionsLabel"),
    heroSubtitle: document.getElementById("heroSubtitle"),
    starterGrid: document.querySelector(".starter-grid"),
    themeToggle: document.getElementById("themeToggle"),
    statusBanner: document.getElementById("statusBanner"),
    messagesContainer: document.getElementById("messagesContainer"),
    emptyState: document.getElementById("emptyState"),
    scopeBar: document.getElementById("scopeBar"),
    chatForm: document.getElementById("chatForm"),
    queryInput: document.getElementById("queryInput"),
    sendBtn: document.getElementById("sendBtn"),
  };

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  const workspaceProfiles = {
    academic: {
      strictLabel: "Strict Study Mode",
      newChatLabel: "+ New Study Session",
      materialsLabel: "STUDY MATERIALS",
      savedLabel: "SAVED SESSIONS",
      heroSubtitle: "Running directly off your portable USB drive. Every answer in Strict Mode is grounded in your uploaded textbooks and notes with exact page citations—and refuses to guess.",
      savedTitle: "Study Session",
      starters: [
        ["Summarize Key Concepts", "Get a structured overview with page citations", "Summarize the key concepts from my uploaded materials with exact page numbers."],
        ["Exam Practice Quiz", "Generate citation-backed review questions", "Create 5 exam-style practice questions based strictly on my study materials, and cite where each answer appears."],
        ["Extract Core Definitions", "Build a verified glossary from your PDFs", "List and define the core terminology found in my lecture notes with page references."],
      ],
    },
    enterprise: {
      strictLabel: "Strict Compliance Mode",
      newChatLabel: "+ New Audit & Query",
      materialsLabel: "KNOWLEDGE BASE & SOPs",
      savedLabel: "AUDIT & QUERY LOGS",
      heroSubtitle: "Air-gapped AI for confidential documents, legal files, medical manuals, and field SOPs. Answers strictly from your USB drive with page-level citations and zero data leakage.",
      savedTitle: "Audit & Query",
      starters: [
        ["Summarize SOP & Action Items", "Extract key procedures and operational steps with citations", "Summarize the relevant SOP and extract the key action items from my uploaded documents, with page-level citations."],
        ["Compliance & Clause Check", "Identify rules, limits, and critical clauses from uploaded docs", "Review the uploaded documents and identify compliance requirements, limits, and critical clauses with exact page citations."],
        ["Field Troubleshooting Guide", "Generate step-by-step diagnostic instructions from manuals", "Create a step-by-step field troubleshooting guide based strictly on the uploaded manuals, with citations for every procedure."],
      ],
    },
  };

  function renderWorkspaceProfile(profile) {
    state.workspaceProfile = profile;
    const config = workspaceProfiles[profile];
    els.profilePills.forEach((pill) => {
      pill.classList.toggle("active", pill.dataset.profile === profile);
    });
    els.materialsSectionLabel.textContent = config.materialsLabel;
    els.savedSessionsLabel.textContent = config.savedLabel;
    els.heroSubtitle.textContent = config.heroSubtitle;
    els.newChatBtn.textContent = config.newChatLabel;
    els.studyModeLabel.textContent = state.studyMode ? config.strictLabel : "General Mode";
    els.queryInput.placeholder = profile === "enterprise"
      ? "Ask about SOPs, manuals, compliance, or field procedures grounded in your USB documents... (Enter to send, Shift+Enter for newline)"
      : "Ask an academic question grounded in your uploaded USB documents... (Enter to send, Shift+Enter for newline)";
    els.starterGrid.innerHTML = config.starters.map(([title, description, prompt]) =>
      `<button class="starter-card" type="button" data-prompt="${escapeHtml(prompt)}">
        <strong>${escapeHtml(title)}</strong>
        <span>${escapeHtml(description)}</span>
      </button>`
    ).join("");
  }

  function renderMarkdown(text) {
    // Handle complete or in-progress <think>...</think> blocks from reasoning models (e.g., Qwen3)
    let thinkHtml = "";
    let bodyText = text;
    const closedThink = bodyText.match(/<think>([\s\S]*?)<\/think>/i);
    if (closedThink) {
      const thought = escapeHtml(closedThink[1].trim()).replace(/\n/g, "<br />");
      thinkHtml = `<details class="think-box"><summary>Model reasoning</summary><div class="think-body">${thought}</div></details>`;
      bodyText = bodyText.replace(/<think>[\s\S]*?<\/think>/gi, "").trim();
    } else if (/<think>/i.test(bodyText)) {
      const idx = bodyText.search(/<think>/i);
      const partial = escapeHtml(bodyText.slice(idx + 7).trim()).replace(/\n/g, "<br />");
      thinkHtml = `<details class="think-box" open><summary>Reasoning...</summary><div class="think-body">${partial}</div></details>`;
      bodyText = bodyText.slice(0, idx).trim();
    }

    let html = escapeHtml(bodyText);

    // Protect fenced & inline code blocks from subsequent markdown regexes
    const codePlaceholders = [];
    html = html.replace(/```(?:\w+)?\n?([\s\S]*?)```/g, (_, code) => {
      const idx = codePlaceholders.length;
      codePlaceholders.push(`<pre><code>${code.trim()}</code></pre>`);
      return `\u0000CODE${idx}\u0000`;
    });
    html = html.replace(/`([^`]+)`/g, (_, code) => {
      const idx = codePlaceholders.length;
      codePlaceholders.push(`<code>${code}</code>`);
      return `\u0000CODE${idx}\u0000`;
    });

    // Highlight inline page citations [Book.pdf, Page 12], [Book.pdf, p. 12], or [EXCERPT ... | Page: 12]
    html = html.replace(
      /\[([^\]\n]+?(?:,|\|)\s*(?:p\.|page:?)\s*\d+[^\]\n]*)\]/gi,
      '<span class="cite-badge">[$1]</span>'
    );
    // Bold & italic
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    // Headings & bullet lines
    html = html.replace(/^###\s+(.+)$/gm, "<h4>$1</h4>");
    html = html.replace(/^##\s+(.+)$/gm, "<h3>$1</h3>");
    html = html.replace(/^[-*]\s+(.+)$/gm, "• $1");
    // Line breaks
    html = html.replace(/\n/g, "<br />");

    // Restore protected code blocks
    html = html.replace(/\u0000CODE(\d+)\u0000/g, (_, i) => codePlaceholders[Number(i)]);
    return thinkHtml + html;
  }

  function toggleSidebar(open) {
    els.sidebar.classList.toggle("open", open);
    els.sidebarBackdrop.classList.toggle("hidden", !open);
  }

  async function fetchJson(url, options = {}) {
    const res = await fetch(url, options);
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      throw new Error(data.detail || `Request failed (${res.status})`);
    }
    return data;
  }

  async function refreshHardwareAndModels() {
    try {
      const [hwStatus, modelData] = await Promise.all([
        fetchJson("/api/hardware"),
        fetchJson("/api/models"),
      ]);
      state.hardwareData = hwStatus;
      const hw = hwStatus.hardware;

      els.llmDot.className = "dot " + (hwStatus.running ? "online" : "offline");
      els.hwSummary.textContent = `${hw.tier.toUpperCase()} · ${hw.ram_total_gb} GB RAM · ${hw.primary_backend.toUpperCase()}`;

      const simd = [
        hw.avx2 ? "AVX2" : null,
        hw.avx512 ? "AVX-512" : null,
        hw.fma ? "FMA" : null,
        hw.neon ? "NEON" : null,
      ]
        .filter(Boolean)
        .join(", ") || "Basic x86";

      const gpuText = hw.gpus.length
        ? hw.gpus.map((g) => `${g.name}${g.vram_total_gb ? ` (${g.vram_total_gb} GB)` : ""}`).join("; ")
        : "CPU-only";

      els.hwDetailsGrid.innerHTML = `
        <div class="hw-card"><div class="hw-card-label">Host OS & Arch</div><div class="hw-card-val">${escapeHtml(hw.os_name)} (${escapeHtml(hw.platform_tag)})</div></div>
        <div class="hw-card"><div class="hw-card-label">CPU & SIMD</div><div class="hw-card-val">${escapeHtml(hw.cpu_model)} · ${hw.physical_cores}C/${hw.logical_cores}T (${simd})</div></div>
        <div class="hw-card"><div class="hw-card-label">Memory</div><div class="hw-card-val">${hw.ram_available_gb} GB free / ${hw.ram_total_gb} GB total</div></div>
        <div class="hw-card"><div class="hw-card-label">GPU / Accelerator</div><div class="hw-card-val">${escapeHtml(gpuText)}</div></div>
        <div class="hw-card"><div class="hw-card-label">Router Decision</div><div class="hw-card-val">${escapeHtml(hw.tier_reason)}</div></div>
        <div class="hw-card"><div class="hw-card-label">Inference Binary</div><div class="hw-card-val">${hwStatus.binary_path ? escapeHtml(hwStatus.binary_path) : "Not found in /bin"}</div></div>
      `;

      // Populate model selector dropdown
      els.modelSelect.innerHTML = "";
      if (!modelData.models.length) {
        const opt = document.createElement("option");
        opt.value = "";
        opt.textContent = "No .gguf models in /models";
        els.modelSelect.appendChild(opt);
      } else {
        for (const m of modelData.models) {
          const opt = document.createElement("option");
          opt.value = m.filename;
          const tags = [
            m.tier.toUpperCase(),
            `${m.size_gb} GB`,
            m.is_recommended ? "Auto" : null,
            !m.fits_hardware ? "Heavy" : null,
          ]
            .filter(Boolean)
            .join(" · ");
          opt.textContent = `${m.display_name} [${tags}]`;
          if (modelData.active_model && modelData.active_model.filename === m.filename) {
            opt.selected = true;
          }
          els.modelSelect.appendChild(opt);
        }
      }

      if (hwStatus.last_error) {
        els.statusBanner.textContent = `Runtime Notice: ${hwStatus.last_error}`;
        els.statusBanner.classList.remove("hidden");
      } else {
        els.statusBanner.classList.add("hidden");
      }
    } catch (err) {
      els.hwSummary.textContent = "Diagnostics error";
      els.statusBanner.textContent = err.message;
      els.statusBanner.classList.remove("hidden");
    }
  }

  function updateScopeBar() {
    if (state.selectedSources.size === 0) {
      els.scopeBar.classList.add("hidden");
      els.scopeBar.textContent = "";
    } else {
      els.scopeBar.classList.remove("hidden");
      els.scopeBar.textContent = `Searching only: ${Array.from(state.selectedSources).join(", ")}`;
    }
  }

  async function refreshDocuments() {
    try {
      const data = await fetchJson("/api/documents");
      els.indexStats.textContent = `${data.documents.length} files · ${data.total_chunks} chunks · ${data.vector_backend.toUpperCase()} + BM25 (${data.embed_backend})`;
      els.docList.innerHTML = "";

      if (!data.documents.length) {
        els.docList.innerHTML = `<div class="doc-meta">No files in <code>/study_materials</code> yet.</div>`;
        return;
      }

      for (const doc of data.documents) {
        const row = document.createElement("div");
        row.className = "doc-item";

        const cb = document.createElement("input");
        cb.type = "checkbox";
        cb.checked = state.selectedSources.has(doc.filename);
        cb.title = "Filter chat retrieval to this document";
        cb.addEventListener("change", () => {
          if (cb.checked) state.selectedSources.add(doc.filename);
          else state.selectedSources.delete(doc.filename);
          updateScopeBar();
        });

        const info = document.createElement("div");
        info.className = "doc-item-info";
        const sizeMb = (doc.size_bytes / (1024 * 1024)).toFixed(2);
        info.innerHTML = `
          <div class="doc-name" title="${escapeHtml(doc.filename)}">${escapeHtml(doc.filename)}</div>
          <div class="doc-meta">${doc.pages} pages · ${doc.chunks} chunks · ${sizeMb} MB</div>
        `;

        const delBtn = document.createElement("button");
        delBtn.className = "del-btn";
        delBtn.textContent = "🗑";
        delBtn.title = "Remove from USB /study_materials";
        delBtn.addEventListener("click", async () => {
          if (!confirm(`Delete "${doc.filename}" from USB?`)) return;
          await fetchJson(`/api/documents/${encodeURIComponent(doc.filename)}`, { method: "DELETE" });
          state.selectedSources.delete(doc.filename);
          updateScopeBar();
          await refreshDocuments();
        });

        row.append(cb, info, delBtn);
        els.docList.appendChild(row);
      }
    } catch (err) {
      els.indexStats.textContent = `Error: ${err.message}`;
    }
  }

  async function refreshChatList() {
    try {
      const data = await fetchJson("/api/chats");
      els.chatList.innerHTML = "";
      if (!data.chats.length) {
        els.chatList.innerHTML = `<div class="doc-meta">No saved entries yet.</div>`;
        return;
      }
      const savedTitle = workspaceProfiles[state.workspaceProfile].savedTitle;
      for (const c of data.chats) {
        const row = document.createElement("div");
        row.className = "chat-item" + (c.chat_id === state.chatId ? " active" : "");

        const title = document.createElement("div");
        title.className = "chat-title";
        title.textContent = c.title || savedTitle;
        title.addEventListener("click", () => loadChat(c.chat_id));

        const del = document.createElement("button");
        del.className = "del-btn";
        del.textContent = "✕";
        del.title = "Delete session";
        del.addEventListener("click", async (e) => {
          e.stopPropagation();
          await fetchJson(`/api/chats/${encodeURIComponent(c.chat_id)}`, { method: "DELETE" });
          if (state.chatId === c.chat_id) startNewChat();
          else await refreshChatList();
        });

        row.append(title, del);
        els.chatList.appendChild(row);
      }
    } catch {
      // ignore transient error
    }
  }

  function startNewChat() {
    state.chatId = null;
    els.messagesContainer.innerHTML = "";
    els.messagesContainer.appendChild(els.emptyState);
    els.emptyState.classList.remove("hidden");
    refreshChatList();
    toggleSidebar(false);
  }

  async function loadChat(chatId) {
    try {
      const data = await fetchJson(`/api/chats/${encodeURIComponent(chatId)}`);
      state.chatId = data.chat_id;
      els.emptyState.classList.add("hidden");
      els.messagesContainer.innerHTML = "";
      for (const m of data.messages || []) {
        appendMessage(m.role, m.content, m.citations || []);
      }
      await refreshChatList();
      toggleSidebar(false);
    } catch (err) {
      alert(err.message);
    }
  }

  function appendMessage(role, content, citations = []) {
    els.emptyState.classList.add("hidden");
    const row = document.createElement("div");
    row.className = `msg-row ${role}`;

    const bubble = document.createElement("div");
    bubble.className = "msg-bubble";
    bubble.innerHTML = role === "user" ? escapeHtml(content).replace(/\n/g, "<br />") : renderMarkdown(content);
    row.appendChild(bubble);

    let citationsEl = null;
    if (role === "assistant" && citations.length) {
      citationsEl = buildCitationsElement(citations);
      row.appendChild(citationsEl);
    }

    els.messagesContainer.appendChild(row);
    els.messagesContainer.scrollTop = els.messagesContainer.scrollHeight;
    return { row, bubble };
  }

  function buildCitationsElement(citations) {
    const details = document.createElement("details");
    details.className = "citations-box";
    const summary = document.createElement("summary");
    const evidenceLabel = state.workspaceProfile === "enterprise" ? "Retrieved Compliance Evidence" : "Retrieved Study Evidence";
    summary.textContent = `${evidenceLabel} (${citations.length} excerpts)`;
    details.appendChild(summary);

    for (const c of citations) {
      const card = document.createElement("div");
      card.className = "citation-card";
      card.innerHTML = `
        <div class="citation-meta">[${c.rank}] ${escapeHtml(c.source)} · ${escapeHtml(c.chapter)} · Page ${c.page} (score ${c.score})</div>
        <div class="citation-snippet">${escapeHtml(c.snippet)}</div>
      `;
      details.appendChild(card);
    }
    return details;
  }

  async function handleFilesUpload(fileList) {
    if (!fileList || !fileList.length) return;
    els.indexStats.textContent = "Uploading & indexing onto USB...";
    for (const file of fileList) {
      const fd = new FormData();
      fd.append("file", file);
      try {
        await fetchJson("/api/documents/upload", { method: "POST", body: fd });
      } catch (err) {
        alert(`Upload failed for ${file.name}: ${err.message}`);
      }
    }
    await refreshDocuments();
  }

  async function sendQuery(queryText) {
    if (state.streaming || !queryText.trim()) return;
    state.streaming = true;
    els.sendBtn.disabled = true;

    appendMessage("user", queryText);
    const { row, bubble } = appendMessage("assistant", "Thinking...");
    let rawAnswer = "";
    let latestCitations = [];

    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: queryText,
          chat_id: state.chatId,
          study_mode: state.studyMode,
          workspace_profile: state.workspaceProfile,
          selected_sources: state.selectedSources.size ? Array.from(state.selectedSources) : null,
        }),
      });

      if (!resp.ok || !resp.body) {
        throw new Error(`Server returned ${resp.status}`);
      }

      const reader = resp.body.getReader();
      const decoder = new TextDecoder();
      let buffer = "";
      let currentEvent = "message";

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });

        const lines = buffer.split(/\r?\n/);
        buffer = lines.pop() || "";

        for (const line of lines) {
          if (line.startsWith("event:")) {
            currentEvent = line.slice(6).trim();
          } else if (line.startsWith("data:")) {
            const payload = JSON.parse(line.slice(5).trim());
            if (currentEvent === "meta") {
              state.chatId = payload.chat_id;
              latestCitations = payload.citations || [];
            } else if (currentEvent === "token") {
              rawAnswer += payload.text || "";
              bubble.innerHTML = renderMarkdown(rawAnswer);
              els.messagesContainer.scrollTop = els.messagesContainer.scrollHeight;
            } else if (currentEvent === "error") {
              bubble.innerHTML = `<span style="color:var(--danger)">${escapeHtml(payload.message)}</span>`;
            }
          }
        }
      }

      if (latestCitations.length) {
        row.appendChild(buildCitationsElement(latestCitations));
      }
      await refreshChatList();
    } catch (err) {
      bubble.innerHTML = `<span style="color:var(--danger)">Error: ${escapeHtml(err.message)}</span>`;
    } finally {
      state.streaming = false;
      els.sendBtn.disabled = false;
      els.queryInput.focus();
    }
  }

  // Event Wiring
  els.openSidebarBtn.addEventListener("click", () => toggleSidebar(true));
  els.closeSidebarBtn.addEventListener("click", () => toggleSidebar(false));
  els.sidebarBackdrop.addEventListener("click", () => toggleSidebar(false));
  els.newChatBtn.addEventListener("click", startNewChat);

  els.hwBadge.addEventListener("click", () => els.hwDrawer.classList.toggle("hidden"));
  els.closeHwDrawer.addEventListener("click", () => els.hwDrawer.classList.add("hidden"));

  els.themeToggle.addEventListener("click", () => {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    document.documentElement.setAttribute("data-theme", cur === "dark" ? "light" : "dark");
  });

  els.studyModeToggle.addEventListener("click", () => {
    state.studyMode = !state.studyMode;
    els.studyModeToggle.classList.toggle("active", state.studyMode);
    const config = workspaceProfiles[state.workspaceProfile];
    els.studyModeLabel.textContent = state.studyMode ? config.strictLabel : "General Mode";
  });

  els.profilePills.forEach((pill) => {
    pill.addEventListener("click", () => renderWorkspaceProfile(pill.dataset.profile));
  });

  els.modelSelect.addEventListener("change", async () => {
    const chosen = els.modelSelect.value;
    if (!chosen) return;
    els.llmDot.className = "dot";
    els.hwSummary.textContent = `Switching to ${chosen}...`;
    try {
      await fetchJson("/api/models/switch", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ filename: chosen }),
      });
    } catch (err) {
      alert(`Model switch failed: ${err.message}`);
    } finally {
      await refreshHardwareAndModels();
    }
  });

  els.reindexBtn.addEventListener("click", async () => {
    els.indexStats.textContent = "Re-indexing /study_materials...";
    await fetchJson("/api/documents/reindex", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ force: false }),
    });
    await refreshDocuments();
  });

  els.fileUploadInput.addEventListener("change", () => {
    handleFilesUpload(els.fileUploadInput.files);
    els.fileUploadInput.value = "";
  });

  els.dropZone.addEventListener("dragover", (e) => {
    e.preventDefault();
    els.dropZone.classList.add("dragover");
  });
  els.dropZone.addEventListener("dragleave", () => els.dropZone.classList.remove("dragover"));
  els.dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    els.dropZone.classList.remove("dragover");
    handleFilesUpload(e.dataTransfer.files);
  });

  els.starterGrid.addEventListener("click", (event) => {
    const btn = event.target.closest(".starter-card");
    if (!btn) return;
    const prompt = btn.getAttribute("data-prompt") || "";
    els.queryInput.value = "";
    sendQuery(prompt);
  });

  els.queryInput.addEventListener("input", () => {
    els.queryInput.style.height = "auto";
    els.queryInput.style.height = Math.min(els.queryInput.scrollHeight, 150) + "px";
  });

  els.queryInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      els.chatForm.requestSubmit();
    }
  });

  els.chatForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const q = els.queryInput.value.trim();
    if (!q) return;
    els.queryInput.value = "";
    els.queryInput.style.height = "auto";
    sendQuery(q);
  });

  // Boot in Enterprise & Field Ops mode.
  renderWorkspaceProfile("enterprise");
  Promise.all([refreshHardwareAndModels(), refreshDocuments(), refreshChatList()]);
  
})();
