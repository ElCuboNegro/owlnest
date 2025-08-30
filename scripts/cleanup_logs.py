#!/usr/bin/env python3
"""
Script to clean up old log files, keeping only the last N executions.

Usage:
    python scripts/cleanup_logs.py [--max-executions N] [--log-dir DIR]
"""

import argparse
import os
import sys

from owlnest.logging_config import cleanup_old_logs

# Add the parent directory to the path so we can import owlnest modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def main():
    parser = argparse.ArgumentParser(
        description="Clean up old log files, keeping only the last N executions"
    )
    parser.add_argument(
        "--max-executions",
        type=int,
        default=3,
        help="Maximum number of executions to keep (default: 3)",
    )
    parser.add_argument(
        "--log-dir",
        type=str,
        default="logs",
        help="Directory containing log files (default: logs)",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show what would be deleted without actually deleting",
    )

    args = parser.parse_args()

    print(f"Cleaning up logs in '{args.log_dir}'")
    print(f"Keeping last {args.max_executions} executions")

    if args.dry_run:
        print("DRY RUN MODE - No files will be deleted")

    cleanup_old_logs(args.log_dir, args.max_executions, args.dry_run)
    print("Cleanup completed!")


if __name__ == "__main__":
    main()
