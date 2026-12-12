#!/usr/bin/env python3
"""
🤱 MamaCare — Your Postpartum Wellness Companion
Main entry point with beautiful terminal UI.

Create AI Agents Championship 2026 | Society Agent — Healthcare
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.markdown import Markdown
from rich.align import Align
from companion import MamaCareCompanion

console = Console()


def print_banner():
    banner = """
[bold magenta]
  ╔══════════════════════════════════════════════════════════╗
  ║                                                          ║
  ║            🤱  M A M A C A R E  🤱                      ║
  ║                                                          ║
  ║      Your Postpartum Wellness Companion                  ║
  ║                                                          ║
  ║   "You're doing amazing, mama. Let me help you           ║
  ║    take care of yourself too."                           ║
  ║                                                          ║
  ╚══════════════════════════════════════════════════════════╝
[/bold magenta]"""
    console.print(banner)
    console.print(
        Panel(
            "[dim]Create AI Agents Championship 2026 | Society Agent — Healthcare\n"
            "Led by Dubai Chamber of Digital Economy[/dim]",
            border_style="dim magenta",
        )
    )
    console.print()


def print_response(text: str):
    """Print agent response in a styled panel."""
    console.print()
    console.print(
        Panel(
            text,
            border_style="magenta",
            padding=(1, 2),
            title="[bold magenta]💜 MamaCare[/bold magenta]",
            title_align="left",
        )
    )
    console.print()


def run_epds_flow(companion: MamaCareCompanion):
    """Interactive EPDS screening flow."""
    questions = [
        "I have been able to laugh and see the funny side of things",
        "I have looked forward with enjoyment to things",
        "I have blamed myself unnecessarily when things went wrong",
        "I have been anxious or worried for no good reason",
        "I have felt scared or panicky for no very good reason",
        "Things have been getting on top of me",
        "I have been so unhappy that I have had difficulty sleeping",
        "I have felt sad or miserable",
        "I have been so unhappy that I have been crying",
        "The thought of harming myself has occurred to me",
    ]

    options_normal = [
        "0 = As much as I always could",
        "1 = Not quite so much now",
        "2 = Definitely not so much now",
        "3 = Not at all",
    ]

    options_reverse = [
        "0 = No, not at all",
        "1 = Hardly ever",
        "2 = Yes, sometimes",
        "3 = Yes, very often",
    ]

    console.print(Panel(
        "[bold]📋 EPDS Screening[/bold]\n\n"
        "Think about how you've felt in the [bold]PAST 7 DAYS[/bold], not just today.\n"
        "Rate each statement from 0-3.\n\n"
        "💜 There are no wrong answers. This is for YOU.",
        border_style="magenta",
        padding=(1, 2),
    ))

    answers = []
    for i, q in enumerate(questions):
        opts = options_normal if i < 2 else options_reverse
        console.print(f"\n[bold magenta]Question {i+1}/10:[/bold magenta] {q}")
        for opt in opts:
            console.print(f"  [dim]{opt}[/dim]")

        while True:
            try:
                val = console.input("[magenta]Your answer (0-3): [/magenta]")
                val = int(val.strip())
                if 0 <= val <= 3:
                    answers.append(val)
                    break
                console.print("[red]Please enter 0, 1, 2, or 3[/red]")
            except (ValueError, KeyboardInterrupt):
                console.print("[red]Please enter a number 0-3[/red]")

    # Process results
    screening = companion.tracker.log_epds(answers)
    result = companion.engine.interpret_epds(screening)

    response = (
        f"📋 EPDS Results\n"
        f"{'=' * 42}\n\n"
        f"Score: {result['score']}/30\n"
        f"Risk Level: {result['risk_level'].upper()}\n\n"
        f"{result['interpretation']}\n\n"
        f"📌 Recommendation:\n{result['recommendation']}\n\n"
        f"{'─' * 42}\n"
        f"⚕️ IMPORTANT: This is a screening tool, NOT a diagnosis.\n"
        f"Always share results with your healthcare provider."
    )
    print_response(response)


def main():
    print_banner()

    companion = MamaCareCompanion()

    # Initial greeting
    greeting = companion.process("hello")
    print_response(greeting)

    # Main loop
    while True:
        try:
            user_input = console.input("[bold magenta]You 💬 [/bold magenta]").strip()

            if not user_input:
                continue

            if user_input.lower() in ["quit", "exit", "bye", "goodbye"]:
                name = companion._mom_name()
                print_response(
                    f"Goodnight, {name}. 🌙\n\n"
                    f"Remember:\n"
                    f"  💜 You are doing enough.\n"
                    f"  💜 You are enough.\n"
                    f"  💜 Your baby is lucky to have you.\n\n"
                    f"I'll be here whenever you need me. Sweet dreams, mama."
                )
                break

            # Special flows
            if user_input.lower() in ["epds start", "start epds", "take screening"]:
                run_epds_flow(companion)
                continue

            # Normal processing
            response = companion.process(user_input)
            print_response(response)

        except KeyboardInterrupt:
            console.print("\n")
            print_response("Take care, mama. I'm always here when you need me. 💜")
            break
        except EOFError:
            break
        except Exception as e:
            console.print(f"[red]Oops, something went wrong: {e}[/red]")
            console.print("[dim]But I'm still here! Try again. 💜[/dim]")


if __name__ == "__main__":
    main()
