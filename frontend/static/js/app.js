const FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"];
let currentLang = localStorage.getItem("agrifed_lang") || "en";
let currentBundle = null;
let lastPrediction = null;
let lastDashboardData = null;
let shapChart = null;
let flAccChart = null;
let flLossChart = null;

let availableVoices = [];
let voiceSessionActive = false;
let activeRecognition = null;

function setText(id, text) {
  const el = document.getElementById(id);
  if (el && text !== undefined && text !== null) el.textContent = text;
}

function getLocalizedNodeName(clientIdOrName) {
  if (!currentBundle?.regional_nodes) return clientIdOrName;
  const byId = currentBundle.regional_nodes.find((n) => n.client_id === clientIdOrName);
  if (byId) return byId.region_name;
  const byEng = currentBundle.regional_nodes.find((n) => n.english_name === clientIdOrName);
  if (byEng) return byEng.region_name;
  return clientIdOrName;
}

async function loadTranslations(lang) {
  stopAllVoice();
  currentLang = lang;
  localStorage.setItem("agrifed_lang", lang);

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.lang === lang);
  });

  try {
    const res = await fetch(`/api/translations/${lang}`);
    currentBundle = await res.json();
    const ui = currentBundle.ui;

    // Shared navbar
    setText("ui-app-title", ui.app_title);
    setText("ui-app-subtitle", ui.app_subtitle);
    setText("ui-nav-recommend", ui.nav_recommend);
    setText("ui-nav-dashboard", ui.nav_dashboard);

    // Advisor page labels
    setText("ui-privacy-badge", ui.privacy_badge);
    setText("ui-form-heading", ui.form_heading);
    setText("ui-region-label", ui.region_label);
    setText("ui-local-node-tag", ui.local_node_tag);
    setText("ui-preset-label", ui.preset_label);
    setText("ui-privacy-mode-label", ui.privacy_mode_label);
    setText("ui-predict-btn", ui.predict_btn);
    setText("ui-voice-input-btn", ui.voice_input_btn);
    setText("ui-voice-guide-btn", ui.voice_guide_btn);
    setText("ui-voice-stop-btn", ui.voice_stop_btn);
    setText("ui-listen-btn", ui.listen_btn);
    setText("ui-stop-btn", ui.stop_btn);
    setText("ui-empty-title", ui.empty_title);
    setText("ui-empty-desc", ui.empty_desc);
    setText("ui-recommended-label", ui.recommended_label);
    setText("ui-confidence-label", ui.confidence_label);
    setText("ui-why-heading", ui.why_heading);
    setText("ui-tips-heading", ui.tips_heading);
    setText("ui-alternatives-heading", ui.alternatives_heading);
    setText("ui-soil-fit-heading", ui.soil_fit_heading);
    setText("ui-th-param", ui.th_param);
    setText("ui-th-your-val", ui.th_your_val);
    setText("ui-th-ideal", ui.th_ideal);
    setText("ui-th-shap", ui.th_shap);
    setText("ui-th-status", ui.th_status);
    setText("ui-history-heading", ui.history_heading);
    setText("ui-refresh-btn", ui.refresh_btn);
    setText("ui-th-hub", ui.th_hub);
    setText("ui-th-crop", ui.th_crop);
    setText("ui-th-conf", ui.th_conf);
    setText("ui-th-climate", ui.th_climate);
    setText("ui-th-lang", ui.th_lang);

    // Dashboard page labels
    setText("ui-dash-privacy", ui.dash_privacy);
    setText("ui-dash-dp-label", ui.dash_dp_label);
    setText("ui-dash-run-round", ui.dash_run_round);
    setText("ui-kpi-fl-acc", ui.kpi_fl_acc);
    setText("ui-kpi-cent-acc", ui.kpi_cent_acc);
    setText("ui-kpi-rounds", ui.kpi_rounds);
    setText("ui-kpi-nodes", ui.kpi_nodes);
    setText("ui-kpi-preds", ui.kpi_preds);
    setText("ui-kpi-raw-zero", ui.kpi_raw_zero);
    setText("ui-chart-acc-title", ui.chart_acc_title);
    setText("ui-chart-loss-title", ui.chart_loss_title);
    setText("ui-nodes-card-title", ui.nodes_card_title);
    setText("ui-th-node-id", ui.th_node_id);
    setText("ui-th-local-samples", ui.th_local_samples);
    setText("ui-th-unique-crops", ui.th_unique_crops);
    setText("ui-th-data-privacy", ui.th_data_privacy);
    setText("ui-contrib-card-title", ui.contrib_card_title);
    setText("ui-contrib-desc", ui.contrib_desc);
    setText("ui-contrib-node-lbl", ui.contrib_node_lbl);
    setText("ui-contrib-crop-lbl", ui.contrib_crop_lbl);
    setText("ui-contrib-submit-btn", ui.contrib_submit_btn);
    setText("ui-audit-card-title", ui.audit_card_title);
    setText("ui-th-timestamp", ui.th_timestamp);
    setText("ui-th-audit-node", ui.th_node_id);
    setText("ui-th-audit-hub", ui.th_hub);
    setText("ui-th-crop-label", ui.th_crop_label);
    setText("ui-th-storage-policy", ui.th_storage_policy);

    FEATURES.forEach((f) => {
      setText(`lbl-${f}`, currentBundle.features[f]);
      setText(`c-lbl-${f}`, currentBundle.features[f]);
    });

    populateNodeSelects(currentBundle.regional_nodes || []);
    renderPresets(currentBundle.presets || []);
    populateCropSelect(currentBundle.crops || {});
    updateVoiceInfo();

    // Re-localize active advisor state without writing duplicate DB rows
    if (document.getElementById("advisor-page")) {
      refreshAdvisorBanner();
      loadHistory();
      if (lastPrediction) {
        runPrediction(true);
      }
    }

    // Re-localize dashboard KPIs, tables, and charts immediately
    if (document.getElementById("dashboard-page") && lastDashboardData) {
      renderDashboard(lastDashboardData);
    }
  } catch (err) {
    console.error("Failed to load translations:", err);
  }
}

