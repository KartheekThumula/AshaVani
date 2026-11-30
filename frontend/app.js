// /* AshaVani Mobile Voice Copilot Frontend */

// const state = {
//   language: "hi-IN",
//   isListening: false,
//   isFollowupMode: false,
//   pendingAction: null,
//   currentDraft: null,
//   lastSpokenText: "",
//   lastSubtitleText: "",
//   countdownTimer: null,
//   recognition: null,
// };

// // Demo scripts for both Hindi and Telugu
// const DEMO_SCRIPTS = {
//   "hi-IN": {
//     normal: {
//       text: "Lakshmi Rao, Ward 2, paanchva mahina, weight 52 kilo, BP 118 by 76, koi sujan nahi hai, iron ki goli de di",
//       confidence: 0.95,
//     },
//     high_risk: {
//       text: "Sunita Devi, Ward 4, saatva mahina, weight 54 kilo, pairon mein sujan hai, BP 145 by 95, iron ki goli de di",
//       confidence: 0.94,
//     },
//     garbled_bp: {
//       text: "Kavita Bai, Ward 1, aathva mahina, weight 57 kilo, BP 1450 by 95, calcium tablets de di",
//       confidence: 0.91,
//     },
//     noise: {
//       text: "Sunita... ward... umm...",
//       confidence: 0.34,
//     },
//     new_patient: {
//       text: "Meena Devi, Ward 3, chhatha mahina, weight 55 kilo, BP 124 by 82, iron ki goli de di",
//       confidence: 0.93,
//     },
//     fix_bp: {
//       text: "Nahi, BP 125 by 85 hai",
//       confidence: 0.95,
//     },
//   },
//   "te-IN": {
//     normal: {
//       text: "Lakshmi Rao, Ward 2, aidava nela, weight 52 kilo, BP 118 by 76, vaapu ledu, iron tablets icchanu",
//       confidence: 0.95,
//     },
//     high_risk: {
//       text: "Sunita Devi, Ward 4, yedava nela, weight 54 kilo, kallalo vaapu undi, BP 145 by 95, iron tablets icchanu",
//       confidence: 0.94,
//     },
//     garbled_bp: {
//       text: "Kavita Bai, Ward 1, enimidava nela, weight 57 kilo, BP 1450 by 95, calcium tablets icchanu",
//       confidence: 0.91,
//     },
//     noise: {
//       text: "Sunita... ward... noise...",
//       confidence: 0.32,
//     },
//     new_patient: {
//       text: "Meena Devi, Ward 3, aarava nela, weight 55 kilo, BP 124 by 82, iron tablets icchanu",
//       confidence: 0.93,
//     },
//     fix_bp: {
//       text: "Kaadu, BP 125 by 85",
//       confidence: 0.95,
//     },
//   },
// };

// // DOM References
// const el = {
//   langHiBtn: document.getElementById("langHiBtn"),
//   langTeBtn: document.getElementById("langTeBtn"),
//   engineStatusText: document.getElementById("engineStatusText"),
//   micButton: document.getElementById("micButton"),
//   micBtnText: document.getElementById("micBtnText"),
//   micStatusLabel: document.getElementById("micStatusLabel"),
//   countdownBadge: document.getElementById("countdownBadge"),
//   countdownNum: document.getElementById("countdownNum"),
//   transcriptText: document.getElementById("transcriptText"),
//   clearBtn: document.getElementById("clearBtn"),
//   manualInputForm: document.getElementById("manualInputForm"),
//   manualInput: document.getElementById("manualInput"),
//   readbackCard: document.getElementById("readbackCard"),
//   spokenText: document.getElementById("spokenText"),
//   subtitleText: document.getElementById("subtitleText"),
//   replayTtsBtn: document.getElementById("replayTtsBtn"),
//   visitCard: document.getElementById("visitCard"),
//   riskBanner: document.getElementById("riskBanner"),
//   riskBadge: document.getElementById("riskBadge"),
//   riskTitle: document.getElementById("riskTitle"),
//   valPatientName: document.getElementById("valPatientName"),
//   valWard: document.getElementById("valWard"),
//   valMonth: document.getElementById("valMonth"),
//   valWeight: document.getElementById("valWeight"),
//   valBp: document.getElementById("valBp"),
//   valSymptoms: document.getElementById("valSymptoms"),
//   valMedicines: document.getElementById("valMedicines"),
//   fieldBp: document.getElementById("field-bp"),
//   fieldWeight: document.getElementById("field-weight"),
//   bpErrorHint: document.getElementById("bpErrorHint"),
//   riskReasonList: document.getElementById("riskReasonList"),
//   voiceReplyBtn: document.getElementById("voiceReplyBtn"),
//   confirmSaveBtn: document.getElementById("confirmSaveBtn"),
//   demoFixBtn: document.getElementById("demoFixBtn"),
//   patientsList: document.getElementById("patientsList"),
//   patientCountPill: document.getElementById("patientCountPill"),
//   alertsList: document.getElementById("alertsList"),
//   alertCountPill: document.getElementById("alertCountPill"),
//   navAlertBadge: document.getElementById("navAlertBadge"),
// };

// // Soft Web Audio API chime (no external audio files needed)
// function playChime(freq = 660, duration = 0.12) {
//   try {
//     const AudioCtx = window.AudioContext || window.webkitAudioContext;
//     if (!AudioCtx) return;
//     const ctx = new AudioCtx();
//     const osc = ctx.createOscillator();
//     const gain = ctx.createGain();
//     osc.type = "sine";
//     osc.frequency.value = freq;
//     gain.gain.setValueAtTime(0.08, ctx.currentTime);
//     gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
//     osc.connect(gain);
//     gain.connect(ctx.destination);
//     osc.start();
//     osc.stop(ctx.currentTime + duration);
//   } catch (_) {
//     // Ignore audio context autoplay errors
//   }
// }

// // Text-to-Speech in Hindi or Telugu
// function speakText(text, onEndCallback = null) {
//   state.lastSpokenText = text;
//   if (!("speechSynthesis" in window)) {
//     if (onEndCallback) onEndCallback();
//     return;
//   }

