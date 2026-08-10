/* =========================================================
   VidNote AI — front-end logic
   Handles: nav menu, uploading/processing, tab rendering,
   quiz interactivity, flashcards, text-to-speech, copy/download,
   language translation, and toast notifications.
   ========================================================= */

// ---------------------------------------------------------
// Mobile nav toggle (present on every page)
// ---------------------------------------------------------
(function initNav() {
  const toggle = document.getElementById("navToggle");
  const navbar = document.querySelector(".navbar");
  if (!toggle || !navbar) return;
  toggle.addEventListener("click", () => {
    const isOpen = navbar.classList.toggle("menu-open");
    toggle.setAttribute("aria-expanded", isOpen ? "true" : "false");
  });
})();

// Only run the dashboard logic on the dashboard page.
if (document.getElementById("inputSection")) {
  initDashboard();
}

function initDashboard() {
  // -------------------------------------------------------
  // State
  // -------------------------------------------------------
  /* -------------------------------------------------------
     ⚡ BOLT OPTIMIZATION: Hierarchical & Independent Caching
     - `cache` is structured hierarchically: state.cache[lang][tab]
       This preserves already translated study notes/quizzes/flashcards,
       allowing instant switching between languages without calling
       the OpenAI Translation API or triggering network requests again.
     - `transcript` is stored separately as a language-independent resource.
       The transcript API does not need translation on the fly, so switching
       languages should never trigger a re-fetch of the full transcript text.
     ------------------------------------------------------- */
  const state = {
    jobId: null,
    title: "",
    source: "",
    hasTimestamps: false,
    lang: "en",
    cache: {},        // Hierarchical cache: lang -> contentType -> rendered data
    transcript: null, // Cache for the language-independent transcript data
    activeTab: "summary",
    quizAnswered: {},
  };

  // -------------------------------------------------------
  // Element refs
  // -------------------------------------------------------
  const inputSection = document.getElementById("inputSection");
  const processingSection = document.getElementById("processingSection");
  const errorSection = document.getElementById("errorSection");
  const resultsSection = document.getElementById("resultsSection");

  const youtubeUrlInput = document.getElementById("youtubeUrl");
  const processYoutubeBtn = document.getElementById("processYoutubeBtn");

  const fileInput = document.getElementById("fileInput");
  const dropzone = document.getElementById("dropzone");
  const dropzoneText = document.getElementById("dropzoneText");
  const processUploadBtn = document.getElementById("processUploadBtn");
  const uploadProgress = document.getElementById("uploadProgress");
  const uploadProgressBar = document.getElementById("uploadProgressBar");

  const errorMessage = document.getElementById("errorMessage");
  const retryBtn = document.getElementById("retryBtn");
  const resetBtn = document.getElementById("resetBtn");

  const resultTitle = document.getElementById("resultTitle");
  const resultSource = document.getElementById("resultSource");
  const languageSelect = document.getElementById("languageSelect");

  const tabsBar = document.getElementById("tabs");

  // -------------------------------------------------------
  // Helpers: screens
  // -------------------------------------------------------
  function showScreen(name) {
    inputSection.hidden = name !== "input";
    processingSection.hidden = name !== "processing";
    errorSection.hidden = name !== "error";
    resultsSection.hidden = name !== "results";
  }

  function showError(message) {
    errorMessage.textContent = message || "We couldn't process this video. Please check the URL and try again.";
    showScreen("error");
  }

  // -------------------------------------------------------
  // Toasts
  // -------------------------------------------------------
  function toast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    const el = document.createElement("div");
    el.className = `toast ${type}`;
    el.textContent = message;
    container.appendChild(el);
    setTimeout(() => el.remove(), 3200);
  }

  // -------------------------------------------------------
  // Processing step animation
  // -------------------------------------------------------
  let processingTimer = null;

  function runProcessingAnimation(steps) {
    clearProcessingAnimation();
    const items = document.querySelectorAll("#processingSteps li");
    items.forEach((li) => li.classList.remove("active", "done"));
    let i = 0;
    function advance() {
      items.forEach((li, idx) => {
        li.classList.toggle("active", idx === i);
        li.classList.toggle("done", idx < i);
      });
      i++;
      if (i < items.length) {
        processingTimer = setTimeout(advance, 1100);
      }
    }
    advance();
  }

  function clearProcessingAnimation() {
    if (processingTimer) clearTimeout(processingTimer);
  }

  // -------------------------------------------------------
  // Step 1a: Process YouTube URL
  // -------------------------------------------------------
  processYoutubeBtn.addEventListener("click", async () => {
    const url = youtubeUrlInput.value.trim();
    if (!url) {
      toast("Please paste a YouTube link first.", "error");
      return;
    }
    showScreen("processing");
    runProcessingAnimation();

    try {
      const res = await fetch("/api/process/youtube", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ url }),
      });
      const data = await res.json();
      clearProcessingAnimation();
      if (!res.ok) {
        showError(data.error);
        return;
      }
      onProcessed(data);
    } catch (err) {
      clearProcessingAnimation();
      showError("A network error occurred. Please check your connection and try again.");
    }
  });

  // -------------------------------------------------------
  // Step 1b: Upload file
  // -------------------------------------------------------
  let selectedFile = null;

  dropzone.addEventListener("dragover", (e) => { e.preventDefault(); dropzone.classList.add("dragover"); });
  dropzone.addEventListener("dragleave", () => dropzone.classList.remove("dragover"));
  dropzone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropzone.classList.remove("dragover");
    if (e.dataTransfer.files.length) {
      fileInput.files = e.dataTransfer.files;
      handleFileSelected();
    }
  });
  fileInput.addEventListener("change", handleFileSelected);

  function handleFileSelected() {
    selectedFile = fileInput.files[0] || null;
    dropzoneText.textContent = selectedFile ? `Selected: ${selectedFile.name}` : "Click to choose a file, or drag it here";
  }

  processUploadBtn.addEventListener("click", async () => {
    if (!selectedFile) {
      toast("Please choose a file to upload first.", "error");
      return;
    }
    showScreen("processing");
    runProcessingAnimation();
    uploadProgress.hidden = false;
    uploadProgressBar.style.width = "0%";

    const formData = new FormData();
    formData.append("file", selectedFile);

    try {
      const data = await uploadWithProgress("/api/process/upload", formData, (pct) => {
        uploadProgressBar.style.width = `${pct}%`;
      });
      clearProcessingAnimation();
      uploadProgress.hidden = true;
      if (data.error) {
        showError(data.error);
        return;
      }
      onProcessed(data);
    } catch (err) {
      clearProcessingAnimation();
      uploadProgress.hidden = true;
      showError("A network error occurred while uploading. Please try again.");
    }
  });

  function uploadWithProgress(url, formData, onProgress) {
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest();
      xhr.open("POST", url);
      xhr.upload.onprogress = (e) => {
        if (e.lengthComputable) onProgress(Math.round((e.loaded / e.total) * 100));
      };
      xhr.onload = () => {
        try {
          const data = JSON.parse(xhr.responseText);
          if (xhr.status >= 200 && xhr.status < 300) resolve(data);
          else resolve(data); // resolve with data.error so caller can display it
        } catch (e) {
          reject(e);
        }
      };
      xhr.onerror = () => reject(new Error("Network error"));
      xhr.send(formData);
    });
  }

  // -------------------------------------------------------
  // After processing succeeds
  // -------------------------------------------------------
  function onProcessed(data) {
    state.jobId = data.job_id;
    state.title = data.title;
    state.source = data.source;
    state.hasTimestamps = data.has_timestamps;
    state.cache = {};
    state.transcript = null;
    state.quizAnswered = {};
    state.lang = "en";
    languageSelect.value = "en";

    resultTitle.textContent = data.title;
    resultSource.textContent = data.source === "youtube" ? "✅ Processed from YouTube" : "✅ Processed from uploaded file";

    // Reset tab panels to loading state
    ["summary", "notes", "keypoints", "quiz", "flashcards", "chapters", "transcript"].forEach(resetPanelLoading);

    // Toggle chapters tab usefulness note if no timestamps
    const chaptersBtn = tabsBar.querySelector('[data-tab="chapters"]');
    chaptersBtn.classList.toggle("dimmed", !state.hasTimestamps);

    activateTab("summary");
    showScreen("results");
    toast("Your study kit is ready! 🎉", "success");
  }

  function resetPanelLoading(type) {
    const box = document.getElementById(`content-${type}`);
    if (box) box.innerHTML = `<div class="skeleton-loader"></div><div class="skeleton-loader"></div><div class="skeleton-loader"></div>`;
  }

  // -------------------------------------------------------
  // Tabs
  // -------------------------------------------------------
  tabsBar.addEventListener("click", (e) => {
    const btn = e.target.closest(".tab-btn");
    if (!btn) return;
    activateTab(btn.dataset.tab);
  });

  function activateTab(tab) {
    state.activeTab = tab;
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.toggle("active", b.dataset.tab === tab));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.toggle("active", p.id === `panel-${tab}`));
    loadTabContent(tab);
  }

  async function loadTabContent(tab) {
    // Check hierarchical cache: lang -> tab
    if (state.cache[state.lang] && state.cache[state.lang][tab]) {
      render(tab, state.cache[state.lang][tab]);
      return;
    }
    if (tab === "transcript") {
      await loadTranscript();
      return;
    }
    if (tab === "chapters" && !state.hasTimestamps) {
      document.getElementById("content-chapters").innerHTML = emptyState(
        "⏱️", "No timestamps available", "Chapters need timed captions, which are only available for YouTube videos with captions."
      );
      return;
    }

    try {
      const endpoint = state.lang === "en"
        ? `/api/generate/${state.jobId}/${tab}`
        : `/api/translate/${state.jobId}/${tab}`;
      const options = state.lang === "en"
        ? { method: "POST" }
        : { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ lang: state.lang }) };

      const res = await fetch(endpoint, options);
      const data = await res.json();
      if (!res.ok) {
        document.getElementById(`content-${tab}`).innerHTML = emptyState("⚠️", "Couldn't generate this", data.error || "Please try again.");
        return;
      }
      if (!state.cache[state.lang]) {
        state.cache[state.lang] = {};
      }
      state.cache[state.lang][tab] = data;
      render(tab, data);
    } catch (err) {
      document.getElementById(`content-${tab}`).innerHTML = emptyState("⚠️", "Couldn't generate this", "Please check your connection and try again.");
    }
  }

  async function loadTranscript() {
    // check dedicated language-independent transcript cache
    if (state.transcript) {
      render("transcript", state.transcript);
      return;
    }
    try {
      const res = await fetch(`/api/transcript/${state.jobId}`);
      const data = await res.json();
      if (!res.ok) {
        document.getElementById("content-transcript").innerHTML = emptyState("⚠️", "Couldn't load transcript", data.error);
        return;
      }
      state.transcript = data;
      render("transcript", data);
    } catch (err) {
      document.getElementById("content-transcript").innerHTML = emptyState("⚠️", "Couldn't load transcript", "Please try again.");
    }
  }

  function emptyState(icon, title, subtitle) {
    return `<div class="empty-state"><div class="empty-icon">${icon}</div><h4>${escapeHtml(title)}</h4><p>${escapeHtml(subtitle || "")}</p></div>`;
  }

  // -------------------------------------------------------
  // Language selector — re-fetch active (and cached) tabs translated
  // -------------------------------------------------------
  languageSelect.addEventListener("change", async () => {
    state.lang = languageSelect.value;
    // Optimization: Do NOT clear state.cache (or state.transcript) here anymore.
    // Instead, rely on our language-specific caching (state.cache[state.lang][tab]).
    // This allows instant switching back and forth between languages without redundant API calls.
    resetPanelLoading(state.activeTab);
    await loadTabContent(state.activeTab);
    toast(state.lang === "en" ? "Switched to English" : "Content translated ✨", "success");
  });

  // -------------------------------------------------------
  // Rendering
  // -------------------------------------------------------
  function render(tab, data) {
    const renderers = {
      summary: renderSummary,
      notes: renderNotes,
      keypoints: renderKeyPoints,
      quiz: renderQuiz,
      flashcards: renderFlashcards,
      chapters: renderChapters,
      transcript: renderTranscript,
    };
    renderers[tab] && renderers[tab](data);
  }

  function renderSummary(data) {
    const box = document.getElementById("content-summary");
    box.innerHTML = `
      <div class="summary-block">
        <h4>Short Summary</h4>
        <p>${escapeHtml(data.short_summary || "")}</p>
      </div>
      <div class="summary-block">
        <h4>Detailed Summary</h4>
        <p>${escapeHtml(data.detailed_summary || "").replace(/\n+/g, "</p><p>")}</p>
      </div>`;
  }

  function renderNotes(data) {
    const box = document.getElementById("content-notes");
    const sections = data.sections || [];
    if (!sections.length) {
      box.innerHTML = emptyState("📚", "No notes generated", "Try a different video.");
      return;
    }
    box.innerHTML = `<h3 style="margin-bottom:18px;">${escapeHtml(data.title || "Study Notes")}</h3>` + sections.map((s) => `
      <div class="note-section">
        <h4>${escapeHtml(s.heading || "")}</h4>
        <ul>${(s.subpoints || []).map((sp) => `<li>${escapeHtml(sp)}</li>`).join("")}</ul>
        ${(s.definitions || []).map((d) => `<div class="definition-chip"><strong>${escapeHtml(d.term)}:</strong> ${escapeHtml(d.definition)}</div>`).join("")}
      </div>`).join("");
  }

  function renderKeyPoints(data) {
    const box = document.getElementById("content-keypoints");
    const points = data.key_points || [];
    if (!points.length) {
      box.innerHTML = emptyState("💡", "No key points generated", "Try a different video.");
      return;
    }
    box.innerHTML = points.map((p, i) => `
      <div class="keypoint-item">
        <span class="keypoint-num">${i + 1}</span>
        <div><h4>${escapeHtml(p.point)}</h4><p>${escapeHtml(p.explanation || "")}</p></div>
      </div>`).join("");
  }

  function renderQuiz(data) {
    const box = document.getElementById("content-quiz");
    const questions = data.questions || [];
    if (!questions.length) {
      box.innerHTML = emptyState("🧩", "No quiz generated", "Try a different video.");
      return;
    }
    state.quizAnswered = {};
    box.innerHTML = questions.map((q, qi) => `
      <div class="quiz-question" data-qi="${qi}">
        <h4>${qi + 1}. ${escapeHtml(q.question)}</h4>
        <div class="quiz-options">
          ${q.options.map((opt, oi) => `<button class="quiz-option" data-qi="${qi}" data-oi="${oi}">${escapeHtml(opt)}</button>`).join("")}
        </div>
        <div class="quiz-explanation" data-qi="${qi}">${escapeHtml(q.explanation || "")}</div>
      </div>`).join("");

    document.getElementById("quizScore").hidden = true;
    document.getElementById("quizRetakeBtn").hidden = true;

    box.querySelectorAll(".quiz-option").forEach((btn) => {
      btn.addEventListener("click", () => handleQuizAnswer(btn, questions));
    });

    document.getElementById("quizRetakeBtn").onclick = () => renderQuiz(data);
  }

  function handleQuizAnswer(btn, questions) {
    const qi = Number(btn.dataset.qi);
    if (state.quizAnswered[qi] !== undefined) return; // already answered

    const oi = Number(btn.dataset.oi);
    const question = questions[qi];
    state.quizAnswered[qi] = oi;

    const questionEl = document.querySelector(`.quiz-question[data-qi="${qi}"]`);
    questionEl.querySelectorAll(".quiz-option").forEach((optBtn) => {
      const optIndex = Number(optBtn.dataset.oi);
      optBtn.disabled = true;
      if (optIndex === question.correct_index) optBtn.classList.add("correct");
      else if (optIndex === oi) optBtn.classList.add("incorrect");
    });
    questionEl.querySelector(".quiz-explanation").classList.add("show");

    if (Object.keys(state.quizAnswered).length === questions.length) {
      showQuizScore(questions);
    }
  }

  function showQuizScore(questions) {
    let correct = 0;
    questions.forEach((q, qi) => { if (state.quizAnswered[qi] === q.correct_index) correct++; });
    const scoreEl = document.getElementById("quizScore");
    scoreEl.hidden = false;
    scoreEl.textContent = `Score: ${correct} / ${questions.length}`;
    document.getElementById("quizRetakeBtn").hidden = false;
  }

  function renderFlashcards(data) {
    const box = document.getElementById("content-flashcards");
    const cards = data.flashcards || [];
    if (!cards.length) {
      box.innerHTML = emptyState("🃏", "No flashcards generated", "Try a different video.");
      return;
    }
    box.innerHTML = cards.map((c, i) => `
      <div class="flashcard" data-i="${i}">
        <div class="flashcard-inner">
          <div class="flashcard-face flashcard-front">${escapeHtml(c.front)}</div>
          <div class="flashcard-face flashcard-back">${escapeHtml(c.back)}</div>
        </div>
      </div>`).join("");

    box.querySelectorAll(".flashcard").forEach((card) => {
      card.addEventListener("click", () => card.classList.toggle("flipped"));
    });
  }

  function renderChapters(data) {
    const box = document.getElementById("content-chapters");
    const chapters = data.chapters || [];
    if (!chapters.length) {
      box.innerHTML = emptyState("⏱️", "No chapters generated", "This video may be too short to divide into chapters.");
      return;
    }
    box.innerHTML = chapters.map((c) => `
      <div class="chapter-item">
        <span class="chapter-time">${escapeHtml(c.timestamp)}</span>
        <div><h4>${escapeHtml(c.title)}</h4><p>${escapeHtml(c.description || "")}</p></div>
      </div>`).join("");
  }

  function renderTranscript(data) {
    const box = document.getElementById("content-transcript");
    box.textContent = data.full_text || "No transcript available.";
  }

  // -------------------------------------------------------
  // Copy / Download / Text-to-Speech
  // -------------------------------------------------------
  document.addEventListener("click", (e) => {
    const copyBtn = e.target.closest(".copy-btn");
    const downloadBtn = e.target.closest(".download-btn");
    const speakBtn = e.target.closest(".speak-btn");

    if (copyBtn) doCopy(copyBtn.dataset.target);
    if (downloadBtn) doDownload(downloadBtn.dataset.target);
    if (speakBtn) doSpeak(speakBtn);
  });

  function getPlainText(target) {
    const box = document.getElementById(`content-${target}`);
    return box ? box.innerText.trim() : "";
  }

  async function doCopy(target) {
    const text = getPlainText(target);
    if (!text) { toast("Nothing to copy yet.", "error"); return; }
    try {
      await navigator.clipboard.writeText(text);
      toast("Copied to clipboard!", "success");
    } catch (err) {
      toast("Couldn't copy — please select and copy manually.", "error");
    }
  }

  function doDownload(target) {
    const text = getPlainText(target);
    if (!text) { toast("Nothing to download yet.", "error"); return; }
    const blob = new Blob([text], { type: "text/plain" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `vidnote-${target}.txt`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    URL.revokeObjectURL(url);
    toast("Download started.", "success");
  }

  let currentUtterance = null;

  function doSpeak(btn) {
    const target = btn.dataset.target;
    if (!("speechSynthesis" in window)) {
      toast("Text-to-speech isn't supported in this browser.", "error");
      return;
    }
    if (window.speechSynthesis.speaking) {
      window.speechSynthesis.cancel();
      btn.textContent = "🔊 Listen";
      if (currentUtterance) currentUtterance = null;
      return;
    }
    const text = getPlainText(target);
    if (!text) { toast("Nothing to read yet.", "error"); return; }
    currentUtterance = new SpeechSynthesisUtterance(text);
    currentUtterance.rate = 1;
    currentUtterance.onend = () => { btn.textContent = "🔊 Listen"; };
    btn.textContent = "⏸️ Stop";
    window.speechSynthesis.speak(currentUtterance);
  }

  // -------------------------------------------------------
  // Reset / retry
  // -------------------------------------------------------
  retryBtn.addEventListener("click", () => showScreen("input"));

  resetBtn.addEventListener("click", () => {
    window.speechSynthesis && window.speechSynthesis.cancel();
    youtubeUrlInput.value = "";
    fileInput.value = "";
    selectedFile = null;
    dropzoneText.textContent = "Click to choose a file, or drag it here";
    showScreen("input");
  });

  // -------------------------------------------------------
  // Utility
  // -------------------------------------------------------
  function escapeHtml(str) {
    if (str === undefined || str === null) return "";
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }
}