async function refreshAdvisorBanner() {
  const el = document.getElementById("ui-banner-metrics");
  if (!el || !currentBundle) return;
  try {
    const res = await fetch("/api/fl-metrics");
    const m = await res.json();
    const acc = (m.final_federated.test_accuracy * 100).toFixed(2);
    el.textContent = currentBundle.ui.banner_metrics_fmt
      .replace("{acc}", acc)
      .replace("{nodes}", m.num_clients);
  } catch (_) {}
}

function populateNodeSelects(nodes) {
  const advisorSel = document.getElementById("region-node");
  if (advisorSel) {
    const prev = advisorSel.value;
    advisorSel.innerHTML = "";
    nodes.forEach((n) => {
      const opt = document.createElement("option");
      opt.value = n.english_name;
      opt.textContent = n.region_name;
      advisorSel.appendChild(opt);
    });
    if (prev) advisorSel.value = prev;
  }

  const dashSel = document.getElementById("c-node");
  if (dashSel) {
    const prev = dashSel.value;
    dashSel.innerHTML = "";
    nodes.forEach((n) => {
      const opt = document.createElement("option");
      opt.value = n.client_id;
      opt.textContent = n.region_name;
      dashSel.appendChild(opt);
    });
    if (prev) dashSel.value = prev;
  }
}

function renderPresets(presets) {
  const container = document.getElementById("preset-chips");
  if (!container) return;
  container.innerHTML = "";
  presets.forEach((p) => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "preset-btn";
    btn.textContent = p.name;
    btn.addEventListener("click", () => {
      FEATURES.forEach((f) => {
        const numEl = document.getElementById(`input-${f}`);
        const rngEl = document.getElementById(`range-${f}`);
        if (numEl) numEl.value = p.values[f];
        if (rngEl) rngEl.value = p.values[f];
      });
      runPrediction(false);
    });
    container.appendChild(btn);
  });
}

function populateCropSelect(cropsMap) {
  const select = document.getElementById("c-label");
  if (!select) return;
  const prev = select.value;
  select.innerHTML = "";
  Object.keys(cropsMap)
    .sort()
    .forEach((key) => {
      const opt = document.createElement("option");
      opt.value = key;
      opt.textContent = `${cropsMap[key]} (${key})`;
      select.appendChild(opt);
    });
  if (prev) select.value = prev;
}

function wireSliders() {
  FEATURES.forEach((f) => {
    const rangeEl = document.getElementById(`range-${f}`);
    const numEl = document.getElementById(`input-${f}`);
    if (!rangeEl || !numEl) return;

    rangeEl.addEventListener("input", () => {
      numEl.value = rangeEl.value;
    });
    numEl.addEventListener("input", () => {
      const v = parseFloat(numEl.value);
      if (!Number.isNaN(v)) {
        rangeEl.value = Math.min(Math.max(v, parseFloat(rangeEl.min)), parseFloat(rangeEl.max));
      }
    });
  });
}

