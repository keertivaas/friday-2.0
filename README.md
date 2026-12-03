# F.R.I.D.A.Y. 2.0 — Autonomous Personal Intelligence System
> Built for **Keertivaas** based on the architectural specifications in `FridaySpecs.txt`.

FRIDAY is an autonomous, serverless-ready personal intelligence core that runs on free/near-free infrastructure. It combines specialized agents, live multi-source feeds, a multi-signal relevance engine, difference-detection synthesis, voice & text interaction, persistent SQLite memory, and a futuristic sci-fi HUD web dashboard.

---
## Key Features

1. **Autonomous Scheduled Intelligence (2 Jobs/Day)**:
   - **10:00 IST Morning Brief**: Ingests overnight developments across World, India, Tamil Nadu/Chennai, Markets (including Gold/Silver), and AI/Tech. Integrates real-time Chennai weather and commute advisory.
   - **19:00 IST Evening Diff Brief**: Employs the **Difference Engine** to detect what materially changed since 10:00 IST, market closing deltas, and evening updates.
2. **🗳️ 3-Model Topic Voting Committee ("Mixture-of-Judges")**:
   - Rather than relying on a single scoring model, candidates are independently scored by 3 expert evaluator personas:
     - **Judge Tech:** Evaluates algorithmic depth, open weights (DeepSeek, LLaMA), SWE-bench benchmarks, React/TypeScript architecture, and arXiv papers.
     - **Judge Macro:** Evaluates systemic economic impact, RBI/SEBI policy, Gold/Silver commodities, and semiconductor supply chains.
     - **Judge Pragmatic:** Evaluates immediate everyday utility, Chennai transit & severe rain/cyclone alerts, and enforces anti-triviality.
   - Borda Count and weighted consensus determine the **"One Thing You Should Know"** Hero Card, complete with a visible scoring breakdown.
3. **Specialized Agent Mesh & Agentic Critic Loop**:
   - 🌍 **News Agent**: Monitors global, national, and Tamil Nadu/Chennai regional developments.
   - 📈 **Market Agent**: Live quotes and narrative analysis for Commodities (Gold, Silver), Indian indices (NIFTY 50, SENSEX), and US Tech equities (NVIDIA, Google, Microsoft, Apple, Tesla).
   - 🤖 **AI & Tech Agent**: Tracks frontier AI labs, open-weight model releases, coding agents, and arXiv NLP preprints.
   - 🌤 **Weather Agent**: Real-time Chennai weather, precipitation probabilities, and commute advisories via Open-Meteo.
   - 🔬 **Research Agent**: Deep investigation agent that cross-checks sources and compiles structured analytical briefs.
   - 🔍 **Critic Agent**: Two-pass self-reflection loop that verifies Anti-Triviality, checks severe Chennai weather alerts, and auto-corrects drafts before email dispatch.
   - 🧠 **Agent Orchestrator**: Routes natural user intent across the agent mesh.
4. **Dense + Sparse Hybrid Engine & Two-Key Handshake**:
   - **Dual-Channel Checking**: Combines sparse lexical matching (exact entities, word boundaries) with a dense semantic vector space (domain prototypes: `b2b_saas`, `frontier_ai`, `academic_nlp`, `frontend_engineering`, `macro_markets`, `chennai_urgent`, `civic_trivial`). Runs on CPU in `< 0.02ms` with zero paid API calls ($0.00 spend).
   - **Two-Key Handshake**: Synthesis requires both a lexical key (regex word boundaries `\b(saas|crm|erp)\b`) AND a dense semantic key (`b2b_saas` affinity $\ge 0.15$ and rejection of `academic_nlp` $\ge 0.15$). Prevents substrings (`intERPretive` in legal NLP preprints) from triggering false B2B SaaS takeaways.
   - **Hybrid Deduplication & Hero Selection**: Merges paraphrased stories across outlets while preserving distinct events, and balances committee consensus with domain information leverage.
