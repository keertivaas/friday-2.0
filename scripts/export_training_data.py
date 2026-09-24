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

# Add project root to path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from friday.config import DB_PATH, DATA_DIR
from friday.llm.prompts import SYSTEM_PROMPT

def export_briefing_dataset(output_path: Path, format_type: str = "alpaca") -> int:
    """Queries friday.db and exports instruction pairs."""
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
            instruction = (
                "Synthesize a 5-minute executive intelligence brief for a Senior Software Engineer "
                "and AI/ML researcher based in Chennai, India. Prioritize frontier AI releases, macroeconomics, "
                "engineering leverage, and actionable Chennai weather/transit conditions."
            )
            raw_input = f"Briefing Type: {r['type']} | Date: {r['created_at']}"
            output_text = r["summary"] or ""

            if format_type == "sharegpt":
                entry = {
                    "conversations": [
                        {"from": "system", "value": SYSTEM_PROMPT},
                        {"from": "human", "value": f"{instruction}\n\n{raw_input}"},
                        {"from": "gpt", "value": output_text}
                    ]
                }
            else:  # Alpaca format
                entry = {
                    "instruction": instruction,
                    "input": raw_input,
                    "output": output_text
                }
            f.write(json.dumps(entry) + "\n")
            count += 1

    print(f"[OK] Exported {count} instruction tuning samples to {output_path} ({format_type} format).")
    return count

def generate_synthetic_samples(output_path: Path, format_type: str = "alpaca") -> int:
    """Generates baseline high-signal instruction examples."""
    samples = [
        {
            "instruction": "Synthesize a morning executive intelligence brief for Keertivaas (Senior SDE, MTech AI in Chennai).",
            "input": "Candidate items: DeepSeek-V3 open weights released; NIFTY 50 pulls back 0.6%; Chennai IMD issues overcast advisory; React 19 Server Components benchmark.",
            "output": "10:00 IST Morning Brief: DeepSeek-V3 releases open weights matching closed frontier performance on SWE-bench. NIFTY 50 pulled back 0.6% on FII rebalancing. Overcast conditions in Chennai with minimal commute disruption."
        },
        {
            "instruction": "Run evening difference engine and detect material changes since 10:00 AM IST.",
            "input": "Morning state: DeepSeek-V3 top story. Evening state: Anthropic launches Claude 3.7 Sonnet hybrid reasoning model; Indian market closes down 140 pts.",
            "output": "19:00 IST Evening Brief: Anthropic launches Claude 3.7 Sonnet with hybrid instant and step-by-step reasoning. Indian indices closed down 140 points pressured by IT stocks. No severe evening rain in Chennai."
        }
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        for s in samples:
            if format_type == "sharegpt":
                entry = {
                    "conversations": [
                        {"from": "system", "value": SYSTEM_PROMPT},
                        {"from": "human", "value": f"{s['instruction']}\n\n{s['input']}"},
                        {"from": "gpt", "value": s["output"]}
                    ]
                }
            else:
                entry = s
            f.write(json.dumps(entry) + "\n")

    print(f"[OK] Generated {len(samples)} baseline samples to {output_path}.")
    return len(samples)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="FRIDAY 2.0 Dataset Exporter for QLoRA Fine-Tuning")
    parser.add_argument("--format", choices=["alpaca", "sharegpt"], default="alpaca", help="Dataset format")
    parser.add_argument("--output", default=str(DATA_DIR / "training_data.jsonl"), help="Output JSONL file")
    args = parser.parse_args()

    export_briefing_dataset(Path(args.output), format_type=args.format)
