const state = {
  lang: "en",
  styles: [],
  voices: {},
  providers: [],
  projects: [],
  characters: [],
  activeProject: null,
  selectedCharIds: new Set(),
};

const I18N = {
  en: {
    appTitle: "Cartoon AI Studio",
    appSub: "Termux • Free-First • MVP",
    navProjects: "Projects",
    navStoryboard: "Storyboard",
    navCharacters: "Characters",
    navProviders: "Engines & Queue",
    navExport: "Export",
    projectsHeading: "Create & Manage Projects",
    projectsDesc: "Pick an exact target duration and animation style. Scenes are always split to match your exact length.",
    lblTitle: "Project Title",
    lblIdea: "Story Idea / Prompt",
    lblStyle: "Animation Style",
    lblLanguage: "Story Language",
    lblDuration: "Exact Target Duration",
    lblAspect: "Aspect Ratio",
    lblResolution: "Resolution",
    lblCustomStyle: "Custom Style Notes (Optional)",
    btnCreateProject: "Create Project",
    myProjectsHeading: "My Projects",
    storyboardHeading: "Storyboard & Scene Editor",
    storyboardDesc: "Generate an exact-duration storyboard and edit individual scenes without regenerating everything.",
    selectProjectFirst: "Select or create a project first.",
    lblTargetVsActual: "Target vs Planned Duration",
    btnGenerateStoryboard: "Generate Storyboard",
    btnAddScene: "+ Add Scene",
    lblCastCharacters: "Cast Characters for Consistency",
    lblVoiceProfile: "Voice Profile (Edge-TTS)",
    lblVoiceRate: "Speed %",
    lblVoicePitch: "Pitch Hz",
    btnGenAllVoices: "Generate All Voices",
    charactersHeading: "Character Studio",
    charactersDesc: "Save reusable original characters with locked visual identity tokens and fixed seeds across all scenes.",
    lblCharName: "Character Name",
    lblCharSpecies: "Species / Type",
    lblCharProportions: "Body Proportions",
    lblCharFace: "Facial Features",
    lblCharHair: "Hair / Fur",
    lblCharClothing: "Clothing & Accessories",
    lblCharPalette: "Signature Colors",
    lblCharVoice: "Voice Profile",
    lblCharExpr: "Default Expression",
    lblCharSeed: "Identity Seed",
    btnSaveCharacter: "Save Character",
    savedCharsHeading: "Saved Character Library",
    providersHeading: "AI Engines & Generation Queue",
    providersDesc: "Transparent status of what runs on your Android phone versus optional free APIs or external GPU servers.",
    lblQueueProvider: "Queue With Provider",
    btnQueueActive: "Queue Active Project Scenes",
    engineCatalogHeading: "Configured & Available Engines",
    jobQueueHeading: "Generation Queue History",
    exportHeading: "Export Center (FFmpeg)",
    exportDesc: "Review exact duration compliance, output resolution, and clip chunking before assembling MP4.",
    toggleLabel: "العربية",
  },
  ar: {
    appTitle: "ستوديو الكرتون بالذكاء الاصطناعي",
    appSub: "Termux • مجاني أولاً • MVP",
    navProjects: "المشاريع",
    navStoryboard: "القصة والمشاهد",
    navCharacters: "الشخصيات",
    navProviders: "المحركات والطابور",
    navExport: "التصدير",
    projectsHeading: "إنشاء وإدارة المشاريع",
    projectsDesc: "اختر مدة الفيديو الدقيقة وأسلوب الرسوم المتحركة. يتم تقسيم المشاهد لتطابق المدة المطلوبة بالضبط.",
    lblTitle: "عنوان المشروع",
    lblIdea: "فكرة القصة",
    lblStyle: "أسلوب الأنيميشن",
    lblLanguage: "لغة القصة",
    lblDuration: "المدة الدقيقة للفيديو",
    lblAspect: "نسبة الأبعاد",
    lblResolution: "الدقة",
    lblCustomStyle: "وصف أسلوب مخصص (اختياري)",
    btnCreateProject: "إنشاء مشروع",
    myProjectsHeading: "مشاريعي",
    storyboardHeading: "محرر القصة والمشاهد",
    storyboardDesc: "أنشئ خطة مشاهد مطابقة للمدة الدقيقة وعدّل كل مشهد بشكل منفصل.",
    selectProjectFirst: "اختر أو أنشئ مشروعاً أولاً.",
    lblTargetVsActual: "المدة المطلوبة مقابل المخططة",
    btnGenerateStoryboard: "توليد المشاهد",
    btnAddScene: "+ إضافة مشهد",
    lblCastCharacters: "اختيار الشخصيات لثبات الشكل",
    lblVoiceProfile: "نبرة الصوت (Edge-TTS)",
    lblVoiceRate: "السرعة %",
    lblVoicePitch: "الحدة Hz",
    btnGenAllVoices: "توليد كل الأصوات",
    charactersHeading: "استوديو الشخصيات",
    charactersDesc: "احفظ شخصيات أصلية قابلة لإعادة الاستخدام مع هوية بصرية ثابتة وبذرة Seed موحدة عبر جميع المشاهد.",
    lblCharName: "اسم الشخصية",
    lblCharSpecies: "النوع",
    lblCharProportions: "تناسب الجسم",
    lblCharFace: "ملامح الوجه",
    lblCharHair: "الشعر / الفراء",
    lblCharClothing: "الملابس والإكسسوارات",
    lblCharPalette: "الألوان المميزة",
    lblCharVoice: "نبرة الصوت",
    lblCharExpr: "التعبير الافتراضي",
    lblCharSeed: "بذرة الهوية (Seed)",
    btnSaveCharacter: "حفظ الشخصية",
    savedCharsHeading: "مكتبة الشخصيات المحفوظة",
    providersHeading: "محركات الذكاء الاصطناعي وطابور التوليد",
    providersDesc: "عرض صريح لما يعمل على هاتف أندرويد مقابل واجهات API المجانية أو خوادم GPU الخارجية.",
    lblQueueProvider: "اختر المحرك للطابور",
    btnQueueActive: "إضافة مشاهد المشروع للطابور",
    engineCatalogHeading: "المحركات المتاحة وحالتها",
    jobQueueHeading: "سجل مهام التوليد",
    exportHeading: "مركز التصدير (FFmpeg)",
    exportDesc: "راجع تطابق المدة الدقيقة والدقة وتقسيم المقاطع قبل دمج ملف MP4.",
    toggleLabel: "English",
  },
};

