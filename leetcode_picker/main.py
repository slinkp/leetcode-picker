#!/usr/bin/env python3
"""Main CLI entry point for leetcode-picker."""

import argparse
import sys

from .commands import (
    choose_problem,
    mark_complete,
    override_difficulty,
    review_problem,
    setup_auth,
    show_progress,
    show_progress_verbose,
    sync_submissions,
    list_grind75_completed_titles,  # add this
    refresh_problems,  # add this
)
from .scraper import STUDY_PLANS


def _normalize_difficulty(value: str) -> str:
    """Normalize difficulty from its first non-whitespace letter."""
    try:
        return {"e": "easy", "m": "medium", "h": "hard"}[value.strip().lower()[0]]
    except (IndexError, KeyError) as exc:
        raise argparse.ArgumentTypeError("difficulty must start with e, m, or h") from exc


def _normalize_study_plan(value: str) -> str:
    """Resolve an unambiguous substring to a study-plan name."""
    query = value.strip().lower()
    matches = [name for name in STUDY_PLANS if query and query in name]
    if len(matches) == 1:
        return matches[0]
    if not matches:
        raise argparse.ArgumentTypeError(
            "list must contain part of leetcode-75, grind75, or top-interview-150"
        )
    raise argparse.ArgumentTypeError(f"list is ambiguous; matches: {', '.join(matches)}")


def create_parser() -> argparse.ArgumentParser:
    """Create the main argument parser."""
    parser = argparse.ArgumentParser(
        prog="leetcode-picker",
        description="A CLI tool for picking random LeetCode problems and tracking progress",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Choose command
    choose_parser = subparsers.add_parser("choose", help="Pick a random unsolved problem")
    choose_parser.add_argument(
        "-d",
        "--difficulty",
        type=_normalize_difficulty,
        choices=["easy", "medium", "hard"],
        help="Filter by difficulty (easy/e, medium/med/m, hard/h)",
    )
    choose_parser.add_argument(
        "-l",
        "--list",
        "--study-plan",
        dest="study_plan",
        type=_normalize_study_plan,
        help="Filter by list (leetcode-75, grind75, top-interview-150, or substring)",
    )

    # Review command
    review_parser = subparsers.add_parser(
        "review", help="Pick a random previously solved problem"
    )
    review_parser.add_argument(
        "--weeks-ago",
        type=int,
        help="Only show problems solved at least N weeks ago",
    )
    review_parser.add_argument(
        "-d",
        "--difficulty",
        type=_normalize_difficulty,
        choices=["easy", "medium", "hard"],
        help="Filter by difficulty (easy/e, medium/med/m, hard/h)",
    )
    review_parser.add_argument(
        "-l",
        "--list",
        dest="study_plan",
        type=_normalize_study_plan,
        help="Filter by list (leetcode-75, grind75, top-interview-150, or substring)",
    )

    # Override difficulty command
    override_parser = subparsers.add_parser(
        "override-difficulty", help="Override difficulty level for a problem"
    )
    override_parser.add_argument("url", help="Problem URL")
    override_parser.add_argument(
        "difficulty",
        choices=["easy", "medium", "hard"],
        help="New difficulty level",
    )

    # Progress command
    progress_parser = subparsers.add_parser(
        "progress", help="Show progress on study plans"
    )
    progress_parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show checklist view (in plan order) with completion marks",
    )
    progress_parser.add_argument(
        "study_plan",
        nargs="?",
        choices=["leetcode-75", "top-interview-150", "grind75"],
        help="Optional: limit to a single study plan",
    )

    # Mark complete command
    mark_parser = subparsers.add_parser(
        "mark-complete", help="Mark a problem as completed"
    )
    mark_parser.add_argument("url", help="Problem URL")
    mark_parser.add_argument(
        "--date", help="Completion date (YYYY-MM-DD, default: today)"
    )

    # Grind75 completed command
    subparsers.add_parser(
        "grind75-completed",
        help="Show Grind75 checklist (✓ for completed) in order",
    )

    # Refresh command
    refresh_parser = subparsers.add_parser(
        "refresh",
        help="Force re-scrape study plans and update the local problem database",
    )
    refresh_parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Print verbose debug info while scraping (Grind75 only)",
    )

    # Auth setup command
    subparsers.add_parser("auth", help="Set up LeetCode authentication")

    # Sync command
    subparsers.add_parser("sync", help="Sync submission history from LeetCode")

    return parser


def main() -> int:
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return 1

    try:
        if args.command == "choose":
            choose_problem(args.difficulty, args.study_plan)
        elif args.command == "review":
            review_problem(args.weeks_ago, args.difficulty, args.study_plan)
        elif args.command == "override-difficulty":
            override_difficulty(args.url, args.difficulty)
        elif args.command == "progress":
            if getattr(args, "verbose", False):
                show_progress_verbose(getattr(args, "study_plan", None))
            else:
                show_progress()
        elif args.command == "mark-complete":
            mark_complete(args.url, args.date)
        elif args.command == "grind75-completed":
            list_grind75_completed_titles()
        elif args.command == "refresh":
            refresh_problems(args.verbose)
        elif args.command == "auth":
            setup_auth()
        elif args.command == "sync":
            sync_submissions()
        else:
            print(f"Unknown command: {args.command}", file=sys.stderr)
            return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