//   window.speechSynthesis.cancel();
//   const utter = new SpeechSynthesisUtterance(text);
//   utter.lang = state.language;
//   utter.rate = 0.95;

//   // Prefer matching local Indian voice if available
//   const voices = window.speechSynthesis.getVoices();
//   const matchedVoice = voices.find((v) =>
//     v.lang.toLowerCase().startsWith(state.language.slice(0, 2).toLowerCase())
//   );
//   if (matchedVoice) utter.voice = matchedVoice;

//   utter.onend = () => {
//     if (onEndCallback) onEndCallback();
//   };
//   utter.onerror = () => {
//     if (onEndCallback) onEndCallback();
//   };

//   window.speechSynthesis.speak(utter);
// }

// // Initialize Speech Recognition
// function startSpeechRecognition(isFollowup = false) {
//   const SpeechRecognition =
//     window.SpeechRecognition || window.webkitSpeechRecognition;

//   if (!SpeechRecognition) {
//     el.micStatusLabel.textContent =
//       "Browser mic API unavailable — use the text box or Demo Scenarios below.";
//     return;
//   }

//   stopListening();
//   state.isListening = true;
//   state.isFollowupMode = isFollowup;

//   playChime(isFollowup ? 780 : 580);
//   el.micButton.classList.remove("noise-warning");
//   el.micButton.classList.add(isFollowup ? "confirming" : "listening");
//   el.micBtnText.textContent = isFollowup ? "Listening Reply..." : "Listening...";
//   el.micStatusLabel.textContent = isFollowup
//     ? state.language === "te-IN"
//       ? "Say 'Avunu' (Yes) or speak a correction..."
//       : "Say 'Haan, bhej do' (Yes) or speak a correction..."
//     : state.language === "te-IN"
//     ? "Speak patient vitals in Telugu / Tenglish..."
//     : "Speak patient vitals in Hindi / Hinglish...";

//   const recognition = new SpeechRecognition();
//   recognition.lang = state.language;
//   recognition.interimResults = true;
//   recognition.continuous = false;
//   recognition.maxAlternatives = 1;
//   state.recognition = recognition;

//   let finalTranscript = "";
//   let finalConfidence = 0.9;

//   if (isFollowup) {
//     startCountdown(6, () => {
//       if (state.isListening) stopListening();
//     });
//   }

//   recognition.onresult = (event) => {
//     let interim = "";
//     for (let i = event.resultIndex; i < event.results.length; i++) {
//       const res = event.results[i];
//       if (res.isFinal) {
//         finalTranscript += res[0].transcript;
//         if (typeof res[0].confidence === "number" && res[0].confidence > 0) {
//           finalConfidence = res[0].confidence;
//         }
//       } else {
//         interim += res[0].transcript;
//       }
//     }
//     const display = (finalTranscript || interim).trim();
//     if (display) {
//       el.transcriptText.classList.remove("muted");
//       el.transcriptText.textContent = `"${display}"`;
//     }
//   };

//   recognition.onerror = (event) => {
//     stopListening();
//     if (event.error === "no-speech") {
//       el.micStatusLabel.textContent = "No speech detected. Tap mic to try again.";
//     } else {
//       el.micStatusLabel.textContent = `Mic error (${event.error}). Try Demo Scenarios or type below.`;
//     }
//   };

//   recognition.onend = () => {
//     const wasFollowup = state.isFollowupMode;
//     stopListening();
//     if (finalTranscript.trim()) {
//       handleUtterance(finalTranscript.trim(), finalConfidence, wasFollowup);
//     }
//   };

//   try {
//     recognition.start();
//   } catch (_) {
//     stopListening();
//   }
// }

// function stopListening() {
//   state.isListening = false;
//   if (state.countdownTimer) {
//     clearInterval(state.countdownTimer);
//     state.countdownTimer = null;
//   }
//   el.countdownBadge.classList.add("hidden");
//   el.micButton.classList.remove("listening", "confirming");
//   el.micBtnText.textContent = "Tap to Speak";
//   if (state.recognition) {
//     try {
//       state.recognition.stop();
//     } catch (_) {}
//     state.recognition = null;
//   }
// }

// function startCountdown(seconds, onExpire) {
//   let remaining = seconds;
//   el.countdownNum.textContent = String(remaining);
//   el.countdownBadge.classList.remove("hidden");
//   state.countdownTimer = setInterval(() => {
//     remaining -= 1;
//     el.countdownNum.textContent = String(Math.max(0, remaining));
//     if (remaining <= 0) {
//       clearInterval(state.countdownTimer);
//       state.countdownTimer = null;
//       el.countdownBadge.classList.add("hidden");
//       if (onExpire) onExpire();
//     }
//   }, 1000);
// }

// // Send utterance to backend (initial visit OR follow-up confirm/correction)
// async function handleUtterance(transcript, confidence = 0.92, isFollowup = false) {
//   el.transcriptText.classList.remove("muted");
//   el.transcriptText.textContent = `"${transcript}"`;
//   el.clearBtn.classList.remove("hidden");
//   el.micStatusLabel.textContent = "Processing clinical details...";

//   try {
//     let res;
//     if (isFollowup && state.currentDraft && state.pendingAction) {
//       res = await fetch("/api/voice/followup", {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({
//           transcript,
//           language: state.language,
//           confidence,
//           draft: state.currentDraft,
//           pending_action: state.pendingAction,
//         }),
//       });
//     } else {
//       res = await fetch("/api/voice/process", {
//         method: "POST",
//         headers: { "Content-Type": "application/json" },
//         body: JSON.stringify({
//           transcript,
//           language: state.language,
//           confidence,
//           existing_draft: state.currentDraft,
//           correction_mode: state.pendingAction === "repair_field",
//         }),
//       });
//     }

//     const data = await res.json();
//     renderResponse(data);
//   } catch (err) {
//     el.micStatusLabel.textContent = "Server error. Make sure backend is running.";
//   }
// }