async function runPrediction(silentRelocalize = false) {
  const errBox = document.getElementById("form-error");
  const btn = document.getElementById("predict-btn");
  if (errBox) {
    errBox.className = "status-banner";
    errBox.textContent = "";
  }

  const privacyMode = Boolean(document.getElementById("privacy-mode-toggle")?.checked);
  const payload = {
    language: currentLang,
    region_node: document.getElementById("region-node")?.value || "Karimnagar Agri-Hub",
    save_history: !silentRelocalize,
    privacy_mode: privacyMode,
  };
  FEATURES.forEach((f) => {
    payload[f] = parseFloat(document.getElementById(`input-${f}`).value);
  });

  if (btn && !silentRelocalize) btn.disabled = true;

  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      throw new Error(data.error || "Prediction failed.");
    }
    lastPrediction = data;
    renderPrediction(data);
    if (!silentRelocalize && data.stored_in_history) {
      loadHistory();
    }
  } catch (err) {
    if (errBox) {
      errBox.className = "status-banner error";
      errBox.textContent = err.message;
    }
  } finally {
    if (btn) btn.disabled = false;
  }
}

function renderPrediction(data) {
  document.getElementById("result-empty").style.display = "none";
  document.getElementById("result-content").style.display = "block";

  const oodBox = document.getElementById("ood-warning-box");
  if (oodBox) {
    if (data.ood_warning && data.ood_message) {
      oodBox.textContent = `⚠️ ${data.ood_message}`;
      oodBox.style.display = "block";
    } else {
      oodBox.style.display = "none";
    }
  }

  const ambBox = document.getElementById("ambiguity-warning-box");
  if (ambBox) {
    if (data.ambiguity_warning && data.ambiguity_message) {
      ambBox.textContent = `ℹ️ ${data.ambiguity_message}`;
      ambBox.style.display = "block";
    } else {
      ambBox.style.display = "none";
    }
  }

  const ui = currentBundle?.ui || {};
  setText("res-crop-name", data.recommended_crop_name);
  setText("res-confidence", `${data.confidence}%`);

  const recInfo = data.record_id
    ? `${ui.record_label || "Record"} #${data.record_id}`
    : data.privacy_mode
      ? `🛡️ ${ui.privacy_not_stored || "Strict Privacy Mode — Not saved centrally"}`
      : "";
  setText("res-meta", `${data.xai_method} • ${data.inference_ms} ms${recInfo ? " • " + recInfo : ""}`);

  const altWrap = document.getElementById("res-alternatives");
  altWrap.innerHTML = "";
  data.top_predictions.forEach((p, idx) => {
    const chip = document.createElement("div");
    chip.className = "alt-chip";
    chip.innerHTML = `#${idx + 1} <strong>${p.crop_name}</strong> (${p.confidence}%)`;
    altWrap.appendChild(chip);
  });

  const reasonUl = document.getElementById("res-reasons");
  reasonUl.innerHTML = "";
  data.key_reasons.forEach((r) => {
    const li = document.createElement("li");
    li.textContent = r;
    reasonUl.appendChild(li);
  });

  const tipUl = document.getElementById("res-tips");
  tipUl.innerHTML = "";
  data.actionable_tips.forEach((t) => {
    const li = document.createElement("li");
    li.textContent = t.tip;
    tipUl.appendChild(li);
  });

  const tbody = document.getElementById("res-contrib-table");
  tbody.innerHTML = "";
  data.feature_contributions.forEach((c) => {
    const tr = document.createElement("tr");
    const sign = c.shap_value >= 0 ? "+" : "";
    tr.innerHTML = `
      <td><strong>${c.localized_label}</strong></td>
      <td>${c.value} ${c.unit}</td>
      <td>${c.ideal_range.p25} – ${c.ideal_range.p75} ${c.unit}</td>
      <td style="color:${c.shap_value >= 0 ? "#166534" : "#b91c1c"}; font-weight:700;">
        ${sign}${c.shap_value.toFixed(4)} (${c.impact_pct}%)
      </td>
      <td><span class="badge badge-${c.range_status}">${c.localized_status}</span></td>
    `;
    tbody.appendChild(tr);
  });

  renderShapChart(data.feature_contributions);
}

function renderShapChart(contributions) {
  const canvas = document.getElementById("shap-chart");
  if (!canvas || typeof Chart === "undefined") return;
  if (shapChart) shapChart.destroy();

  const ui = currentBundle?.ui || {};
  const labels = contributions.map((c) => c.localized_label);
  const values = contributions.map((c) => c.shap_value);
  const colors = values.map((v) => (v >= 0 ? "rgba(22, 163, 74, 0.85)" : "rgba(220, 38, 38, 0.8)"));

  shapChart = new Chart(canvas.getContext("2d"), {
    type: "bar",
    data: {
      labels,
      datasets: [
        {
          label: ui.shap_legend || "SHAP Contribution",
          data: values,
          backgroundColor: colors,
          borderRadius: 6,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: true, position: "bottom" } },
      scales: {
        x: {
          title: { display: true, text: ui.shap_xaxis || "SHAP Impact on Probability" },
          grid: { color: "#e5ece7" },
        },
        y: { grid: { display: false } },
      },
    },
  });
}