5. **Ultra-Fast Multi-Provider LLM Client (JSON-Mode + Pydantic Validation)**:
   - Supports **Groq** (`openai/gpt-oss-120b` → `llama-3.3-70b-versatile` → `llama-3.1-8b-instant`), **Cerebras** (`gpt-oss-120b` → `qwen-3.8-27b`), **Gemini** (`gemini-3.8-flash` → `gemini-3.5-flash-lite`), and **Hugging Face Unified Router** (`Qwen/Qwen3-32B` → `meta-llama/Llama-3.3-70B-Instruct` → `Qwen/Qwen2.5-72B-Instruct`).
   - Powers live 3-Judge Hero voting, batched story-specific takeaways, Causal Market Attribution, MTech 2-bullet distillation, and semantic Critic reflection via `generate_json()`, with 100% deterministic fallback when offline or without API keys ($0 spend).
6. **Multi-Modal Output Layer**:
   - **🎙️ Neural Voice Podcast**: Microsoft Edge Neural TTS (`edge-tts`) generates high-fidelity 2-minute MP3 executive podcasts without any API keys.
   - **💬 Interactive Telegram Bot**: Two-way conversational interface supporting `/brief`, `/hero`, `/market`, `/weather`, and freeform natural queries.
   - **📧 Email with Direct MP3 Podcast Attachment**: Responsive, mobile-tuned HTML briefs (fluid market cards, inline takeaway & delta badges) sent via SMTP with the 2–3 minute Edge-TTS generated audio podcast attached directly as an MP3 (`audio/mpeg`) for on-the-go listening.
   - **🌐 Cyber-HUD Web Dashboard**: Sci-fi Iron Man HUD interface with glowing telemetry ribbons, live weather card, visual orb visualizer, and briefing modal viewer.
7. **📈 Market Causal Attribution Engine ("Why It Moved")**:
   - Replaces raw price changes with causal explanations linking indices and commodities to macro drivers (e.g. *NIFTY 50 slipped to 25,144 pressured by IT sector de-rating following cautious global tech budget guidance; Gold surged on safe-haven capital flows*).
   - Detects and highlights high-materiality **Watchlist Corporate Triggers** (contract wins, quarterly earnings, dividends) without ticker spam.
8. **🧠 Information Entropy Pruning & Dynamic Sparsity (Zero-Filler Mandate)**:
   - Calibrated category significance thresholds prune quiet categories if candidates score below threshold ($S < \tau$), guaranteeing zero manufactured filler.
   - **Dynamic Attention Allocation** dynamically expands slots for breaking domain clusters (e.g. AI frontier release days receive up to 4 items) while keeping overall reading time bounded to 4–5 minutes.
9. **📚 Automated arXiv Ingestion & MTech 2-Bullet Guided Distillation**:
   - Ingests `cs.AI` and `cs.CL` preprints, cleans noise, tracks `arxiv_id`, and distills research into a strict 2-bullet schema: (1) *What Happened (Core algorithmic innovation)* + (2) *Why It Matters for MTech & AI engineering*.
10. **📊 Multi-Task QLoRA Alignment & Unsloth Training Pipeline**:
    - Tool (`scripts/export_training_data.py`) exports multi-task instruction pairs (Executive Synthesis, Causal Market Attribution, MTech 2-Bullet Distillation, Critic Self-Reflection) into **Alpaca**, **ShareGPT**, and **Unsloth (ChatML)** with `--min-score` quality filtering.
    - Includes ready-to-run Google Colab fine-tuning script (`scripts/train_qlora.py`) for 4-bit Unsloth training on a free T4 GPU.

---

## Directory Layout