// function renderResponse(data) {
//   // Show readback card
//   el.readbackCard.classList.remove("hidden");
//   el.spokenText.textContent = data.spoken_response || "";
//   el.subtitleText.textContent = data.english_subtitle || "";

//   // Low-confidence noise handling -> yellow ring
//   if (data.status === "low_confidence") {
//     el.micButton.classList.add("noise-warning");
//     el.micStatusLabel.textContent = "Background noise detected — please speak closer.";
//     playChime(320, 0.22);
//     speakText(data.spoken_response);
//     return;
//   }

//   el.micButton.classList.remove("noise-warning");
//   state.pendingAction = data.next_action || null;

//   if (data.draft) {
//     state.currentDraft = data.draft;
//     renderVisitCard(data.draft);
//   }

//   // Saved state
//   if (data.status === "saved") {
//     state.pendingAction = null;
//     el.micStatusLabel.textContent = "Visit saved! Check Patients & Alerts tabs.";
//     el.demoFixBtn.classList.add("hidden");
//     el.confirmSaveBtn.textContent = "✓ Saved";
//     el.confirmSaveBtn.disabled = true;
//     playChime(880, 0.18);
//     speakText(data.spoken_response);
//     loadPatients();
//     loadAlerts();
//     return;
//   }

//   // Show 1-tap simulated BP fix button when a draft has an error or active risk
//   if (state.currentDraft) {
//     el.demoFixBtn.classList.remove("hidden");
//   }

//   el.micStatusLabel.textContent =
//     state.pendingAction === "repair_field"
//       ? "Highlighted vital needs correction — speak just that field."
//       : "Speak 'Haan'/'Avunu' to confirm, or state any correction.";

//   // Speak back and auto-reopen mic for 6-second follow-up if SpeechRecognition is supported
//   const shouldAutoReopen =
//     ["confirm_alert", "confirm_save", "confirm_new_patient", "repair_field"].includes(
//       state.pendingAction
//     ) && ("SpeechRecognition" in window || "webkitSpeechRecognition" in window);

//   speakText(data.spoken_response, () => {
//     if (shouldAutoReopen && state.pendingAction) {
//       startSpeechRecognition(true);
//     }
//   });
// }

// function renderVisitCard(draft) {
//   el.visitCard.classList.remove("hidden");

//   const riskLevel = (draft.risk_level || "GREEN").toLowerCase();
//   el.riskBanner.className = `risk-banner ${riskLevel}`;
//   el.riskBadge.textContent =
//     draft.risk_level === "PENDING_REVIEW" ? "CHECK VITAL" : draft.risk_level || "GREEN";
//   el.riskTitle.textContent = draft.risk_title || "Routine Care";

//   el.valPatientName.textContent = draft.patient_name
//     ? `${draft.patient_name}${draft.patient_matched ? "" : " (New)"}`
//     : "Not detected";
//   el.valWard.textContent = draft.ward || "—";
//   el.valMonth.textContent = draft.pregnancy_month ? `Month ${draft.pregnancy_month}` : "—";
//   el.valWeight.textContent = draft.weight_kg != null ? `${draft.weight_kg} kg` : "—";

//   if (draft.bp_systolic != null && draft.bp_diastolic != null) {
//     el.valBp.textContent = `${draft.bp_systolic} / ${draft.bp_diastolic} mmHg`;
//   } else if (draft.bp_systolic != null) {
//     el.valBp.textContent = `${draft.bp_systolic} / ? mmHg`;
//   } else {
//     el.valBp.textContent = "Missing / Unclear";
//   }

//   el.valSymptoms.textContent =
//     draft.symptoms && draft.symptoms.length ? draft.symptoms.join(", ") : "None reported";
//   el.valMedicines.textContent =
//     draft.medicines_given && draft.medicines_given.length
//       ? draft.medicines_given.join(", ")
//       : "None recorded";

//   // Highlight ONLY invalid/missing fields in orange
//   const invalid = draft.invalid_fields || [];
//   el.fieldBp.classList.toggle("field-error", invalid.includes("bp"));
//   el.fieldWeight.classList.toggle("field-error", invalid.includes("weight_kg"));

//   if (invalid.includes("bp")) {
//     el.bpErrorHint.textContent =
//       (draft.validation_notes && draft.validation_notes.bp) || "Please repeat BP reading.";
//     el.bpErrorHint.classList.remove("hidden");
//   } else {
//     el.bpErrorHint.classList.add("hidden");
//   }

//   const reasons = draft.risk_reasons || [];
//   el.riskReasonList.innerHTML = reasons.length
//     ? `<strong>Clinical Notes:</strong> ${reasons.join(" · ")}`
//     : "";

//   // Update confirm button label & state
//   el.confirmSaveBtn.disabled = invalid.length > 0;
//   if (invalid.length > 0) {
//     el.confirmSaveBtn.textContent = "Fix Highlighted Vital";
//   } else if (!draft.patient_matched) {
//     el.confirmSaveBtn.textContent = "Create Card & Save";
//   } else if (draft.risk_level === "RED" || draft.risk_level === "AMBER") {
//     el.confirmSaveBtn.textContent = "Save & Alert PHC Nurse";
//   } else {
//     el.confirmSaveBtn.textContent = "Save Normal Visit";
//   }
// }

// function resetDraft() {
//   stopListening();
//   if ("speechSynthesis" in window) window.speechSynthesis.cancel();
//   state.currentDraft = null;
//   state.pendingAction = null;
//   el.visitCard.classList.add("hidden");
//   el.readbackCard.classList.add("hidden");
//   el.clearBtn.classList.add("hidden");
//   el.demoFixBtn.classList.add("hidden");
//   el.micButton.classList.remove("noise-warning");
//   el.transcriptText.classList.add("muted");
//   el.transcriptText.textContent =
//     'Example: "Sunita Devi, Ward 4, saatva mahina, weight 54 kilo, pairon mein sujan hai, BP 145 by 95, iron ki goli de di"';
//   el.micStatusLabel.textContent = "Tap mic & speak patient update in Hindi or Telugu";
// }