/* Browser Voice Assistant (Guided Interview + Per-Field Mic + Multilingual Number Parsing) */
function refreshVoices() {
  if (!("speechSynthesis" in window)) return;
  availableVoices = window.speechSynthesis.getVoices() || [];
  updateVoiceInfo();
}

function pickBestVoice(targetLocale) {
  if (!availableVoices.length && "speechSynthesis" in window) {
    availableVoices = window.speechSynthesis.getVoices() || [];
  }
  const loc = (targetLocale || "en-IN").toLowerCase();
  const prefix = loc.split("-")[0];

  const exactNatural = availableVoices.find(
    (v) => v.lang.toLowerCase() === loc && /natural|online|google/i.test(v.name)
  );
  if (exactNatural) return exactNatural;

  const exact = availableVoices.find((v) => v.lang.toLowerCase() === loc);
  if (exact) return exact;

  const prefixNatural = availableVoices.find(
    (v) => v.lang.toLowerCase().startsWith(prefix) && /natural|online|google/i.test(v.name)
  );
  if (prefixNatural) return prefixNatural;

  return availableVoices.find((v) => v.lang.toLowerCase().startsWith(prefix)) || null;
}

function updateVoiceInfo() {
  const infoEl = document.getElementById("voice-engine-info");
  if (!infoEl || !currentBundle) return;
  const locale = currentBundle.ui?.speech_locale || "en-IN";
  const voice = pickBestVoice(locale);
  infoEl.textContent = voice
    ? `Active Voice (${locale}): ${voice.name}`
    : `Active Voice (${locale}): Browser default voice (Microsoft Edge recommended for Telugu/Hindi neural voices)`;
}

function setVoiceStatus(msg, visible = true) {
  const el = document.getElementById("voice-status");
  if (!el) return;
  el.textContent = msg;
  el.classList.toggle("active", visible && Boolean(msg));
}

function highlightField(featureName) {
  FEATURES.forEach((f) => {
    const grp = document.getElementById(`group-${f}`);
    if (grp) grp.classList.toggle("field-active", f === featureName);
  });
}

function toggleStopButton(show) {
  const stopBtn = document.getElementById("voice-stop-btn");
  if (stopBtn) stopBtn.style.display = show ? "inline-flex" : "none";
}

function stopAllVoice() {
  voiceSessionActive = false;
  if (activeRecognition) {
    try { activeRecognition.abort(); } catch (_) {}
    activeRecognition = null;
  }
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
  }
  highlightField(null);
  toggleStopButton(false);
}

function speakAsync(text, locale) {
  return new Promise((resolve) => {
    if (!("speechSynthesis" in window) || !text) {
      resolve();
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    const targetLocale = locale || currentBundle?.ui?.speech_locale || "en-IN";
    utter.lang = targetLocale;
    utter.rate = 0.96;

    const voice = pickBestVoice(targetLocale);
    if (voice) utter.voice = voice;

    let done = false;
    const finish = () => {
      if (!done) {
        done = true;
        setTimeout(resolve, 250);
      }
    };
    utter.onend = finish;
    utter.onerror = finish;
    window.speechSynthesis.speak(utter);
  });
}

function listenOnceAsync(locale) {
  return new Promise((resolve) => {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      resolve({ error: "unsupported" });
      return;
    }
    const recognition = new SpeechRecognition();
    activeRecognition = recognition;
    recognition.lang = locale || currentBundle?.ui?.speech_locale || "en-IN";
    recognition.interimResults = false;
    recognition.maxAlternatives = 3;

    let settled = false;
    const finish = (payload) => {
      if (!settled) {
        settled = true;
        activeRecognition = null;
        resolve(payload);
      }
    };

    recognition.onresult = (event) => {
      const transcripts = [];
      for (let i = 0; i < event.results[0].length; i++) {
        transcripts.push(event.results[0][i].transcript);
      }
      finish({ transcript: transcripts[0], alternatives: transcripts });
    };
    recognition.onerror = (event) => finish({ error: event.error });
    recognition.onend = () => finish({ error: "no-speech" });

    try {
      recognition.start();
    } catch (_) {
      finish({ error: "start-failed" });
    }
  });
}

function normalizeRegionalDigits(text) {
  const devanagari = "०१२३४५६७८९";
  const telugu = "౦౧౨౩౪౫౬౭౮౯";
  return text
    .replace(/[०-९]/g, (ch) => String(devanagari.indexOf(ch)))
    .replace(/[౦-౯]/g, (ch) => String(telugu.indexOf(ch)));
}