```text
Friday 2.0/
├── friday/
│   ├── config.py              # Configuration, IST timezone, watchlists, RSS feeds, API keys
│   ├── app.py                 # Flask REST API server & Cloud Run entrypoint
│   ├── cli.py                 # Interactive terminal interface & job triggers
│   ├── bot/                   # Interactive Telegram Bot interface
│   │   ├── __init__.py
│   │   └── telegram_bot.py
│   ├── memory/                # SQLite engine, profile, state & diff tracking
│   │   ├── db.py
│   │   ├── profile.py
│   │   └── state.py
│   ├── tools/                 # Weather, Market (Gold/Silver), News RSS, Web Search tools
│   │   ├── weather.py
│   │   ├── market.py
│   │   ├── news_feeds.py
│   │   └── web_search.py
│   ├── agents/                # Orchestrator & specialized agents
│   │   ├── orchestrator.py
│   │   ├── news_agent.py
│   │   ├── market_agent.py
│   │   ├── ai_tech_agent.py
│   │   ├── weather_agent.py
│   │   └── research_agent.py
│   ├── relevance/             # Deduplication, multi-signal ranker & 3-Model Committee
│   │   ├── embeddings.py      # Hybrid Semantic Vector Engine (CPU dense prototypes)
│   │   ├── deduplicator.py    # Hybrid dense + sparse story deduplication
│   │   ├── ranker.py          # Multi-signal profile ranker & hero candidate pool
│   │   └── voting.py          # 3-Model Voting Committee (Mixture-of-Judges)
│   ├── synthesis/             # Briefing synthesizer, Critic loop & Difference Engine
│   │   ├── synthesizer.py     # Two-pass drafter + critic reflector
│   │   ├── schemas.py         # Pydantic guided decoding data models
│   │   └── difference_engine.py
│   ├── llm/                   # Multi-provider client (Groq, Cerebras, HF, Gemini)
│   │   ├── client.py
│   │   └── prompts.py
│   ├── outputs/               # Email service, Edge-TTS audio engine & voice
│   │   ├── email_service.py
│   │   ├── voice_engine.py
│   │   └── audio.py           # Neural voice podcast generator
│   ├── scheduler/             # Background runner
│   │   └── runner.py
│   └── web/                   # Cyber-HUD dashboard templates & static assets
│       ├── templates/index.html
│       └── static/css/style.css, js/app.js
├── scripts/
│   ├── export_training_data.py # Multi-task QLoRA instruction dataset exporter
│   └── train_qlora.py         # 4-bit Unsloth fine-tuning pipeline for Colab
├── tests/
│   ├── test_friday.py         # Core test suite
│   ├── test_phase3.py         # Phase 3 & 3-Model Committee test suite
│   ├── test_hybrid.py         # Dense + sparse hybrid engine test suite
│   ├── test_llm_improvements.py # LLM & algorithmic improvements test suite
│   └── test_email_audio.py    # Direct MP3 email attachment test suite
├── run_friday.py              # Local server launcher
├── Dockerfile                 # Cloud Run CPU container definition
├── requirements.txt           # Python dependencies (edge-tts, pydantic, etc.)
└── .env.example               # Environment variables template
```

---

## Quick Start (Local Run)

### 1. Start the Cyber-HUD Dashboard
```powershell
python run_friday.py
```
Open **`http://localhost:5000`** in your browser to access the full holographic control interface.

### 2. Run via CLI
```powershell
# Interactive voice/text terminal:
python -m friday.cli

# Trigger 10:00 IST Morning Briefing:
python -m friday.cli morning

# Trigger 19:00 IST Evening Difference Briefing:
python -m friday.cli evening

# Run Interactive Telegram Bot:
python -m friday.bot.telegram_bot

# Export QLoRA Fine-Tuning dataset:
python scripts/export_training_data.py --format alpaca

# Ask an ad-hoc question:
python -m friday.cli ask "What is happening in AI today?"

# Run complete test suites:
python -m unittest tests/test_friday.py
python -m unittest tests/test_phase3.py
python -m unittest tests/test_hybrid.py
python -m unittest tests/test_llm_improvements.py
python -m unittest tests/test_email_audio.py
```

---

## System Architecture & Reasoning Pipeline