// // Fetch engine status, patients, and alerts
// async function loadHealth() {
//   try {
//     const res = await fetch("/api/health");
//     const data = await res.json();
//     el.engineStatusText.textContent = data.ai_status.message;
//   } catch (_) {
//     el.engineStatusText.textContent = "Unable to connect to AshaVani backend.";
//   }
// }

// async function loadPatients() {
//   try {
//     const res = await fetch("/api/patients");
//     const data = await res.json();
//     const patients = data.patients || [];
//     el.patientCountPill.textContent = String(patients.length);

//     if (!patients.length) {
//       el.patientsList.innerHTML = `<div class="empty-state">No registered patients yet.</div>`;
//       return;
//     }

//     el.patientsList.innerHTML = patients
//       .map((p) => {
//         const bp = p.last_bp_sys && p.last_bp_dia ? `${p.last_bp_sys}/${p.last_bp_dia}` : "—";
//         const wt = p.last_weight_kg ? `${p.last_weight_kg} kg` : "—";
//         const visitCount = (p.recent_visits || []).length;
//         return `
//           <div class="patient-item">
//             <div class="item-top">
//               <span class="item-title">${p.name}</span>
//               <span class="badge ${p.last_risk_level}">${p.last_risk_level}</span>
//             </div>
//             <div class="item-meta">
//               ${p.ward} · Month ${p.pregnancy_month || "?"} · Latest BP: <strong>${bp}</strong> · Weight: <strong>${wt}</strong><br/>
//               Logged voice visits: ${visitCount}
//             </div>
//           </div>
//         `;
//       })
//       .join("");
//   } catch (_) {}
// }

// async function loadAlerts() {
//   try {
//     const res = await fetch("/api/alerts");
//     const data = await res.json();
//     const alerts = data.alerts || [];
//     el.alertCountPill.textContent = String(alerts.length);

//     if (alerts.length > 0) {
//       el.navAlertBadge.textContent = String(alerts.length);
//       el.navAlertBadge.classList.remove("hidden");
//     } else {
//       el.navAlertBadge.classList.add("hidden");
//     }

//     if (!alerts.length) {
//       el.alertsList.innerHTML = `
//         <div class="empty-state">
//           No PHC nurse alerts yet.<br/>
//           Record a High-Risk or Moderate-Risk visit to dispatch a simulated referral alert.
//         </div>`;
//       return;
//     }

//     el.alertsList.innerHTML = alerts
//       .map((a) => {
//         const created = new Date(a.created_at).toLocaleString();
//         const due = new Date(a.followup_due).toLocaleDateString();
//         return `
//           <div class="alert-item">
//             <div class="item-top">
//               <span class="item-title">${a.patient_name} (${a.ward || "Ward"})</span>
//               <span class="badge ${a.risk_level}">${a.risk_level}</span>
//             </div>
//             <div class="item-meta">
//               <div>${a.summary}</div>
//               <div style="margin-top:6px; font-size:11px;">
//                 <strong>Channel:</strong> ${a.channel} · <strong>48h Follow-up:</strong> ${due}<br/>
//                 <strong>Sent:</strong> ${created}
//               </div>
//             </div>
//           </div>
//         `;
//       })
//       .join("");
//   } catch (_) {}
// }

// // Event Listeners
// el.langHiBtn.addEventListener("click", () => {
//   state.language = "hi-IN";
//   el.langHiBtn.classList.add("active");
//   el.langTeBtn.classList.remove("active");
// });

// el.langTeBtn.addEventListener("click", () => {
//   state.language = "te-IN";
//   el.langTeBtn.classList.add("active");
//   el.langHiBtn.classList.remove("active");
// });

// el.micButton.addEventListener("click", () => {
//   if (state.isListening) {
//     stopListening();
//   } else {
//     const isFollowup = Boolean(state.currentDraft && state.pendingAction);
//     startSpeechRecognition(isFollowup);
//   }
// });

// el.voiceReplyBtn.addEventListener("click", () => {
//   startSpeechRecognition(true);
// });

// el.replayTtsBtn.addEventListener("click", () => {
//   if (state.lastSpokenText) speakText(state.lastSpokenText);
// });

// el.clearBtn.addEventListener("click", resetDraft);

// el.manualInputForm.addEventListener("submit", (e) => {
//   e.preventDefault();
//   const text = el.manualInput.value.trim();
//   if (!text) return;
//   el.manualInput.value = "";
//   const isFollowup = Boolean(state.currentDraft && state.pendingAction);
//   handleUtterance(text, 0.94, isFollowup);
// });

// el.confirmSaveBtn.addEventListener("click", async () => {
//   if (!state.currentDraft) return;
//   const sendAlert =
//     state.currentDraft.risk_level === "RED" || state.currentDraft.risk_level === "AMBER";
//   try {
//     const res = await fetch("/api/visits/confirm", {
//       method: "POST",
//       headers: { "Content-Type": "application/json" },
//       body: JSON.stringify({
//         draft: state.currentDraft,
//         send_alert: sendAlert,
//         language: state.language,
//       }),
//     });
//     const data = await res.json();
//     if (res.ok) {
//       renderResponse({ ...data, draft: state.currentDraft });
//     }
//   } catch (_) {}
// });

// // Demo scenario buttons
// document.querySelectorAll(".demo-btn").forEach((btn) => {
//   btn.addEventListener("click", () => {
//     const scenario = btn.dataset.scenario;
//     const script = DEMO_SCRIPTS[state.language][scenario];
//     if (!script) return;

//     if (scenario === "fix_bp") {
//       handleUtterance(script.text, script.confidence, true);
//     } else {
//       state.currentDraft = null;
//       state.pendingAction = null;
//       handleUtterance(script.text, script.confidence, false);
//     }
//   });
// });

