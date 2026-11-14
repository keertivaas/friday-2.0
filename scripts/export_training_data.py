"""
FRIDAY 2.0 - QLoRA Training Data Exporter
Extracts historical briefings from friday.db and converts them into
instruction-tuning datasets (Alpaca & ShareGPT formats) for fine-tuning
open-source LLMs (Llama-3.2-3B, Qwen2.5-7B) in Google Colab or locally.
"""

import sys
import json
import sqlite3
import argparse
from pathlib import Path
from typing import Dict, Any, List, Optional

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from friday.config import DB_PATH, DATA_DIR
from friday.llm.prompts import SYSTEM_PROMPT

def format_entry(instruction: str, input_text: str, output_text: str, format_type: str) -> Dict[str, Any]:
    """Formats an instruction pair into the requested dataset format."""
    if format_type == "sharegpt":
        return {
            "conversations": [
                {"from": "system", "value": SYSTEM_PROMPT},
                {"from": "human", "value": f"{instruction}\n\n{input_text}".strip()},
                {"from": "gpt", "value": output_text}
            ]
        }
    elif format_type == "unsloth":
        return {
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": f"{instruction}\n\n{input_text}".strip()},
                {"role": "assistant", "content": output_text}
            ]
        }
    else:  # Alpaca format
        return {
            "instruction": instruction,
            "input": input_text,
            "output": output_text
        }