const SPOKEN_NUM_MAP = {
  zero: 0, one: 1, two: 2, three: 3, four: 4, five: 5, six: 6, seven: 7, eight: 8, nine: 9,
  ten: 10, eleven: 11, twelve: 12, thirteen: 13, fourteen: 14, fifteen: 15, sixteen: 16,
  seventeen: 17, eighteen: 18, nineteen: 19, twenty: 20, thirty: 30, forty: 40, fifty: 50,
  sixty: 60, seventy: 70, eighty: 80, ninety: 90, hundred: 100,
  // Common Telugu spoken numbers
  "సున్నా": 0, "ఒకటి": 1, "రెండు": 2, "మూడు": 3, "నాలుగు": 4, "ఐదు": 5, "ఆరు": 6, "ఏడు": 7, "ఎనిమిది": 8, "తొమ్మిది": 9,
  "పది": 10, "ఇరవై": 20, "ముప్పై": 30, "నలభై": 40, "యాభై": 50, "అరవై": 60, "డెబ్బై": 70, "ఎనభై": 80, "తొంభై": 90, "వంద": 100,
  // Common Hindi spoken numbers
  "शून्य": 0, "एक": 1, "दो": 2, "तीन": 3, "चार": 4, "पांच": 5, "छह": 6, "सात": 7, "आठ": 8, "नौ": 9,
  "दस": 10, "बीस": 20, "तीस": 30, "चालीस": 40, "पचास": 50, "साठ": 60, "सत्तर": 70, "अस्सी": 80, "नब्बे": 90, "सौ": 100,
};

function parseSpokenNumber(transcript) {
  if (!transcript) return null;
  let cleaned = normalizeRegionalDigits(transcript)
    .toLowerCase()
    .replace(/,/g, "")
    .replace(/\b(point|dot)\b|పాయింట్|पॉइंट|दशमलव/g, " . ");

  // Fast path: direct digits already recognized (e.g. "90", "6 . 5" -> "6.5")
  const compactDigits = cleaned.replace(/\s*\.\s*/g, ".");
  const direct = compactDigits.match(/\d+(\.\d+)?/);
  if (direct) return parseFloat(direct[0]);

  // Word-based fallback (e.g., "six point five", "ninety", "తొంభై", "नब्बे")
  const tokens = cleaned.split(/\s+/).filter(Boolean);
  let beforeDot = [];
  let afterDot = [];
  let seenDot = false;
  for (const tok of tokens) {
    if (tok === ".") {
      seenDot = true;
      continue;
    }
    if (Object.prototype.hasOwnProperty.call(SPOKEN_NUM_MAP, tok)) {
      (seenDot ? afterDot : beforeDot).push(SPOKEN_NUM_MAP[tok]);
    }
  }
  if (!beforeDot.length) return null;

  let total = 0;
  for (const n of beforeDot) {
    if (n === 100) total = (total || 1) * 100;
    else total += n;
  }
  if (afterDot.length) {
    return parseFloat(`${total}.${afterDot.join("")}`);
  }
  return total;
}

function isCommand(transcript, words) {
  const t = (transcript || "").toLowerCase();
  return words.some((w) => t.includes(w));
}

function applyFieldValue(feature, val) {
  const numEl = document.getElementById(`input-${feature}`);
  const rngEl = document.getElementById(`range-${feature}`);
  if (!numEl) return val;
  const minV = parseFloat(numEl.min);
  const maxV = parseFloat(numEl.max);
  const clamped = Math.min(Math.max(val, minV), maxV);
  numEl.value = clamped;
  if (rngEl) {
    rngEl.value = Math.min(Math.max(clamped, parseFloat(rngEl.min)), parseFloat(rngEl.max));
  }
  return clamped;
}

async function playVoiceGuide() {
  stopAllVoice();
  const vp = currentBundle?.voice_prompts;
  if (!vp) return;
  toggleStopButton(true);
  setVoiceStatus("🔊 " + vp.guide);
  await speakAsync(vp.guide, currentBundle.ui.speech_locale);
  toggleStopButton(false);
  setVoiceStatus("", false);
}