// // Bottom Tab Switching
// document.querySelectorAll(".nav-btn").forEach((btn) => {
//   btn.addEventListener("click", () => {
//     const target = btn.dataset.tab;
//     document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
//     document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
//     btn.classList.add("active");
//     document.getElementById(`tab-${target}`).classList.add("active");
//     if (target === "patients") loadPatients();
//     if (target === "alerts") loadAlerts();
//   });
// });

// // Boot
// loadHealth();
// loadPatients();
// loadAlerts();

/* AshaVani Mobile Voice Copilot Frontend */

/* AshaVani Mobile Voice Copilot Frontend */

const state = {
  language: "hi-IN",
  isListening: false,
  isFollowupMode: false,
  pendingAction: null,
  currentDraft: null,
  lastSpokenText: "",
  lastSubtitleText: "",
  countdownTimer: null,
  recognition: null,
};

// Demo scripts for both Hindi and Telugu
const DEMO_SCRIPTS = {
  "hi-IN": {
    normal: {
      text: "Lakshmi Rao, Ward 2, paanchva mahina, weight 52 kilo, BP 118 by 76, koi sujan nahi hai, iron ki goli de di",
      confidence: 0.95,
    },
    high_risk: {
      text: "Sunita Devi, Ward 4, saatva mahina, weight 54 kilo, pairon mein sujan hai, BP 145 by 95, iron ki goli de di",
      confidence: 0.94,
    },
    garbled_bp: {
      text: "Kavita Bai, Ward 1, aathva mahina, weight 57 kilo, BP 1450 by 95, calcium tablets de di",
      confidence: 0.91,
    },
    noise: {
      text: "Sunita... ward... umm...",
      confidence: 0.34,
    },
    new_patient: {
      text: "Meena Devi, Ward 3, chhatha mahina, weight 55 kilo, BP 124 by 82, iron ki goli de di",
      confidence: 0.93,
    },
    fix_bp: {
      text: "Nahi, BP 125 by 85 hai",
      confidence: 0.95,
    },
  },
  "te-IN": {
    normal: {
      text: "Lakshmi Rao, Ward 2, aidava nela, weight 52 kilo, BP 118 by 76, vaapu ledu, iron tablets icchanu",
      confidence: 0.95,
    },
    high_risk: {
      text: "Sunita Devi, Ward 4, yedava nela, weight 54 kilo, kallalo vaapu undi, BP 145 by 95, iron tablets icchanu",
      confidence: 0.94,
    },
    garbled_bp: {
      text: "Kavita Bai, Ward 1, enimidava nela, weight 57 kilo, BP 1450 by 95, calcium tablets icchanu",
      confidence: 0.91,
    },
    noise: {
      text: "Sunita... ward... noise...",
      confidence: 0.32,
    },
    new_patient: {
      text: "Meena Devi, Ward 3, aarava nela, weight 55 kilo, BP 124 by 82, iron tablets icchanu",
      confidence: 0.93,
    },
    fix_bp: {
      text: "Kaadu, BP 125 by 85",
      confidence: 0.95,
    },
  },
};

// DOM References
const el = {
  langHiBtn: document.getElementById("langHiBtn"),
  langTeBtn: document.getElementById("langTeBtn"),
  engineStatusText: document.getElementById("engineStatusText"),
  micButton: document.getElementById("micButton"),
  micBtnText: document.getElementById("micBtnText"),
  micStatusLabel: document.getElementById("micStatusLabel"),
  countdownBadge: document.getElementById("countdownBadge"),
  countdownNum: document.getElementById("countdownNum"),
  transcriptText: document.getElementById("transcriptText"),
  clearBtn: document.getElementById("clearBtn"),
  manualInputForm: document.getElementById("manualInputForm"),
  manualInput: document.getElementById("manualInput"),
  readbackCard: document.getElementById("readbackCard"),
  spokenText: document.getElementById("spokenText"),
  subtitleText: document.getElementById("subtitleText"),
  replayTtsBtn: document.getElementById("replayTtsBtn"),
  visitCard: document.getElementById("visitCard"),
  riskBanner: document.getElementById("riskBanner"),
  riskBadge: document.getElementById("riskBadge"),
  riskTitle: document.getElementById("riskTitle"),
  valPatientName: document.getElementById("valPatientName"),
  valWard: document.getElementById("valWard"),
  valMonth: document.getElementById("valMonth"),
  valWeight: document.getElementById("valWeight"),
  valBp: document.getElementById("valBp"),
  valSymptoms: document.getElementById("valSymptoms"),
  valMedicines: document.getElementById("valMedicines"),
  fieldBp: document.getElementById("field-bp"),
  fieldWeight: document.getElementById("field-weight"),
  bpErrorHint: document.getElementById("bpErrorHint"),
  riskReasonList: document.getElementById("riskReasonList"),
  voiceReplyBtn: document.getElementById("voiceReplyBtn"),
  confirmSaveBtn: document.getElementById("confirmSaveBtn"),
  demoFixBtn: document.getElementById("demoFixBtn"),
  patientsList: document.getElementById("patientsList"),
  patientCountPill: document.getElementById("patientCountPill"),
  alertsList: document.getElementById("alertsList"),
  alertCountPill: document.getElementById("alertCountPill"),
  navAlertBadge: document.getElementById("navAlertBadge"),
};

// Soft Web Audio API chime (no external audio files needed)
function playChime(freq = 660, duration = 0.12) {
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return;
    const ctx = new AudioCtx();
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    osc.type = "sine";
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.08, ctx.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + duration);
    osc.connect(gain);
    gain.connect(ctx.destination);
    osc.start();
    osc.stop(ctx.currentTime + duration);
  } catch (_) {
    // Ignore audio context autoplay errors
  }
}

// Cache voices as soon as the browser loads them
let cachedVoices = [];
if ("speechSynthesis" in window) {
  const loadVoices = () => {
    cachedVoices = window.speechSynthesis.getVoices();
  };
  loadVoices();
  window.speechSynthesis.onvoiceschanged = loadVoices;
}

