/**
 * FRIDAY 2.0 - Cyber HUD Interactive Engine
 */

let recognition = null;
let isRecording = false;

document.addEventListener("DOMContentLoaded", () => {
    initClock();
    initSpeechRecognition();
    fetchWeatherTelemetry();
    fetchMarketTelemetry();

    // Setup input listeners
    const queryInput = document.getElementById("queryInput");
    queryInput.addEventListener("keydown", (e) => {
        if (e.key === "Enter") {
            submitQuery();
        }
    });

    // Refresh telemetry every 90 seconds
    setInterval(fetchWeatherTelemetry, 90000);
    setInterval(fetchMarketTelemetry, 60000);
});

// --- CLOCK ---
function initClock() {
    function update() {
        const now = new Date();
        const istOffset = 5.5 * 60 * 60 * 1000;
        const istTime = new Date(now.getTime() + (now.getTimezoneOffset() * 60000) + istOffset);
        
        const options = { 
            weekday: 'long', day: '2-digit', month: 'short', year: 'numeric', 
            hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: true 
        };
        const clockEl = document.getElementById("currentTime");
        if (clockEl) {
            clockEl.innerText = istTime.toLocaleDateString('en-GB', options) + " IST";
        }
    }
    update();
    setInterval(update, 1000);
}

// --- TELEMETRY ---
async function fetchWeatherTelemetry() {
    try {
        const res = await fetch("/api/telemetry/weather");
        if (!res.ok) return;
        const data = await res.json();
        if (data.available) {
            document.getElementById("weatherTemp").innerText = `${data.temperature}°C`;
            document.getElementById("weatherCond").innerText = data.condition;
            document.getElementById("weatherFeels").innerText = `Feels like: ${data.feels_like}°C`;
            document.getElementById("weatherRain").innerText = `${data.rain_prob_today}%`;
            document.getElementById("weatherHum").innerText = `${data.humidity}%`;
            document.getElementById("weatherWind").innerText = `${data.wind_speed} km/h`;
            document.getElementById("weatherAdvisory").innerText = data.advisory || "Commute conditions nominal.";
        }
    } catch (e) {
        console.warn("Weather telemetry fetch failed", e);
    }
}

async function fetchMarketTelemetry() {
    try {
        const res = await fetch("/api/telemetry/market");
        if (!res.ok) return;
        const data = await res.json();
        const ribbon = document.getElementById("marketRibbon");
        if (!ribbon) return;

        let html = "";
        const allQuotes = [...(data.commodities || []), ...(data.india || []), ...(data.us || [])];
        allQuotes.forEach(q => {
            if (!q.available) return;
            const isUp = (q.change >= 0);
            const sign = isUp ? "+" : "";
            const cls = isUp ? "ticker-up" : "ticker-down";
            html += `
                <div class="ticker-item">
                    <span class="ticker-sym">${q.name || q.symbol}</span>
                    <span class="ticker-price">${q.price}</span>
                    <span class="${cls}">${sign}${q.pct_change}%</span>
                </div>
            `;
        });
        if (html) ribbon.innerHTML = html;
    } catch (e) {
        console.warn("Market telemetry fetch failed", e);
    }
}

// --- CONVERSATIONAL CHAT ---
async function submitQuery() {
    const input = document.getElementById("queryInput");
    const query = input.value.trim();
    if (!query) return;

    input.value = "";
    appendChatMessage("Keertivaas", query, "user");
    setOrbStatus("ANALYZING QUERY...", true);

    try {
        const res = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ query: query })
        });
        const data = await res.json();
        setOrbStatus("FRIDAY STANDBY • AWAITING INPUT", false);

        if (data.error) {
            appendChatMessage("FRIDAY", `Error: ${data.error}`, "friday");
            return;
        }

        const reply = data.response || "Command acknowledged.";
        appendChatMessage("FRIDAY", reply, "friday");

        // Speech synthesis if voice toggle is on
        const voiceEnabled = document.getElementById("voiceToggle").checked;
        if (voiceEnabled) {
            speakText(data.speech_text || reply);
        }

        // If a new briefing was generated, refresh briefings list
        if (data.briefing_id) {
            refreshBriefingsList();
        }

    } catch (err) {
        setOrbStatus("ERROR IN EXECUTION", false);
        appendChatMessage("FRIDAY", `Network exception: ${err.message}`, "friday");
    }
}

function sendQuickQuery(text) {
    document.getElementById("queryInput").value = text;
    submitQuery();
}

function appendChatMessage(author, text, type) {
    const stream = document.getElementById("chatStream");
    const msgDiv = document.createElement("div");
    msgDiv.className = `chat-msg msg-${type}`;

    // Convert newlines to breaks
    const formatted = text.replace(/\n/g, "<br>");
    msgDiv.innerHTML = `
        <div class="msg-author">${author}</div>
        <div class="msg-content">${formatted}</div>
    `;
    stream.appendChild(msgDiv);
    stream.scrollTop = stream.scrollHeight;
}

function setOrbStatus(text, active) {
    const statusEl = document.getElementById("orbStatus");
    if (statusEl) statusEl.innerText = text;
    const orb = document.getElementById("hologramOrb");
    if (orb) {
        if (active) orb.classList.add("active-pulse");
        else orb.classList.remove("active-pulse");
    }
}