function esc(value) {
  return String(value ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function fmtSec(sec) {
  const s = Math.round(Number(sec) || 0);
  if (s < 60) return `${s}s`;
  const m = Math.floor(s / 60);
  const rem = s % 60;
  return rem ? `${m}m ${rem}s` : `${m}m`;
}

function toast(msg, kind = "ok") {
  const el = document.getElementById("toast");
  el.textContent = msg;
  el.className = `toast ${kind}`;
  clearTimeout(toast._timer);
  toast._timer = setTimeout(() => el.classList.add("hidden"), 3200);
}

async function api(path, options = {}) {
  const res = await fetch(path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

function applyLanguage() {
  const dict = I18N[state.lang];
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const key = el.getAttribute("data-i18n");
    if (dict[key]) el.textContent = dict[key];
  });
  document.getElementById("lang-toggle").textContent = dict.toggleLabel;
  renderStylesSelect();
  renderVoicesSelect();
  renderCharacters();
  renderProviders();
}

function switchView(viewName) {
  document.querySelectorAll(".view").forEach((v) => v.classList.remove("active"));
  document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
  const target = document.getElementById(`view-${viewName}`);
  const btn = document.querySelector(`.nav-btn[data-view="${viewName}"]`);
  if (target) target.classList.add("active");
  if (btn) btn.classList.add("active");

  if (viewName === "storyboard") renderStoryboard();
  if (viewName === "providers") loadJobs();
  if (viewName === "export") loadExportPlan();
}

function renderStylesSelect() {
  const select = document.getElementById("proj-style");
  const current = select.value;
  select.innerHTML = state.styles
    .map((s) => {
      const label = state.lang === "ar" ? s.name_ar : s.name_en;
      return `<option value="${esc(s.id)}">${esc(label)}</option>`;
    })
    .join("");
  if (current) select.value = current;
}

function renderVoicesSelect() {
  const optionsHtml = Object.entries(state.voices)
    .map(([id, v]) => {
      const label = state.lang === "ar" ? v.label_ar : v.label_en;
      return `<option value="${esc(id)}">${esc(label)}</option>`;
    })
    .join("");
  ["char-voice", "sb-voice-profile"].forEach((elId) => {
    const select = document.getElementById(elId);
    if (!select) return;
    const current = select.value;
    select.innerHTML = optionsHtml;
    if (current) select.value = current;
  });
}

async function updateDurationPreview() {
  const sec = Number(document.getElementById("proj-duration").value) || 60;
  const preview = document.getElementById("duration-preview-text");
  try {
    const plan = await api(`/api/duration-plan?target_seconds=${Math.max(5, sec)}&clip_seconds=5`);
    preview.textContent = `→ ${plan.scene_count} scenes (${fmtSec(plan.total_planned_sec)} exact)`;
  } catch {
    preview.textContent = "";
  }
}

async function loadInitialData() {
  try {
    const [stylesRes, voicesRes, provRes, projRes, charRes] = await Promise.all([
      api("/api/styles"),
      api("/api/voices"),
      api("/api/providers"),
      api("/api/projects"),
      api("/api/characters"),
    ]);
    state.styles = stylesRes.styles || [];
    state.voices = voicesRes.voices || {};
    state.providers = provRes.providers || [];
    state.projects = projRes.projects || [];
    state.characters = charRes.characters || [];

    renderStylesSelect();
    renderVoicesSelect();
    renderProjects();
    renderCharacters();
    renderProviders();
    updateDurationPreview();
  } catch (err) {
    toast(err.message, "error");
  }
}

async function selectProject(projectId) {
  try {
    state.activeProject = await api(`/api/projects/${projectId}`);
    const badge = document.getElementById("active-project-badge");
    badge.textContent = state.activeProject.title;
    badge.classList.remove("hidden");
    renderProjects();
    renderStoryboard();
  } catch (err) {
    toast(err.message, "error");
  }
}

function renderProjects() {
  const list = document.getElementById("projects-list");
  if (!state.projects.length) {
    list.innerHTML = `<div class="panel empty-state"><p>No projects yet. Create your first cartoon project above.</p></div>`;
    return;
  }
  list.innerHTML = state.projects
    .map((p) => {
      const selected = state.activeProject && state.activeProject.id === p.id;
      const styleObj = state.styles.find((s) => s.id === p.style_id);
      const styleName = styleObj ? (state.lang === "ar" ? styleObj.name_ar : styleObj.name_en) : p.style_id;
      return `
        <article class="item-card ${selected ? "selected" : ""}">
          <div class="item-header">
            <div>
              <h4 class="item-title">${esc(p.title)}</h4>
              <p class="item-meta">${esc(styleName)} &bull; ${fmtSec(p.target_duration_sec)} &bull; ${esc(p.aspect_ratio)} ${esc(p.resolution)} &bull; ${p.scene_count ?? 0} scenes</p>
            </div>
            <span class="status-tag ${selected ? "teal" : ""}">${esc(p.status)}</span>
          </div>
          ${p.idea ? `<p class="muted">${esc(p.idea)}</p>` : ""}
          <div class="toolbar">
            <button type="button" class="btn btn-secondary btn-sm" data-open-proj="${esc(p.id)}">Open Storyboard</button>
            <button type="button" class="btn btn-danger btn-sm" data-del-proj="${esc(p.id)}">Delete</button>
          </div>
        </article>
      `;
    })
    .join("");

  list.querySelectorAll("[data-open-proj]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      await selectProject(btn.dataset.openProj);
      switchView("storyboard");
    })
  );
  list.querySelectorAll("[data-del-proj]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/projects/${btn.dataset.delProj}`, { method: "DELETE" });
        if (state.activeProject?.id === btn.dataset.delProj) {
          state.activeProject = null;
          document.getElementById("active-project-badge").classList.add("hidden");
        }
        const res = await api("/api/projects");
        state.projects = res.projects;
        renderProjects();
        toast("Project deleted.");
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );
}