// Text-to-Speech in Hindi or Telugu (with graceful fallback if OS lacks Telugu voice)
function speakText(text, onEndCallback = null, fallbackEnglish = "") {
  state.lastSpokenText = text;
  state.lastSubtitleText = fallbackEnglish;

  if (!("speechSynthesis" in window)) {
    if (onEndCallback) onEndCallback();
    return;
  }

  window.speechSynthesis.cancel();
  const voices = cachedVoices.length ? cachedVoices : window.speechSynthesis.getVoices();
  const langPrefix = state.language.slice(0, 2).toLowerCase();

  // Prefer an exact regional voice (preferring Natural/Online voices when present)
  const matchedVoice =
    voices.find(
      (v) =>
        v.lang.toLowerCase().startsWith(langPrefix) &&
        /natural|online|google/i.test(v.name)
    ) || voices.find((v) => v.lang.toLowerCase().startsWith(langPrefix));

  const utter = new SpeechSynthesisUtterance();
  utter.rate = 0.95;

  if (matchedVoice) {
    utter.text = text;
    utter.lang = state.language;
    utter.voice = matchedVoice;
  } else if (fallbackEnglish) {
    // Browser has no Telugu/Hindi voice installed -> speak English subtitle instead of silence
    utter.text = fallbackEnglish;
    utter.lang = "en-IN";
    const enInVoice =
      voices.find((v) => v.lang.toLowerCase() === "en-in") ||
      voices.find((v) => v.lang.toLowerCase().startsWith("en"));
    if (enInVoice) utter.voice = enInVoice;
  } else {
    utter.text = text;
    utter.lang = state.language;
  }

  utter.onend = () => {
    if (onEndCallback) onEndCallback();
  };
  utter.onerror = () => {
    if (onEndCallback) onEndCallback();
  };

  window.speechSynthesis.speak(utter);
}

// Initialize Speech Recognition
function startSpeechRecognition(isFollowup = false) {
  const SpeechRecognition =
    window.SpeechRecognition || window.webkitSpeechRecognition;

  if (!SpeechRecognition) {
    el.micStatusLabel.textContent =
      "Browser mic API unavailable — use the text box or Demo Scenarios below.";
    return;
  }

  stopListening();
  state.isListening = true;
  state.isFollowupMode = isFollowup;

  playChime(isFollowup ? 780 : 580);
  el.micButton.classList.remove("noise-warning");
  el.micButton.classList.add(isFollowup ? "confirming" : "listening");
  el.micBtnText.textContent = isFollowup ? "Listening Reply..." : "Tap to Finish";
  el.micStatusLabel.textContent = isFollowup
    ? state.language === "te-IN"
      ? "Say 'Avunu' (Yes) or speak the corrected BP..."
      : "Say 'Haan, bhej do' (Yes) or speak the corrected BP..."
    : "Speak the full patient update, then tap the red mic to finish...";

  const recognition = new SpeechRecognition();
  recognition.lang = state.language;
  recognition.interimResults = true;
  // Stay open while recording a full visit so natural pauses don't cut off BP
  recognition.continuous = !isFollowup;
  recognition.maxAlternatives = 1;
  state.recognition = recognition;

  let finalTranscript = "";
  let latestInterim = "";
  let finalConfidence = 0.9;

  if (isFollowup) {
    startCountdown(7, () => {
      if (state.isListening) stopListening();
    });
  }

  recognition.onresult = (event) => {
    let interim = "";
    for (let i = event.resultIndex; i < event.results.length; i++) {
      const res = event.results[i];
      if (res.isFinal) {
        finalTranscript += " " + res[0].transcript;
        if (typeof res[0].confidence === "number" && res[0].confidence > 0) {
          finalConfidence = res[0].confidence;
        }
      } else {
        interim += res[0].transcript;
      }
    }
    latestInterim = interim;
    const display = `${finalTranscript} ${latestInterim}`.trim();
    if (display) {
      el.transcriptText.classList.remove("muted");
      el.transcriptText.textContent = `"${display}"`;
    }
  };

  recognition.onerror = (event) => {
    stopListening();
    if (event.error === "no-speech") {
      el.micStatusLabel.textContent = "No speech detected. Tap mic to try again.";
    } else {
      el.micStatusLabel.textContent = `Mic error (${event.error}). Try typing or Demo Scenarios.`;
    }
  };

  recognition.onend = () => {
    const wasFollowup = state.isFollowupMode;
    const combined = `${finalTranscript} ${latestInterim}`.trim();
    stopListening();
    if (combined) {
      handleUtterance(combined, finalConfidence, wasFollowup);
    }
  };

  try {
    recognition.start();
  } catch (_) {
    stopListening();
  }
}

function stopListening() {
  state.isListening = false;
  if (state.countdownTimer) {
    clearInterval(state.countdownTimer);
    state.countdownTimer = null;
  }
  el.countdownBadge.classList.add("hidden");
  el.micButton.classList.remove("listening", "confirming");
  el.micBtnText.textContent = "Tap to Speak";
  if (state.recognition) {
    try {
      state.recognition.stop();
    } catch (_) {}
    state.recognition = null;
  }
}

function startCountdown(seconds, onExpire) {
  let remaining = seconds;
  el.countdownNum.textContent = String(remaining);
  el.countdownBadge.classList.remove("hidden");
  state.countdownTimer = setInterval(() => {
    remaining -= 1;
    el.countdownNum.textContent = String(Math.max(0, remaining));
    if (remaining <= 0) {
      clearInterval(state.countdownTimer);
      state.countdownTimer = null;
      el.countdownBadge.classList.add("hidden");
      if (onExpire) onExpire();
    }
  }, 1000);
}