```text
[ External Webhook (cron-job.org) / CLI / API ]
                      │
                      ▼
[ Ingestion & Telemetry Layer ]
  ├── NewsFeedTool (RSS + arXiv cs.AI / cs.CL parser)
  ├── MarketTool (NIFTY, SENSEX, S&P 500, NASDAQ, Gold, Silver)
  └── WeatherTool (Chennai Open-Meteo telemetry)
                      │
                      ▼
[ Hybrid Relevance & Sparsity Layer ]
  ├── StoryDeduplicator (Dense + Sparse Two-Key cosine merge)
  ├── RelevanceRanker (Information Entropy Pruning + Dynamic Attention)
  └── TopicVotingCommittee (3-Judge LLM + Heuristic Guardrails)
                      │
                      ▼
[ Synthesis, Causal Reasoning & Critic Layer ]
  ├── CausalAttributionEngine ("Why It Moved" + Corporate Triggers)
  ├── BriefingSynthesizer (Batched Takeaways + MTech 2-Bullet Distillation)
  ├── DifferenceEngine (Intraday Delta vs Morning State in friday.db)
  └── Agentic Critic Loop (Anti-Triviality + Weather + LLM Semantic Audit)
                      │
                      ▼
[ Multi-Tier LLMClient Failover ($0 Free Tier) ]
  1. Groq (openai/gpt-oss-120b → llama-3.3-70b-versatile → llama-3.1-8b-instant)
  2. Cerebras (gpt-oss-120b → qwen-3.8-27b)
  3. Gemini (gemini-3.8-flash → gemini-3.5-flash-lite)
  4. HF Unified Router (Qwen/Qwen3-32B → Llama-3.3-70B-Instruct → Qwen2.5-72B)
  5. Deterministic Analytical Fallback (Zero-crash guarantee)
                      │
                      ▼
[ Output Layer ]
  ├── EmailService (Responsive HTML + Direct MP3 Edge-TTS Attachment)
  ├── Cyber-HUD Web Dashboard & Telegram Bot
  └── QLoRA Training Data Exporter (Alpaca / ShareGPT / Unsloth)
```

---

## API Endpoints

| Endpoint | Method | Description |
|---|---|---|
| `/` | `GET` | Futuristic Web HUD Dashboard |
| `/api/chat` | `POST` | Conversational query (`{"query": "..."}`) |
| `/api/voice` | `POST` | Voice transcript input |
| `/jobs/morning-brief` | `POST` | Cloud Scheduler trigger for Morning Brief |
| `/jobs/evening-brief` | `POST` | Cloud Scheduler trigger for Evening Brief |
| `/api/research` | `POST` | Deep investigative research on a topic |
| `/api/telemetry/weather` | `GET` | Real-time Chennai weather & commute advisory |
| `/api/telemetry/market` | `GET` | Live Indian & US market watchlist quotes |
| `/api/briefings` | `GET` | List past briefings history |
| `/api/briefings/<id>` | `GET` | View briefing details and HTML render |

---

## Cloud Run Deployment (Serverless Production)

1. Build & submit container:
   ```bash
   gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/friday:v2
   ```
2. Deploy to Cloud Run CPU (scales to zero when idle):
   ```bash
   gcloud run deploy friday \
     --image gcr.io/YOUR_PROJECT_ID/friday:v2 \
     --platform managed \
     --region asia-south1 \
     --memory 512Mi \
     --cpu 1 \
     --allow-unauthenticated
   ```
3. Set up Google Cloud Scheduler for the 2 daily jobs:
   - **Morning Brief (10:00 IST)**:
     ```bash
     gcloud scheduler jobs create http friday-morning-brief \
       --schedule="0 10 * * *" \
       --time-zone="Asia/Kolkata" \
       --uri="https://YOUR_CLOUD_RUN_URL/jobs/morning-brief" \
       --http-method=POST
     ```
   - **Evening Diff Brief (19:00 IST)**:
     ```bash
     gcloud scheduler jobs create http friday-evening-brief \
       --schedule="0 19 * * *" \
       --time-zone="Asia/Kolkata" \
       --uri="https://YOUR_CLOUD_RUN_URL/jobs/evening-brief" \
       --http-method=POST
     ```
