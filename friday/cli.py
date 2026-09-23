"""
FRIDAY 2.0 - Command Line Interface
Interact with FRIDAY directly via terminal or trigger scheduled briefs.
"""

import sys
import argparse
from friday.agents.orchestrator import AgentOrchestrator
from friday.outputs.voice_engine import VoiceEngine
from friday.memory.state import SystemStateManager
from friday.config import USER_NAME

def main():
    parser = argparse.ArgumentParser(description="FRIDAY 2.0 CLI Interface")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Command: morning
    subparsers.add_parser("morning", help="Execute 09:00 IST Morning Briefing")

    # Command: evening
    subparsers.add_parser("evening", help="Execute 19:00 IST Evening Diff Briefing")

    # Command: ask
    ask_parser = subparsers.add_parser("ask", help="Query FRIDAY directly")
    ask_parser.add_argument("query", type=str, help="Question or instruction for FRIDAY")
    ask_parser.add_argument("--voice", action="store_true", help="Speak response using local TTS")

    # Command: interactive
    subparsers.add_parser("interactive", help="Start continuous interactive terminal mode")

    args = parser.parse_args()

    if args.command == "morning":
        print(f"[*] Initiating Morning Brief for {USER_NAME}...")
        brief = AgentOrchestrator.run_morning_brief()
        print("\n" + "="*60)
        print(brief["title"])
        print("="*60)
        print(f"\nSummary:\n{brief['summary']}")
        print(f"\nStories Curated: {len(brief.get('stories', []))}")
        for idx, s in enumerate(brief.get("stories", []), 1):
            print(f"\n{idx}. {s['title']} ({s['primary_source']})")
            print(f"   Why it matters: {s.get('why_it_matters')}")
        print("\n[+] Briefing saved to database.")

    elif args.command == "evening":
        print(f"[*] Initiating Evening Difference Brief for {USER_NAME}...")
        brief = AgentOrchestrator.run_evening_brief()
        print("\n" + "="*60)
        print(brief["title"])
        print("="*60)
        print(f"\nDifference Summary:\n{brief['summary']}")
        print(f"\nStories Curated: {len(brief.get('stories', []))}")
        for idx, s in enumerate(brief.get("stories", []), 1):
            print(f"\n{idx}. {s['title']} ({s['primary_source']})")
            print(f"   Why it matters: {s.get('why_it_matters')}")
        print("\n[+] Briefing saved to database.")

    elif args.command == "ask":
        res = AgentOrchestrator.process_query(args.query)
        print("\n" + "-"*50)
        print(f"Agent: {res.get('agent', 'FRIDAY')}")
        print("-"*50)
        print(res.get("response"))
        if args.voice:
            VoiceEngine.speak_async(res.get("speech_text", res.get("response")))

    else:
        # Default: interactive mode
        print("\n" + "="*50)
        print(f"  F.R.I.D.A.Y. 2.0  //  ONLINE  [User: {USER_NAME}]")
        print("  Type 'exit' to quit, 'morning' for morning brief, 'evening' for evening diff")
        print("="*50 + "\n")

        while True:
            try:
                user_input = input(f"\n{USER_NAME} > ").strip()
                if not user_input:
                    continue
                if user_input.lower() in ("exit", "quit", "q"):
                    print("\nFRIDAY going into standby mode. Goodbye.\n")
                    break

                res = AgentOrchestrator.process_query(user_input)
                print(f"\nFRIDAY [{res.get('agent', 'Core')}]:\n{res.get('response')}")
            except (KeyboardInterrupt, EOFError):
                print("\n\nStandby mode engaged.")
                break

if __name__ == "__main__":
    main()