// Send utterance to backend (initial visit OR follow-up confirm/correction)
async function handleUtterance(transcript, confidence = 0.92, isFollowup = false) {
  el.transcriptText.classList.remove("muted");
  el.transcriptText.textContent = `"${transcript}"`;
  el.clearBtn.classList.remove("hidden");
  el.micStatusLabel.textContent = "Processing clinical details...";

  try {
    let res;
    if (isFollowup && state.currentDraft && state.pendingAction) {
      res = await fetch("/api/voice/followup", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          transcript,
          language: state.language,
          confidence,
          draft: state.currentDraft,
          pending_action: state.pendingAction,
        }),
      });
    } else {
      res = await fetch("/api/voice/process", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          transcript,
          language: state.language,
          confidence,
          existing_draft: state.currentDraft,
          correction_mode: state.pendingAction === "repair_field",
        }),
      });
    }

    const data = await res.json();
    renderResponse(data);
  } catch (err) {
    el.micStatusLabel.textContent = "Server error. Make sure backend is running.";
  }
}

function renderResponse(data) {
  // Show readback card
  el.readbackCard.classList.remove("hidden");
  el.spokenText.textContent = data.spoken_response || "";
  el.subtitleText.textContent = data.english_subtitle || "";

  // Low-confidence noise handling -> yellow ring
  if (data.status === "low_confidence") {
    el.micButton.classList.add("noise-warning");
    el.micStatusLabel.textContent = "Background noise detected — please speak closer.";
    playChime(320, 0.22);
    speakText(data.spoken_response, null, data.english_subtitle);
    return;
  }

  el.micButton.classList.remove("noise-warning");
  state.pendingAction = data.next_action || null;

  if (data.draft) {
    state.currentDraft = data.draft;
    renderVisitCard(data.draft);
  }

  // Saved state
  if (data.status === "saved") {
    state.pendingAction = null;
    el.micStatusLabel.textContent = "Visit saved! Check Patients & Alerts tabs.";
    el.demoFixBtn.classList.add("hidden");
    el.confirmSaveBtn.textContent = "✓ Saved";
    el.confirmSaveBtn.disabled = true;
    playChime(880, 0.18);
    speakText(data.spoken_response, null, data.english_subtitle);
    loadPatients();
    loadAlerts();
    return;
  }

  // Show 1-tap simulated BP fix button when a draft has an error or active risk
  if (state.currentDraft) {
    el.demoFixBtn.classList.remove("hidden");
  }

  el.micStatusLabel.textContent =
    state.pendingAction === "repair_field"
      ? "Highlighted vital needs correction — speak just that field."
      : "Speak 'Haan'/'Avunu' to confirm, or state any correction.";

  // Speak back and auto-reopen mic for 7-second follow-up if SpeechRecognition is supported
  const shouldAutoReopen =
    ["confirm_alert", "confirm_save", "confirm_new_patient", "repair_field"].includes(
      state.pendingAction
    ) && ("SpeechRecognition" in window || "webkitSpeechRecognition" in window);

  speakText(
    data.spoken_response,
    () => {
      if (shouldAutoReopen && state.pendingAction) {
        startSpeechRecognition(true);
      }
    },
    data.english_subtitle
  );
}

function renderVisitCard(draft) {
  el.visitCard.classList.remove("hidden");

  const riskLevel = (draft.risk_level || "GREEN").toLowerCase();
  el.riskBanner.className = `risk-banner ${riskLevel}`;
  el.riskBadge.textContent =
    draft.risk_level === "PENDING_REVIEW" ? "CHECK VITAL" : draft.risk_level || "GREEN";
  el.riskTitle.textContent = draft.risk_title || "Routine Care";

  el.valPatientName.textContent = draft.patient_name
    ? `${draft.patient_name}${draft.patient_matched ? "" : " (New)"}`
    : "Not detected";
  el.valWard.textContent = draft.ward || "—";
  el.valMonth.textContent = draft.pregnancy_month ? `Month ${draft.pregnancy_month}` : "—";
  el.valWeight.textContent = draft.weight_kg != null ? `${draft.weight_kg} kg` : "—";

  if (draft.bp_systolic != null && draft.bp_diastolic != null) {
    el.valBp.textContent = `${draft.bp_systolic} / ${draft.bp_diastolic} mmHg`;
  } else if (draft.bp_systolic != null) {
    el.valBp.textContent = `${draft.bp_systolic} / ? mmHg`;
  } else {
    el.valBp.textContent = "Missing / Unclear";
  }

  el.valSymptoms.textContent =
    draft.symptoms && draft.symptoms.length ? draft.symptoms.join(", ") : "None reported";
  el.valMedicines.textContent =
    draft.medicines_given && draft.medicines_given.length
      ? draft.medicines_given.join(", ")
      : "None recorded";

  // Highlight ONLY invalid/missing fields in orange
  const invalid = draft.invalid_fields || [];
  el.fieldBp.classList.toggle("field-error", invalid.includes("bp"));
  el.fieldWeight.classList.toggle("field-error", invalid.includes("weight_kg"));

  if (invalid.includes("bp")) {
    el.bpErrorHint.textContent =
      (draft.validation_notes && draft.validation_notes.bp) || "Please repeat BP reading.";
    el.bpErrorHint.classList.remove("hidden");
  } else {
    el.bpErrorHint.classList.add("hidden");
  }

  const reasons = draft.risk_reasons || [];
  el.riskReasonList.innerHTML = reasons.length
    ? `<strong>Clinical Notes:</strong> ${reasons.join(" · ")}`
    : "";

  // Update confirm button label & state
  el.confirmSaveBtn.disabled = invalid.length > 0;
  if (invalid.length > 0) {
    el.confirmSaveBtn.textContent = "Fix Highlighted Vital";
  } else if (!draft.patient_matched) {
    el.confirmSaveBtn.textContent = "Create Card & Save";
  } else if (draft.risk_level === "RED" || draft.risk_level === "AMBER") {
    el.confirmSaveBtn.textContent = "Save & Alert PHC Nurse";
  } else {
    el.confirmSaveBtn.textContent = "Save Normal Visit";
  }
}

