# FRIDAY 2.0 — Development Roadmap & TODO

**Core Focus:** High-leverage intelligence quality & frictionless email delivery (Telegram bot overhead eliminated).

---

## 📌 Active / Upcoming Priorities

### 1. 💼 Personal Holdings Deepening (Deferred)
- [ ] **Personal Portfolio Tracking**: Deferred until personal portfolio fetching mechanism/broker API is configured by Keertivaas.

---

## ✅ Recently Completed
- [x] **Email Formatting & Mobile Gmail Tuning**:
  - Replaced the fixed 4-column market `<table>` in `friday/synthesis/synthesizer.py` with fluid `.market-card` blocks (4-up on desktop, clean 2x2 on narrow mobile viewports with zero clipping) and added a responsive `@media (max-width: 600px)` stylesheet + fluid header badge wrapping.
  - Added inline Hero category & `🎯 The Bottom Line` badges, `+N NEW` Intraday Delta badges, `Takeaway` pills, and Engineering track badges.
- [x] **Senior SDE & Engineering Career Radar**:
  - Upgraded `RSS_FEEDS["engineering"]` in `friday/config.py` from unvetted `hnrss/newest` to vetted frontpage feeds covering React/Next.js/TypeScript/Vite/Turbopack and AI-assisted software engineering (Claude Code, Cursor, Copilot, SWE-bench).
  - Added `ai_swe_engineering` semantic vector prototype (`friday/relevance/embeddings.py`), `ENGINEERING_NOISE_PATTERNS` job/tutorial filtering, and `classify_engineering_track()` tagging (`Frontend & Web Arch`, `AI-Assisted SWE`, `Systems & DevTooling`) in `friday/relevance/ranker.py`.
- [x] **Reasoning-Class LLM Upgrade & Structured JSON Pipeline**:
  - Upgraded default free-tier models in `friday/config.py` (`openai/gpt-oss-120b` + `llama-3.3-70b-versatile` on Groq, `gpt-oss-120b` + `qwen-3.8-27b` on Cerebras, `gemini-3.8-flash` + `gemini-3.5-flash-lite` on Gemini, and `Qwen/Qwen3-32B` + `Llama-3.3-70B-Instruct` on HF Unified Router `router.huggingface.co/v1`).
  - Added `LLMClient.generate_raw()` and `LLMClient.generate_json()` with native JSON mode, `<think>`/fence stripping, Pydantic schema validation, and automatic model failover.
  - Wired live LLM reasoning (with 100% deterministic fallback) into 3-Judge Hero voting (`voting.py`), single-call batched story takeaways (`enrich_batch_why_it_matters`), Causal Market Attribution (`market.py`), MTech 2-bullet distillation, and LLM Semantic Critic reflection across both Morning and Evening briefs.
  - Passed `GROQ_API_KEY`, `CEREBRAS_API_KEY`, `GEMINI_API_KEY`, and `HF_TOKEN` into `.github/workflows/briefings.yml`.
- [x] **Direct Email MP3 Audio Podcast Attachment**:
  - Wired `EmailService.send_briefing()` to construct standard MIME `multipart/mixed` containers embedding the Edge-TTS generated audio podcast (`.mp3`) as a base64 encoded audio attachment (`audio/mpeg`).
  - Updated `AgentOrchestrator` to automatically synthesize the 2–3 minute neural voice podcast on dispatch and attach it to both morning and evening briefings with zero-blocking failure tolerance.
  - Added visual indicator badge (`🎙️ MP3 Attached`) to the email header for immediate mobile awareness.
- [x] **Market Causal Attribution Engine ("Why It Moved")**:
  - Replaced static price percentages with sector-weighted and LLM causal explanations (e.g. *NIFTY dragged by IT sector de-rating following cautious global tech budgets; Gold boosted by safe-haven capital flows*).
  - Added material **Corporate Triggers & Watchlist Earnings alerts** (contract wins, dividend declarations, quarterly results) without ticker spam.
  - Implemented `MarketCausalAttributionSchema` in `friday/synthesis/schemas.py` and `CausalAttributionEngine` in `friday/tools/market.py`.
- [x] **Information Entropy Pruning & Dynamic Sparsity (Zero-Filler Mandate)**:
  - Algorithmically prunes quiet categories if candidates score below calibrated sparsity thresholds ($S < \tau$), guaranteeing zero manufactured filler.
  - Implemented **Dynamic Attention Allocation**: dynamically expands slots for breaking domain clusters (e.g., AI frontier release days receive up to 4 items) while bounding overall read time to 4–5 minutes.
- [x] **arXiv Radar & MTech 2-Bullet Guided Distillation**:
  - Automated parsing and ingestion of arXiv (`cs.AI`, `cs.CL`) preprints with clean title extraction and `arxiv_id` tracking.
  - Enforced structured 2-bullet guided distillation schema: (1) *What Happened (Core algorithmic innovation)* + (2) *Why It Matters for MTech & AI engineering*.
  - Rendered dedicated high-contrast MTech cards in HTML emails with arXiv badges.
- [x] **Multi-Task QLoRA Alignment & Training Data Exporter**:
  - Enhanced `scripts/export_training_data.py` to export 4 distinct task pairs: Executive Synthesis, Causal Market Attribution, MTech 2-Bullet Distillation, and Critic Agent Self-Reflection.
  - Added native support for **Alpaca**, **ShareGPT**, and **Unsloth (ChatML)** dataset formats with `--min-score` quality filtering.
  - Added `scripts/train_qlora.py` with ready-to-run Unsloth / Hugging Face SFTTrainer pipeline for Google Colab T4 fine-tuning.
- [x] **Precision Scheduling Migration**: Switched from unreliable GitHub Actions internal cron to external webhook dispatch (`cron-job.org` at 9:00 AM & 6:00 PM IST) with zero runner delay.
- [x] **Time-Neutral Email Templates**: Removed all hardcoded time mentions (`10:00 IST`, `19:00 IST`, `09:00 IST`) from email titles, summaries, and HTML templates so briefs read naturally at any schedule.
- [x] **Staleness Guards & Dispatch Selectors**: Added protection in `briefings.yml` preventing delayed runs from executing out-of-date news or morphing into incorrect brief types.
- [x] **3-Model Voting Committee**: Implemented Mixture-of-Judges (Tech, Macro, Pragmatic) for "One Thing You Should Know" hero story selection.
- [x] **Dense + Sparse Hybrid Relevance Engine**: Two-Key Handshake ensuring zero category-template mislabeling.