async function listenSingleField(feature) {
  stopAllVoice();
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    setVoiceStatus("Voice input requires Microsoft Edge or Google Chrome.");
    return;
  }

  voiceSessionActive = true;
  toggleStopButton(true);
  highlightField(feature);

  const vp = currentBundle.voice_prompts;
  const locale = currentBundle.ui.speech_locale;
  const featLabel = currentBundle.features[feature];

  setVoiceStatus(`🔊 ${vp.single_prompt.replace("{feature}", featLabel)}`);
  await speakAsync(vp.single_prompt.replace("{feature}", featLabel), locale);
  if (!voiceSessionActive) return;

  setVoiceStatus(`🎤 ${featLabel}...`);
  const res = await listenOnceAsync(locale);
  if (!voiceSessionActive) return;

  if (res.transcript) {
    let val = null;
    for (const alt of res.alternatives || [res.transcript]) {
      val = parseSpokenNumber(alt);
      if (val !== null) break;
    }
    if (val !== null) {
      const finalVal = applyFieldValue(feature, val);
      const msg = vp.confirmed.replace("{feature}", featLabel).replace("{value}", finalVal);
      setVoiceStatus(`✅ ${msg}`);
      await speakAsync(msg, locale);
    } else {
      setVoiceStatus(`"${res.transcript}" — ${vp.retry.replace("{feature}", featLabel)}`);
    }
  } else {
    setVoiceStatus(`🎤 (${res.error})`);
  }

  highlightField(null);
  toggleStopButton(false);
  voiceSessionActive = false;
}

async function startGuidedVoiceInput() {
  stopAllVoice();
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!SpeechRecognition) {
    setVoiceStatus("Guided voice input requires Microsoft Edge or Google Chrome.");
    return;
  }

  voiceSessionActive = true;
  toggleStopButton(true);

  const vp = currentBundle.voice_prompts;
  const locale = currentBundle.ui.speech_locale;

  setVoiceStatus(`🔊 ${vp.wizard_intro}`);
  await speakAsync(vp.wizard_intro, locale);

  for (const feat of FEATURES) {
    if (!voiceSessionActive) return;

    const featLabel = currentBundle.features[feat];
    highlightField(feat);

    let accepted = false;
    for (let attempt = 0; attempt < 2 && !accepted && voiceSessionActive; attempt++) {
      const promptText =
        attempt === 0
          ? vp.questions[feat]
          : vp.retry.replace("{feature}", featLabel);

      setVoiceStatus(`🔊 ${promptText}`);
      await speakAsync(promptText, locale);
      if (!voiceSessionActive) return;

      setVoiceStatus(`🎤 ${featLabel}...`);
      const res = await listenOnceAsync(locale);
      if (!voiceSessionActive) return;

      const heard = res.transcript || "";
      if (isCommand(heard, ["stop", "cancel", "ఆపు", "रुको"])) {
        setVoiceStatus(`⏹ ${vp.cancelled}`);
        await speakAsync(vp.cancelled, locale);
        stopAllVoice();
        return;
      }

      if (isCommand(heard, ["skip", "next", "స్కిప్", "తరువాత", "स्किप", "आगे"])) {
        const skipMsg = vp.skipped.replace("{feature}", featLabel);
        setVoiceStatus(`⏭ ${skipMsg}`);
        await speakAsync(skipMsg, locale);
        accepted = true;
        break;
      }

      let val = null;
      for (const alt of res.alternatives || [heard]) {
        val = parseSpokenNumber(alt);
        if (val !== null) break;
      }

      if (val !== null) {
        const finalVal = applyFieldValue(feat, val);
        const okMsg = vp.confirmed.replace("{feature}", featLabel).replace("{value}", finalVal);
        setVoiceStatus(`✅ ${okMsg}`);
        await speakAsync(okMsg, locale);
        accepted = true;
      }
    }
  }

  if (!voiceSessionActive) return;

  highlightField(null);
  setVoiceStatus(`🌾 ${vp.completing}`);
  await speakAsync(vp.completing, locale);
  toggleStopButton(false);
  voiceSessionActive = false;

  await runPrediction(false);
  if (lastPrediction) {
    speakAdvice();
  }
}

function speakAdvice() {
  if (!lastPrediction || !("speechSynthesis" in window)) {
    alert("Speech synthesis is not supported in this browser.");
    return;
  }
  stopAllVoice();
  speakAsync(lastPrediction.voice_script, lastPrediction.speech_locale || "en-IN");
}

async function loadHistory() {
  const tbody = document.getElementById("history-tbody");
  if (!tbody) return;
  try {
    const res = await fetch("/api/history?limit=15");
    const data = await res.json();
    if (!data.items.length) {
      const emptyMsg = currentBundle?.ui?.history_empty || "No recommendations yet.";
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:#6b7280;">${emptyMsg}</td></tr>`;
      return;
    }
    tbody.innerHTML = data.items
      .map((item) => {
        const inp = item.inputs;
        const cropLabel = currentBundle?.crops?.[item.recommended_crop] || item.recommended_crop;
        const hubLabel = getLocalizedNodeName(item.region_node);
        return `
          <tr>
            <td>#${item.id}</td>
            <td>${hubLabel}</td>
            <td><strong>${cropLabel}</strong></td>
            <td><span class="badge badge-optimal">${item.confidence}%</span></td>
            <td>${inp.N} / ${inp.P} / ${inp.K}</td>
            <td>${inp.temperature}°C • ${inp.humidity}% • pH ${inp.ph} • ${inp.rainfall}mm</td>
            <td>${item.language.toUpperCase()}</td>
          </tr>
        `;
      })
      .join("");
  } catch (err) {
    console.error("History fetch failed:", err);
  }
}