def export_briefing_dataset(output_path: Path, format_type: str = "alpaca", min_score: float = 8.0) -> int:
    """
    Queries friday.db and exports multi-task instruction pairs:
    1. Full executive briefing synthesis
    2. Causal Market Attribution ('Why It Moved')
    3. MTech 2-Bullet Guided Distillation
    4. Critic Agent Self-Reflection
    """
    if not DB_PATH.exists():
        print(f"[!] Database not found at {DB_PATH}. Generating synthetic sample data for demonstration.")
        return generate_synthetic_samples(output_path, format_type)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("SELECT id, type, summary, content_json, created_at FROM briefings ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("[!] No briefings in database yet. Generating baseline dataset samples.")
        return generate_synthetic_samples(output_path, format_type)

    count = 0
    with open(output_path, "w", encoding="utf-8") as f:
        for r in rows:
            data = {}
            if r["content_json"]:
                try:
                    data = json.loads(r["content_json"])
                except Exception:
                    data = {}

            # Quality Filter: check critic score if available
            critic = data.get("critic_evaluation", {})
            if critic and critic.get("score", 10.0) < min_score:
                continue

            # Task 1: Full Executive Briefing Synthesis
            instruction_brief = (
                "Synthesize a 5-minute executive intelligence brief for a Senior Software Engineer "
                "and AI/ML researcher based in Chennai, India. Prioritize frontier AI releases, macroeconomics, "
                "engineering leverage, and actionable Chennai weather/transit conditions."
            )
            raw_input_brief = f"Briefing Type: {r['type']} | Date: {r['created_at']}"
            output_brief = r["summary"] or ""
            if output_brief:
                f.write(json.dumps(format_entry(instruction_brief, raw_input_brief, output_brief, format_type)) + "\n")
                count += 1

            # Task 2: Causal Market Attribution
            market = data.get("market", {})
            if market and market.get("narrative"):
                instruction_market = (
                    "Analyze the following price movements and financial headlines to synthesize "
                    "a causal market explanation ('Why It Moved') without ticker spam."
                )
                quotes_summary = f"India: {market.get('summary', '')}"
                input_market = f"Market Quotes & Overview:\n{quotes_summary}"
                output_market = market.get("narrative")
                f.write(json.dumps(format_entry(instruction_market, input_market, output_market, format_type)) + "\n")
                count += 1

            # Task 3: MTech 2-Bullet Distillation
            sections = data.get("sections", {})
            mtech_items = sections.get("mtech", [])
            for mt in mtech_items:
                instruction_mtech = (
                    "Distill this arXiv research paper into a strict 2-bullet format: "
                    "(1) What happened (core algorithmic contribution) and "
                    "(2) Why this matters for MTech AI coursework and software engineering."
                )
                input_mtech = f"Title: {mt.get('title')}\nAbstract: {mt.get('summary')}"
                dist = mt.get("distillation", {})
                wh = dist.get("what_happened", mt.get("summary", ""))
                wm = dist.get("why_it_matters", mt.get("why_it_matters", ""))
                output_mtech = f"• What Happened: {wh}\n• Why It Matters for MTech: {wm}"
                f.write(json.dumps(format_entry(instruction_mtech, input_mtech, output_mtech, format_type)) + "\n")
                count += 1

            # Task 4: Critic Self-Reflection Pair
            if critic and critic.get("suggested_edits"):
                instruction_critic = (
                    "Review this drafted executive intelligence briefing for anti-triviality, "
                    "commute weather severity, and non-generic takeaway substance."
                )
                input_critic = f"Draft Summary: {output_brief}"
                output_critic = f"Score: {critic.get('score')}/10 | Critique: {critic.get('critique')} | Approved: {critic.get('is_approved')}"
                f.write(json.dumps(format_entry(instruction_critic, input_critic, output_critic, format_type)) + "\n")
                count += 1

    print(f"[OK] Exported {count} instruction tuning samples to {output_path} ({format_type} format).")
    return count

def generate_synthetic_samples(output_path: Path, format_type: str = "alpaca") -> int:
    """Generates baseline high-signal instruction examples across all 4 tasks."""
    samples = [
        {
            "instruction": "Synthesize a morning executive intelligence brief for Keertivaas (Senior SDE, MTech AI in Chennai).",
            "input": "Candidate items: DeepSeek-V3 open weights released; NIFTY 50 pulls back 0.6%; Chennai IMD issues overcast advisory; React 19 Server Components benchmark.",
            "output": "Morning Executive Brief: DeepSeek-V3 releases open weights matching closed frontier performance on SWE-bench. NIFTY 50 pulled back 0.6% on FII rebalancing. Overcast conditions in Chennai with minimal commute disruption."
        },
        {
            "instruction": "Analyze the following price movements and financial headlines to synthesize a causal market explanation ('Why It Moved') without ticker spam.",
            "input": "Data: NIFTY 50 -0.61%, TCS -1.43%, Gold $3886 (+0.03%), S&P 500 -0.40%, NVIDIA -2.01%. Headlines: IT firms report cautious client tech budgets; Treasury yields firm.",
            "output": "NIFTY 50 slipped to 25144.3 (-0.61%) pressured by IT sector de-rating following cautious global tech spend expectations (Key mover: TCS at Rs. 2407.5, -1.43%). Precious metals held steady balancing currency fluctuations. S&P 500 slipped to 7561.67 (-0.40%) pressured by benchmark Treasury yields and profit-taking in high-multiple tech."
        },
        {
            "instruction": "Distill this arXiv research paper into a strict 2-bullet format: (1) What happened (core algorithmic contribution) and (2) Why this matters for MTech AI coursework and software engineering.",
            "input": "Title: Classifying Interpretive Canons at the Sentence Level: A Benchmark from the German Federal Constitutional Court\nAbstract: Judicial reasoning remains challenging for LLMs. This paper contributes a sentence-level benchmark evaluating LLM ability to classify interpretive canons.",
            "output": "• What Happened: Introduces a sentence-level benchmark evaluating LLM interpretive canons under German Constitutional Court standards.\n• Why It Matters for MTech: Key academic research signal: establishes structured empirical evaluation benchmarks relevant to your NLP and conversational AI coursework."
        },
        {
            "instruction": "Review this drafted executive intelligence briefing for anti-triviality, commute weather severity, and non-generic takeaway substance.",
            "input": "Draft Hero: Local municipal pond beautification and flower show inaugurated in Chennai.",
            "output": "Score: 8.0/10 | Critique: Critic flagged and resolved: Hero Card contained trivial civic item: 'pond' | Approved: True (Auto-promoted frontier AI release to Hero Card)."
        }
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        for s in samples:
            f.write(json.dumps(format_entry(s["instruction"], s["input"], s["output"], format_type)) + "\n")

    print(f"[OK] Generated {len(samples)} multi-task baseline samples to {output_path} ({format_type} format).")
    return len(samples)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FRIDAY 2.0 Dataset Exporter for QLoRA Fine-Tuning")
    parser.add_argument("--format", choices=["alpaca", "sharegpt", "unsloth"], default="alpaca", help="Dataset format")
    parser.add_argument("--min-score", type=float, default=8.0, help="Minimum critic score filter")
    parser.add_argument("--output", default=str(DATA_DIR / "training_data.jsonl"), help="Output JSONL file")
    args = parser.parse_args()

    export_briefing_dataset(Path(args.output), format_type=args.format, min_score=args.min_score)
