# FRIDAY 2.0 — Development Roadmap & TODO

**Core Focus:** High-leverage intelligence quality & frictionless email delivery (Telegram bot overhead eliminated).

---

## 📌 Active / Upcoming Priorities

### 1. 📈 Market Causal Attribution ("Why It Moved")
- [ ] **Causal Attribution Engine**: Replace static price/percentage changes with causal explanations (e.g., *"NIFTY slipped 1.2% pressured by IT sector following US rate guidance; Gold climbed 1.5% on safe-haven demand"*).
- [ ] **Personal Portfolio & Watchlist Deepening**: Allow defining exact personal holdings and watchlist tickers (equities, mutual funds, ETFs) in `.env` or config rather than generic large-caps.
- [ ] **Corporate Action & Earnings Alerts**: Highlight material triggers (earnings beats/misses, dividend announcements, management guidance) for watchlist stocks without ticker spam.

### 2. 📚 MTech & Frontier AI Research Radar
- [ ] **Automated arXiv / Open-Weights Ingestion**: Add automated scrapers for top papers in `cs.AI`, `cs.CL`, and Hugging Face trending models (agentic reasoning architectures, test-time compute, fine-tuning).
- [ ] **MTech Relevance Filter**: Condense breakthroughs into a strict 2-bullet takeaway: *"What happened"* + *"Why this matters for your MTech studies & AI engineering"*.
- [ ] **Dynamic Sparsity**: If no high-impact papers dropped that day, automatically omit the section rather than manufacturing filler content.

### 3. 🧑‍💻 Senior SDE & Engineering Career Radar
- [ ] **Frontend & Web Architecture Radar**: Filter practical shifts across React, Next.js, TypeScript tooling, and modern web performance.
- [ ] **AI-Assisted Software Engineering Trends**: Track real developer productivity tools, coding agents, and benchmark updates relevant to your daily engineering workflow.

### 4. 🎙️ High-Fidelity Audio Podcast in Email
- [ ] **Direct Email MP3 Attachment / Inline Audio Link**: Attach the Edge-TTS generated 3–4 minute neural audio summary (`.mp3`) directly to the morning email so you can listen on the go without visiting any dashboard or opening chat apps.

### 5. 📧 Email Formatting & Mobile Readability Tuning
- [ ] **Mobile-Optimized Email Layout**: Further refine the responsive HTML email template for flawless single-column reading on Gmail Android/iOS.
- [ ] **Inline Key Takeaway Badges**: Enhance the visual hierarchy of the "One Thing You Should Know" hero card and intraday deltas.

---

## ✅ Recently Completed
- [x] **Precision Scheduling Migration**: Switched from unreliable GitHub Actions internal cron to external webhook dispatch (`cron-job.org` at 9:00 AM & 6:00 PM IST) with zero runner delay.
- [x] **Time-Neutral Email Templates**: Removed all hardcoded time mentions (`10:00 IST`, `19:00 IST`, `09:00 IST`) from email titles, summaries, and HTML templates so briefs read naturally at any schedule.
- [x] **Staleness Guards & Dispatch Selectors**: Added protection in `briefings.yml` preventing delayed runs from executing out-of-date news or morphing into incorrect brief types.
- [x] **3-Model Voting Committee**: Implemented Mixture-of-Judges (Tech, Macro, Pragmatic) for "One Thing You Should Know" hero story selection.
- [x] **Dense + Sparse Hybrid Relevance Engine**: Two-Key Handshake ensuring zero category-template mislabeling.