/* Dashboard Page Logic (Fully Localized) */
async function loadDashboard() {
  try {
    const res = await fetch("/api/fl-metrics");
    lastDashboardData = await res.json();
    renderDashboard(lastDashboardData);
  } catch (err) {
    console.error("Dashboard load error:", err);
  }
}

function renderDashboard(data) {
  const ui = currentBundle?.ui || {};

  setText("kpi-fl-acc", `${(data.final_federated.test_accuracy * 100).toFixed(2)}%`);
  setText("kpi-fl-f1", `${ui.kpi_macro_f1 || "Macro-F1"}: ${(data.final_federated.test_macro_f1 * 100).toFixed(2)}%`);
  setText("kpi-cent-acc", `${(data.centralized_baseline.accuracy * 100).toFixed(2)}%`);
  setText("kpi-cent-loss", `${ui.kpi_test_loss || "Test Loss"}: ${data.centralized_baseline.loss}`);
  setText("kpi-rounds", data.num_rounds);
  setText("kpi-strategy", data.strategy);
  setText("kpi-nodes", data.num_clients);
  setText("kpi-preds", data.total_predictions_served);
  setText("kpi-contribs", `${ui.kpi_local_contribs || "Local Contributions"}: ${data.local_contributions_count}`);

  const nodesTbody = document.getElementById("nodes-tbody");
  if (nodesTbody) {
    const privBadge = ui.badge_private_only || "Private Local Only";
    nodesTbody.innerHTML = data.clients
      .map(
        (c) => `
        <tr>
          <td><code>${c.client_id}</code></td>
          <td><strong>${getLocalizedNodeName(c.client_id)}</strong></td>
          <td>${c.num_samples}</td>
          <td>${c.unique_crops} / 22</td>
          <td><span class="badge badge-private">🔒 ${privBadge}</span></td>
        </tr>`
      )
      .join("");
  }

  const auditTbody = document.getElementById("audit-tbody");
  if (auditTbody) {
    if (!data.recent_local_contributions.length) {
      auditTbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:#6b7280;">${ui.audit_empty || "No manual local contributions logged yet."}</td></tr>`;
    } else {
      const policyBadge = ui.badge_stored_local || "Stored Locally Only";
      auditTbody.innerHTML = data.recent_local_contributions
        .map(
          (a) => `
          <tr>
            <td>#${a.id}</td>
            <td>${a.created_at.replace("T", " ").slice(0, 19)}</td>
            <td><code>${a.client_id}</code></td>
            <td>${getLocalizedNodeName(a.client_id)}</td>
            <td><strong>${currentBundle?.crops?.[a.crop_label] || a.crop_label}</strong></td>
            <td><span class="badge badge-private">${policyBadge}</span></td>
          </tr>`
        )
        .join("");
    }
  }

  renderDashboardCharts(data.rounds_history, data.centralized_baseline);
}