function renderCharacterPicker() {
  const wrap = document.getElementById("sb-character-chips");
  if (!state.characters.length) {
    wrap.innerHTML = `<span class="muted">No saved characters yet. Add some in the Characters tab for cross-scene consistency.</span>`;
    return;
  }
  wrap.innerHTML = state.characters
    .map(
      (c) =>
        `<button type="button" class="chip ${state.selectedCharIds.has(c.id) ? "active" : ""}" data-pick-char="${esc(c.id)}">${esc(c.name)} (seed ${c.seed})</button>`
    )
    .join("");
  wrap.querySelectorAll("[data-pick-char]").forEach((btn) =>
    btn.addEventListener("click", () => {
      const id = btn.dataset.pickChar;
      if (state.selectedCharIds.has(id)) state.selectedCharIds.delete(id);
      else state.selectedCharIds.add(id);
      renderCharacterPicker();
    })
  );
}

function renderStoryboard() {
  const empty = document.getElementById("storyboard-empty");
  const ws = document.getElementById("storyboard-workspace");
  if (!state.activeProject) {
    empty.classList.remove("hidden");
    ws.classList.add("hidden");
    return;
  }
  empty.classList.add("hidden");
  ws.classList.remove("hidden");
  renderCharacterPicker();

  const p = state.activeProject;
  document.getElementById("sb-target-sec").textContent = fmtSec(p.target_duration_sec);
  document.getElementById("sb-actual-sec").textContent = fmtSec(p.actual_duration_sec);
  const tag = document.getElementById("sb-exact-tag");
  if (p.exact_duration_match) {
    tag.textContent = "EXACT MATCH";
    tag.className = "status-tag ok";
  } else {
    tag.textContent = p.scenes.length ? "DIFFERS" : "EMPTY";
    tag.className = "status-tag warn";
  }

  const list = document.getElementById("scenes-list");
  if (!p.scenes.length) {
    list.innerHTML = `<div class="panel empty-state"><p>Click "Generate Storyboard" to build scenes totaling exactly ${fmtSec(p.target_duration_sec)}.</p></div>`;
    return;
  }

  list.innerHTML = p.scenes
    .map(
      (s, idx) => `
      <article class="item-card" data-scene-id="${esc(s.id)}">
        <div class="item-header">
          <div>
            <h4 class="item-title">#${idx + 1} &mdash; ${esc(s.title)}</h4>
            <p class="item-meta">${s.duration_sec}s &bull; ${esc(s.camera_movement)} &bull; ${esc(s.transition)}</p>
          </div>
          <div class="toolbar">
            <button type="button" class="btn btn-ghost btn-sm" data-move="up" data-id="${esc(s.id)}" ${idx === 0 ? "disabled" : ""}>↑</button>
            <button type="button" class="btn btn-ghost btn-sm" data-move="down" data-id="${esc(s.id)}" ${idx === p.scenes.length - 1 ? "disabled" : ""}>↓</button>
            <button type="button" class="btn btn-secondary btn-sm" data-dup="${esc(s.id)}">Duplicate</button>
            <button type="button" class="btn btn-danger btn-sm" data-del-scene="${esc(s.id)}">Delete</button>
          </div>
        </div>
        <div class="form-grid">
          <div class="field">
            <label>Title</label>
            <input type="text" data-field="title" value="${esc(s.title)}" />
          </div>
          <div class="field">
            <label>Duration (sec)</label>
            <input type="number" min="1" max="120" step="1" data-field="duration_sec" value="${esc(s.duration_sec)}" />
          </div>
          <div class="field span-2">
            <label>Visual Description</label>
            <textarea rows="2" data-field="visual_description">${esc(s.visual_description)}</textarea>
          </div>
          <div class="field">
            <label>Narration</label>
            <input type="text" data-field="narration" value="${esc(s.narration)}" />
          </div>
          <div class="field">
            <label>Dialogue</label>
            <input type="text" data-field="dialogue" value="${esc(s.dialogue)}" />
          </div>
          <div class="field">
            <label>Camera Movement</label>
            <input type="text" data-field="camera_movement" value="${esc(s.camera_movement)}" />
          </div>
          <div class="field">
            <label>Sound Effects</label>
            <input type="text" data-field="sound_effects" value="${esc(s.sound_effects)}" />
          </div>
        </div>
        <div class="toolbar">
          <button type="button" class="btn btn-primary btn-sm" data-save-scene="${esc(s.id)}">Save Scene</button>
          <button type="button" class="btn btn-secondary btn-sm" data-gen-audio="${esc(s.id)}">Generate Voice</button>
        </div>
        ${
          s.audio_url
            ? `<div class="audio-box">
                 <audio controls preload="none" src="${esc(s.audio_url)}?v=${encodeURIComponent(s.updated_at || "")}"></audio>
                 ${s.subtitle_url ? `<a class="btn btn-ghost btn-sm" href="${esc(s.subtitle_url)}" download>SRT</a>` : ""}
               </div>`
            : ""
        }
        <details>
          <summary>View Consistent AI Prompt</summary>
          <div class="code-box">${esc(s.composed_prompt)}</div>
        </details>
      </article>
    `
    )
    .join("");

  list.querySelectorAll("[data-gen-audio]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const voiceProfile = document.getElementById("sb-voice-profile").value || "child_neutral";
      const ratePercent = Number(document.getElementById("sb-voice-rate").value) || 0;
      const pitchHz = Number(document.getElementById("sb-voice-pitch").value) || 0;
      btn.disabled = true;
      btn.textContent = "Generating...";
      try {
        await api(`/api/scenes/${btn.dataset.genAudio}/generate-audio`, {
          method: "POST",
          body: JSON.stringify({
            voice_profile: voiceProfile,
            rate_percent: ratePercent,
            pitch_hz: pitchHz,
            include_dialogue: true,
          }),
        });
        await selectProject(state.activeProject.id);
        toast("Voice MP3 & SRT generated!");
      } catch (err) {
        toast(err.message, "error");
        btn.disabled = false;
        btn.textContent = "Generate Voice";
      }
    })
  );

  list.querySelectorAll("[data-save-scene]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const card = btn.closest("[data-scene-id]");
      const payload = {};
      card.querySelectorAll("[data-field]").forEach((input) => {
        const key = input.dataset.field;
        payload[key] = key === "duration_sec" ? Number(input.value) : input.value;
      });
      try {
        await api(`/api/scenes/${btn.dataset.saveScene}`, {
          method: "PATCH",
          body: JSON.stringify(payload),
        });
        await selectProject(state.activeProject.id);
        toast("Scene saved.");
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );

  list.querySelectorAll("[data-dup]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/scenes/${btn.dataset.dup}/duplicate`, { method: "POST" });
        await selectProject(state.activeProject.id);
        toast("Scene duplicated.");
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );

  list.querySelectorAll("[data-del-scene]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/scenes/${btn.dataset.delScene}`, { method: "DELETE" });
        await selectProject(state.activeProject.id);
        toast("Scene deleted.");
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );

  list.querySelectorAll("[data-move]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      const ids = state.activeProject.scenes.map((s) => s.id);
      const i = ids.indexOf(btn.dataset.id);
      const swap = btn.dataset.move === "up" ? i - 1 : i + 1;
      if (swap < 0 || swap >= ids.length) return;
      [ids[i], ids[swap]] = [ids[swap], ids[i]];
      try {
        state.activeProject = await api(`/api/projects/${state.activeProject.id}/scenes/reorder`, {
          method: "POST",
          body: JSON.stringify({ scene_ids: ids }),
        });
        renderStoryboard();
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );
}

function renderCharacters() {
  const list = document.getElementById("characters-list");
  if (!state.characters.length) {
    list.innerHTML = `<div class="panel empty-state"><p>No characters saved yet.</p></div>`;
    return;
  }
  list.innerHTML = state.characters
    .map(
      (c) => `
      <article class="item-card">
        <div class="item-header">
          <div>
            <h4 class="item-title">${esc(c.name)}</h4>
            <p class="item-meta">${esc(c.species_type)} &bull; Seed ${c.seed} &bull; Voice: ${esc(c.voice_profile)}</p>
          </div>
          <button type="button" class="btn btn-danger btn-sm" data-del-char="${esc(c.id)}">Delete</button>
        </div>
        <div class="code-box">${esc(c.consistency_prompt)}</div>
      </article>
    `
    )
    .join("");
  list.querySelectorAll("[data-del-char]").forEach((btn) =>
    btn.addEventListener("click", async () => {
      try {
        await api(`/api/characters/${btn.dataset.delChar}`, { method: "DELETE" });
        state.selectedCharIds.delete(btn.dataset.delChar);
        const res = await api("/api/characters");
        state.characters = res.characters;
        renderCharacters();
        toast("Character deleted.");
      } catch (err) {
        toast(err.message, "error");
      }
    })
  );
}

function renderProviders() {
  const select = document.getElementById("queue-provider");
  const prev = select.value;
  select.innerHTML = state.providers
    .map((p) => `<option value="${esc(p.id)}">[${esc(p.capability)}] ${esc(p.name)}</option>`)
    .join("");
  if (prev) select.value = prev;

  const locLabel = {
    android_local: "Runs on Android",
    free_api: "Free API Tier",
    volunteer_gpu: "Volunteer GPUs",
    external_gpu: "External GPU Server",
  };

  document.getElementById("providers-list").innerHTML = state.providers
    .map(
      (p) => `
      <article class="item-card">
        <div class="item-header">
          <div>
            <h4 class="item-title">${esc(p.name)}</h4>
            <p class="item-meta">${esc(p.capability.toUpperCase())} &bull; ${esc(locLabel[p.run_location] || p.run_location)}</p>
          </div>
          <span class="status-tag ${p.configured ? "ok" : "warn"}">${p.configured ? "Configured" : "Not configured"}</span>
        </div>
        <p class="muted">${esc(p.free_tier_summary)}</p>
        <p class="item-meta">Limit: ${esc(p.limitations)}</p>
        <p class="item-meta">Setup: ${esc(p.setup_hint)}</p>
      </article>
    `
    )
    .join("");
}

async function loadJobs() {
  try {
    const res = await api("/api/jobs");
    const list = document.getElementById("jobs-list");
    if (!res.jobs.length) {
      list.innerHTML = `<div class="panel empty-state"><p>No generation jobs queued yet.</p></div>`;
      return;
    }
    list.innerHTML = res.jobs
      .map(
        (j) => `
        <article class="item-card">
          <div class="item-header">
            <div>
              <h4 class="item-title">${esc(j.scene_title || j.scene_id)} &mdash; ${esc(j.provider_id)}</h4>
              <p class="item-meta">${esc(j.job_type)} &bull; Attempts: ${j.attempts}/${j.max_attempts}</p>
            </div>
            <span class="status-tag ${j.status === "queued" ? "teal" : j.status === "completed" ? "ok" : "warn"}">${esc(j.status)}</span>
          </div>
          <p class="muted">${esc(j.message)}</p>
          ${j.status !== "completed" ? `<div class="toolbar"><button type="button" class="btn btn-secondary btn-sm" data-retry-job="${esc(j.id)}">Retry</button></div>` : ""}
        </article>
      `
      )
      .join("");
    list.querySelectorAll("[data-retry-job]").forEach((btn) =>
      btn.addEventListener("click", async () => {
        try {
          await api(`/api/jobs/${btn.dataset.retryJob}/retry`, { method: "POST" });
          loadJobs();
        } catch (err) {
          toast(err.message, "error");
        }
      })
    );
  } catch (err) {
    toast(err.message, "error");
  }
}

async function loadExportPlan() {
  const wrap = document.getElementById("export-content");
  if (!state.activeProject) {
    wrap.className = "panel empty-state";
    wrap.innerHTML = `<p>${esc(I18N[state.lang].selectProjectFirst)}</p>`;
    return;
  }
  try {
    const plan = await api(`/api/projects/${state.activeProject.id}/export-plan`);
    wrap.className = "panel";
    wrap.innerHTML = `
      <div class="item-header">
        <div>
          <h3 class="item-title">${esc(state.activeProject.title)} — ${plan.width}×${plan.height} @ ${plan.fps}fps</h3>
          <p class="muted">${esc(plan.status_message)}</p>
        </div>
        <span class="status-tag ${plan.exact_duration_match ? "ok" : "warn"}">${plan.planned_duration_sec}s / ${plan.target_duration_sec}s</span>
      </div>
      <div class="item-meta" style="margin: 12px 0;">
        FFmpeg: <strong>${plan.ffmpeg.installed ? esc(plan.ffmpeg.path) : "Not installed"}</strong>
        ${!plan.ffmpeg.installed ? ` (${esc(plan.ffmpeg.install_hint)})` : ""}
      </div>
      <div class="table-wrap">
        <table class="data-table">
          <thead>
            <tr>
              <th>#</th><th>Scene</th><th>Duration</th><th>Chunks (≤5s)</th><th>Camera</th><th>Assets</th>
            </tr>
          </thead>
          <tbody>
            ${plan.segments
              .map(
                (seg, i) => `
                <tr>
                  <td>${i + 1}</td>
                  <td>${esc(seg.title)}</td>
                  <td>${seg.duration_sec}s</td>
                  <td>${seg.model_chunks_needed} × ${seg.chunk_duration_sec}s</td>
                  <td>${esc(seg.camera_movement)}</td>
                  <td>${seg.has_visual ? "Ready" : "Pending"}</td>
                </tr>`
              )
              .join("")}
          </tbody>
        </table>
      </div>
    `;
  } catch (err) {
    toast(err.message, "error");
  }
}

// Event bindings
document.querySelectorAll(".nav-btn").forEach((btn) =>
  btn.addEventListener("click", () => switchView(btn.dataset.view))
);

document.getElementById("lang-toggle").addEventListener("click", () => {
  state.lang = state.lang === "en" ? "ar" : "en";
  applyLanguage();
});

document.querySelectorAll("#duration-chips .chip").forEach((chip) =>
  chip.addEventListener("click", () => {
    document.querySelectorAll("#duration-chips .chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    document.getElementById("proj-duration").value = chip.dataset.sec;
    updateDurationPreview();
  })
);

document.getElementById("proj-duration").addEventListener("input", updateDurationPreview);

document.getElementById("project-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    title: document.getElementById("proj-title").value.trim(),
    idea: document.getElementById("proj-idea").value.trim(),
    style_id: document.getElementById("proj-style").value,
    language: document.getElementById("proj-language").value,
    target_duration_sec: Number(document.getElementById("proj-duration").value),
    aspect_ratio: document.getElementById("proj-aspect").value,
    resolution: document.getElementById("proj-resolution").value,
    custom_style_prompt: document.getElementById("proj-custom-style").value.trim(),
  };
  try {
    const created = await api("/api/projects", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const listRes = await api("/api/projects");
    state.projects = listRes.projects;
    await selectProject(created.id);
    e.target.reset();
    document.getElementById("proj-duration").value = 60;
    updateDurationPreview();
    toast("Project created.");
    switchView("storyboard");
  } catch (err) {
    toast(err.message, "error");
  }
});

document.getElementById("btn-gen-storyboard").addEventListener("click", async () => {
  if (!state.activeProject) return;
  const btn = document.getElementById("btn-gen-storyboard");
  const storyProvider = document.getElementById("sb-story-provider").value || "auto";
  btn.disabled = true;
  try {
    const res = await api(`/api/projects/${state.activeProject.id}/generate-storyboard`, {
      method: "POST",
      body: JSON.stringify({
        character_ids: Array.from(state.selectedCharIds),
        preferred_clip_sec: 5,
        replace_existing: true,
        story_provider: storyProvider,
      }),
    });
    state.activeProject = res.project;
    renderStoryboard();
    const banner = document.getElementById("sb-mode-banner");
    if (res.fallback_reason) {
      banner.textContent = `Mode: ${res.provider_used} — ${res.fallback_reason}`;
      banner.className = "panel notice-banner warn";
    } else {
      banner.textContent = `Generated with engine: ${res.provider_used} (${res.plan.total_planned_sec}s exact).`;
      banner.className = "panel notice-banner";
    }
    const listRes = await api("/api/projects");
    state.projects = listRes.projects;
    renderProjects();
    toast(`Generated ${res.plan.scene_count} scenes (${res.plan.total_planned_sec}s exact).`);
  } catch (err) {
    toast(err.message, "error");
  } finally {
    btn.disabled = false;
  }
});

document.getElementById("btn-gen-all-audio").addEventListener("click", async () => {
  if (!state.activeProject || !state.activeProject.scenes.length) {
    toast("Generate scenes first.", "error");
    return;
  }
  const btn = document.getElementById("btn-gen-all-audio");
  const voiceProfile = document.getElementById("sb-voice-profile").value || "child_neutral";
  const ratePercent = Number(document.getElementById("sb-voice-rate").value) || 0;
  const pitchHz = Number(document.getElementById("sb-voice-pitch").value) || 0;
  btn.disabled = true;
  btn.textContent = "Generating...";
  try {
    const res = await api(`/api/projects/${state.activeProject.id}/generate-all-audio`, {
      method: "POST",
      body: JSON.stringify({
        voice_profile: voiceProfile,
        rate_percent: ratePercent,
        pitch_hz: pitchHz,
        include_dialogue: true,
      }),
    });
    state.activeProject = res.project;
    renderStoryboard();
    const msg = res.error_count
      ? `Generated ${res.generated_count} voice(s), ${res.error_count} failed.`
      : `Generated all ${res.generated_count} voice clip(s)!`;
    toast(msg, res.error_count ? "error" : "ok");
  } catch (err) {
    toast(err.message, "error");
  } finally {
    btn.disabled = false;
    btn.textContent = I18N[state.lang].btnGenAllVoices;
  }
});

document.getElementById("btn-add-scene").addEventListener("click", async () => {
  if (!state.activeProject) return;
  try {
    await api(`/api/projects/${state.activeProject.id}/scenes`, {
      method: "POST",
      body: JSON.stringify({
        title: `Custom Scene ${state.activeProject.scenes.length + 1}`,
        duration_sec: 5,
        character_ids: Array.from(state.selectedCharIds),
      }),
    });
    await selectProject(state.activeProject.id);
    toast("Custom scene added.");
  } catch (err) {
    toast(err.message, "error");
  }
});

document.getElementById("character-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const payload = {
    name: document.getElementById("char-name").value.trim(),
    species_type: document.getElementById("char-species").value.trim(),
    body_proportions: document.getElementById("char-proportions").value.trim(),
    facial_features: document.getElementById("char-face").value.trim(),
    hairstyle: document.getElementById("char-hair").value.trim(),
    clothing: document.getElementById("char-clothing").value.trim(),
    color_palette: document.getElementById("char-palette").value.trim(),
    voice_profile: document.getElementById("char-voice").value,
    default_expression: document.getElementById("char-expression").value.trim(),
    seed: Number(document.getElementById("char-seed").value) || 1042,
  };
  try {
    await api("/api/characters", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    const res = await api("/api/characters");
    state.characters = res.characters;
    renderCharacters();
    e.target.reset();
    toast("Character saved to library.");
  } catch (err) {
    toast(err.message, "error");
  }
});

document.getElementById("btn-enqueue-jobs").addEventListener("click", async () => {
  if (!state.activeProject) {
    toast("Select or create a project first.", "error");
    return;
  }
  const providerId = document.getElementById("queue-provider").value;
  const prov = state.providers.find((p) => p.id === providerId);
  try {
    const res = await api(`/api/projects/${state.activeProject.id}/queue-generation`, {
      method: "POST",
      body: JSON.stringify({
        job_type: prov ? prov.capability : "image",
        provider_id: providerId,
      }),
    });
    loadJobs();
    toast(`Created ${res.queued_count} queue job(s).`);
  } catch (err) {
    toast(err.message, "error");
  }
});

if ("serviceWorker" in navigator) {
  navigator.serviceWorker.register("/sw.js").catch(() => {});
}

applyLanguage();
loadInitialData();