function resetDraft() {
  stopListening();
  if ("speechSynthesis" in window) window.speechSynthesis.cancel();
  state.currentDraft = null;
  state.pendingAction = null;
  el.visitCard.classList.add("hidden");
  el.readbackCard.classList.add("hidden");
  el.clearBtn.classList.add("hidden");
  el.demoFixBtn.classList.add("hidden");
  el.micButton.classList.remove("noise-warning");
  el.transcriptText.classList.add("muted");
  el.transcriptText.textContent =
    'Example: "Sunita Devi, Ward 4, saatva mahina, weight 54 kilo, pairon mein sujan hai, BP 145 by 95, iron ki goli de di"';
  el.micStatusLabel.textContent = "Tap mic & speak patient update in Hindi or Telugu";
}

// Fetch engine status, patients, and alerts
async function loadHealth() {
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    el.engineStatusText.textContent = data.ai_status.message;
  } catch (_) {
    el.engineStatusText.textContent = "Unable to connect to AshaVani backend.";
  }
}

async function loadPatients() {
  try {
    const res = await fetch("/api/patients");
    const data = await res.json();
    const patients = data.patients || [];
    el.patientCountPill.textContent = String(patients.length);

    if (!patients.length) {
      el.patientsList.innerHTML = `<div class="empty-state">No registered patients yet.</div>`;
      return;
    }

    el.patientsList.innerHTML = patients
      .map((p) => {
        const bp = p.last_bp_sys && p.last_bp_dia ? `${p.last_bp_sys}/${p.last_bp_dia}` : "—";
        const wt = p.last_weight_kg ? `${p.last_weight_kg} kg` : "—";
        const visitCount = (p.recent_visits || []).length;
        return `
          <div class="patient-item">
            <div class="item-top">
              <span class="item-title">${p.name}</span>
              <span class="badge ${p.last_risk_level}">${p.last_risk_level}</span>
            </div>
            <div class="item-meta">
              ${p.ward} · Month ${p.pregnancy_month || "?"} · Latest BP: <strong>${bp}</strong> · Weight: <strong>${wt}</strong><br/>
              Logged voice visits: ${visitCount}
            </div>
          </div>
        `;
      })
      .join("");
  } catch (_) {}
}

async function loadAlerts() {
  try {
    const res = await fetch("/api/alerts");
    const data = await res.json();
    const alerts = data.alerts || [];
    el.alertCountPill.textContent = String(alerts.length);

    if (alerts.length > 0) {
      el.navAlertBadge.textContent = String(alerts.length);
      el.navAlertBadge.classList.remove("hidden");
    } else {
      el.navAlertBadge.classList.add("hidden");
    }

    if (!alerts.length) {
      el.alertsList.innerHTML = `
        <div class="empty-state">
          No PHC nurse alerts yet.<br/>
          Record a High-Risk or Moderate-Risk visit to dispatch a simulated referral alert.
        </div>`;
      return;
    }

    el.alertsList.innerHTML = alerts
      .map((a) => {
        const created = new Date(a.created_at).toLocaleString();
        const due = new Date(a.followup_due).toLocaleDateString();
        return `
          <div class="alert-item">
            <div class="item-top">
              <span class="item-title">${a.patient_name} (${a.ward || "Ward"})</span>
              <span class="badge ${a.risk_level}">${a.risk_level}</span>
            </div>
            <div class="item-meta">
              <div>${a.summary}</div>
              <div style="margin-top:6px; font-size:11px;">
                <strong>Channel:</strong> ${a.channel} · <strong>48h Follow-up:</strong> ${due}<br/>
                <strong>Sent:</strong> ${created}
              </div>
            </div>
          </div>
        `;
      })
      .join("");
  } catch (_) {}
}

// Event Listeners
el.langHiBtn.addEventListener("click", () => {
  state.language = "hi-IN";
  el.langHiBtn.classList.add("active");
  el.langTeBtn.classList.remove("active");
});

el.langTeBtn.addEventListener("click", () => {
  state.language = "te-IN";
  el.langTeBtn.classList.add("active");
  el.langHiBtn.classList.remove("active");
});

el.micButton.addEventListener("click", () => {
  if (state.isListening) {
    stopListening();
  } else {
    const isFollowup = Boolean(state.currentDraft && state.pendingAction);
    startSpeechRecognition(isFollowup);
  }
});

el.voiceReplyBtn.addEventListener("click", () => {
  startSpeechRecognition(true);
});

el.replayTtsBtn.addEventListener("click", () => {
  if (state.lastSpokenText) {
    speakText(state.lastSpokenText, null, state.lastSubtitleText);
  }
});

el.clearBtn.addEventListener("click", resetDraft);

el.manualInputForm.addEventListener("submit", (e) => {
  e.preventDefault();
  const text = el.manualInput.value.trim();
  if (!text) return;
  el.manualInput.value = "";
  const isFollowup = Boolean(state.currentDraft && state.pendingAction);
  handleUtterance(text, 0.94, isFollowup);
});

el.confirmSaveBtn.addEventListener("click", async () => {
  if (!state.currentDraft) return;
  const sendAlert =
    state.currentDraft.risk_level === "RED" || state.currentDraft.risk_level === "AMBER";
  try {
    const res = await fetch("/api/visits/confirm", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        draft: state.currentDraft,
        send_alert: sendAlert,
        language: state.language,
      }),
    });
    const data = await res.json();
    if (res.ok) {
      renderResponse({ ...data, draft: state.currentDraft });
    }
  } catch (_) {}
});

// Demo scenario buttons
document.querySelectorAll(".demo-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const scenario = btn.dataset.scenario;
    const script = DEMO_SCRIPTS[state.language][scenario];
    if (!script) return;

    if (scenario === "fix_bp") {
      handleUtterance(script.text, script.confidence, true);
    } else {
      state.currentDraft = null;
      state.pendingAction = null;
      handleUtterance(script.text, script.confidence, false);
    }
  });
});

// Bottom Tab Switching
document.querySelectorAll(".nav-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const target = btn.dataset.tab;
    document.querySelectorAll(".nav-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`tab-${target}`).classList.add("active");
    if (target === "patients") loadPatients();
    if (target === "alerts") loadAlerts();
  });
});

// Boot
loadHealth();
loadPatients();
loadAlerts();