function renderDashboardCharts(history, baseline) {
  if (typeof Chart === "undefined") return;
  const ui = currentBundle?.ui || {};
  const labels = history.map((h) => `R${h.round}`);
  const accs = history.map((h) => +(h.test_accuracy * 100).toFixed(2));
  const losses = history.map((h) => h.test_loss);
  const baseAcc = history.map(() => +(baseline.accuracy * 100).toFixed(2));
  const baseLoss = history.map(() => baseline.loss);

  const accCanvas = document.getElementById("fl-acc-chart");
  if (accCanvas) {
    if (flAccChart) flAccChart.destroy();
    flAccChart = new Chart(accCanvas.getContext("2d"), {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: ui.chart_fl_acc_lbl || "Federated Global Model (%)",
            data: accs,
            borderColor: "#166534",
            backgroundColor: "rgba(22, 101, 52, 0.12)",
            fill: true,
            tension: 0.25,
          },
          {
            label: ui.chart_cent_acc_lbl || "Centralized Baseline (%)",
            data: baseAcc,
            borderColor: "#d97706",
            borderDash: [6, 5],
            pointRadius: 0,
            fill: false,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        scales: { y: { min: 75, max: 100 } },
      },
    });
  }

  const lossCanvas = document.getElementById("fl-loss-chart");
  if (lossCanvas) {
    if (flLossChart) flLossChart.destroy();
    flLossChart = new Chart(lossCanvas.getContext("2d"), {
      type: "line",
      data: {
        labels,
        datasets: [
          {
            label: ui.chart_fl_loss_lbl || "Federated Test Loss",
            data: losses,
            borderColor: "#2563eb",
            backgroundColor: "rgba(37, 99, 235, 0.12)",
            fill: true,
            tension: 0.25,
          },
          {
            label: ui.chart_cent_loss_lbl || "Centralized Loss",
            data: baseLoss,
            borderColor: "#d97706",
            borderDash: [6, 5],
            pointRadius: 0,
            fill: false,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
      },
    });
  }
}

async function handleContribute(e) {
  e.preventDefault();
  const statusEl = document.getElementById("contrib-status");
  const payload = {
    client_id: document.getElementById("c-node").value,
    label: document.getElementById("c-label").value,
    N: parseFloat(document.getElementById("c-N").value),
    P: parseFloat(document.getElementById("c-P").value),
    K: parseFloat(document.getElementById("c-K").value),
    temperature: parseFloat(document.getElementById("c-temp").value),
    humidity: parseFloat(document.getElementById("c-hum").value),
    ph: parseFloat(document.getElementById("c-ph").value),
    rainfall: parseFloat(document.getElementById("c-rain").value),
  };

  try {
    const res = await fetch("/api/contribute", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Failed to save sample.");

    statusEl.className = "status-banner success";
    statusEl.textContent = data.message;
    loadDashboard();
  } catch (err) {
    statusEl.className = "status-banner error";
    statusEl.textContent = err.message;
  }
}

async function handleSimulateRound() {
  const btn = document.getElementById("simulate-round-btn");
  const labelSpan = document.getElementById("ui-dash-run-round");
  const banner = document.getElementById("dash-status");
  const dpNoise = parseFloat(document.getElementById("dp-noise-select")?.value || "0");
  const ui = currentBundle?.ui || {};

  btn.disabled = true;
  if (labelSpan) labelSpan.textContent = ui.dash_running_round || "Training 5 Local Nodes & Aggregating...";
  banner.className = "status-banner";

  try {
    const res = await fetch("/api/simulate-fl-round", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ dp_noise_std: dpNoise }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Simulation failed.");

    if (data.status === "rejected_by_guardrail") {
      banner.className = "status-banner error";
      banner.textContent = `🛡️ ${data.message}`;
    } else {
      banner.className = "status-banner success";
      banner.textContent = `Live FedAvg Round #${data.round} completed (σ=${data.dp_noise_std}) across ${data.clients_participated} hubs! Global Accuracy: ${(data.metrics.test_accuracy * 100).toFixed(2)}% | Loss: ${data.metrics.test_loss}`;
      loadDashboard();
    }
  } catch (err) {
    banner.className = "status-banner error";
    banner.textContent = err.message;
  } finally {
    btn.disabled = false;
    if (labelSpan) labelSpan.textContent = ui.dash_run_round || "Run Live FedAvg Round";
  }
}

/* Initialization */
document.addEventListener("DOMContentLoaded", async () => {
  refreshVoices();
  if ("speechSynthesis" in window) {
    window.speechSynthesis.onvoiceschanged = refreshVoices;
  }

  document.querySelectorAll(".lang-btn").forEach((btn) => {
    btn.addEventListener("click", () => loadTranslations(btn.dataset.lang));
  });

  await loadTranslations(currentLang);

  if (document.getElementById("advisor-page")) {
    wireSliders();
    document.getElementById("crop-form").addEventListener("submit", (e) => {
      e.preventDefault();
      runPrediction(false);
    });
    document.getElementById("voice-guide-btn").addEventListener("click", playVoiceGuide);
    document.getElementById("voice-input-btn").addEventListener("click", startGuidedVoiceInput);
    document.getElementById("voice-stop-btn").addEventListener("click", () => {
      stopAllVoice();
      setVoiceStatus("", false);
    });
    document.querySelectorAll(".mic-mini-btn").forEach((btn) => {
      btn.addEventListener("click", () => listenSingleField(btn.dataset.mic));
    });
    document.getElementById("listen-btn").addEventListener("click", speakAdvice);
    document.getElementById("stop-audio-btn").addEventListener("click", stopAllVoice);
    document.getElementById("refresh-history-btn").addEventListener("click", loadHistory);
    refreshAdvisorBanner();
    loadHistory();
  }

  if (document.getElementById("dashboard-page")) {
    loadDashboard();
    document.getElementById("contribute-form").addEventListener("submit", handleContribute);
    document.getElementById("simulate-round-btn").addEventListener("click", handleSimulateRound);
  }
});