// --- SPEECH RECOGNITION (STT) ---
function initSpeechRecognition() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
        console.warn("Web Speech API not supported in this browser.");
        return;
    }

    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = "en-IN";

    recognition.onstart = () => {
        isRecording = true;
        document.getElementById("btnMic").classList.add("recording");
        setOrbStatus("LISTENING TO VOICE INPUT...", true);
    };

    recognition.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        document.getElementById("queryInput").value = transcript;
        submitQuery();
    };

    recognition.onerror = (event) => {
        console.warn("Speech recognition error:", event.error);
        stopRecording();
    };

    recognition.onend = () => {
        stopRecording();
    };
}

function toggleSpeechRecognition() {
    if (!recognition) {
        alert("Speech recognition is not supported in your browser. Please type your query.");
        return;
    }
    if (isRecording) {
        recognition.stop();
        stopRecording();
    } else {
        recognition.start();
    }
}

function stopRecording() {
    isRecording = false;
    document.getElementById("btnMic").classList.remove("recording");
    setOrbStatus("FRIDAY STANDBY • AWAITING INPUT", false);
}

// --- SPEECH SYNTHESIS (TTS) ---
function speakText(text) {
    if (!('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel(); // Cancel any ongoing speech

    // Clean markdown symbols for natural speech
    const cleanText = text.replace(/[*#_•`]/g, " ").replace(/\s+/g, " ").trim();
    const utterance = new SpeechSynthesisUtterance(cleanText);
    utterance.rate = 1.05;
    utterance.pitch = 1.0;

    // Pick female voice if available
    const voices = window.speechSynthesis.getVoices();
    const femaleVoice = voices.find(v => (v.name.includes("Zira") || v.name.includes("Female") || v.name.includes("Google UK English Female") || v.name.includes("Samantha")));
    if (femaleVoice) {
        utterance.voice = femaleVoice;
    }

    window.speechSynthesis.speak(utterance);
}

// --- BRIEFINGS ACTIONS ---
async function triggerBriefing(type) {
    const btn = type === 'morning' ? document.getElementById("btnMorningBrief") : document.getElementById("btnEveningBrief");
    const originalText = btn.innerHTML;
    btn.innerHTML = `<span class="btn-text">PROCESSING...</span>`;
    btn.disabled = true;

    setOrbStatus(`COMPILING ${type.toUpperCase()} BRIEFING...`, true);
    appendChatMessage("FRIDAY", `Triggering ${type} briefing workflow. Interrogating feeds, market telemetry, and running relevance filter...`, "friday");

    try {
        const endpoint = type === 'morning' ? "/api/jobs/morning" : "/api/jobs/evening";
        const res = await fetch(endpoint, { method: "POST" });
        const data = await res.json();

        setOrbStatus("FRIDAY STANDBY • AWAITING INPUT", false);
        btn.innerHTML = originalText;
        btn.disabled = false;

        if (data.status === "success") {
            appendChatMessage("FRIDAY", `${data.title} generated successfully. Summary: ${data.summary}`, "friday");
            refreshBriefingsList();
            openBriefingModal(data.briefing_id);
        } else {
            appendChatMessage("FRIDAY", `Briefing execution error: ${data.error}`, "friday");
        }
    } catch (e) {
        setOrbStatus("ERROR IN EXECUTION", false);
        btn.innerHTML = originalText;
        btn.disabled = false;
        appendChatMessage("FRIDAY", `Failed to complete briefing: ${e.message}`, "friday");
    }
}

async function refreshBriefingsList() {
    try {
        const res = await fetch("/api/briefings");
        const list = await res.json();
        const container = document.getElementById("briefingsList");
        if (!container || !list) return;

        let html = "";
        list.forEach(b => {
            html += `
                <div class="briefing-card-item ${b.type}" onclick="openBriefingModal('${b.id}')">
                    <div class="b-type-badge ${b.type}">${b.type.toUpperCase()}</div>
                    <div class="b-title">${b.title}</div>
                    <div class="b-time">${b.created_at.substring(0, 16)}</div>
                </div>
            `;
        });
        container.innerHTML = html;
    } catch (e) {
        console.warn("Failed to refresh briefings", e);
    }
}

async function openBriefingModal(briefingId) {
    const modal = document.getElementById("briefingModal");
    const body = document.getElementById("modalBody");
    const title = document.getElementById("modalTitle");

    modal.classList.add("active");
    body.innerHTML = "<div class='modal-loading'>Decrypting and rendering briefing...</div>";

    try {
        const res = await fetch(`/api/briefings/${briefingId}`);
        const data = await res.json();

        if (data.error) {
            body.innerHTML = `<div class="error-box">${data.error}</div>`;
            return;
        }

        title.innerText = data.title;
        if (data.html_content) {
            // Render inside an iframe or directly
            body.innerHTML = data.html_content;
        } else {
            body.innerHTML = `<div><pre style="white-space: pre-wrap;">${JSON.stringify(data.content, null, 2)}</pre></div>`;
        }
    } catch (e) {
        body.innerHTML = `<div class="error-box">Failed to load briefing: ${e.message}</div>`;
    }
}

function closeBriefingModal() {
    document.getElementById("briefingModal").classList.remove("active");
}
