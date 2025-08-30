#!/usr/bin/env python3
"""
CI Configuration Check Script

This script validates the CI configuration and runs basic checks locally
to ensure the GitHub Actions workflow will work correctly.
"""

import os
import subprocess
import sys
from pathlib import Path


def run_command(cmd, description):
    """Run a command and return success status."""
    print(f"🔍 {description}...")
    try:
        subprocess.run(cmd, shell=True, capture_output=True, text=True, check=True)
        print(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"   Command: {cmd}")
        print(f"   Error: {e.stderr}")
        return False


def check_file_exists(filepath, description):
    """Check if a file exists."""
    if Path(filepath).exists():
        print(f"✅ {description} - Found")
        return True
    else:
        print(f"❌ {description} - Missing")
        return False


def main():
    """Main CI check function."""
    print("🚀 Owlnest CI Configuration Check")
    print("=" * 50)

    # Check required files
    required_files = [
        (".github/workflows/ci.yml", "GitHub Actions CI workflow"),
        ("tox.ini", "Tox configuration"),
        (".pre-commit-config.yaml", "Pre-commit hooks configuration"),
        ("setup.cfg", "Project configuration"),
        ("pyproject.toml", "Build system configuration"),
    ]

    print("\n📁 Checking required files:")
    all_files_exist = all(check_file_exists(f, d) for f, d in required_files)

    # Check Python version
    print(f"\n🐍 Python version: {sys.version}")

    # Check if we're in a virtual environment
    in_venv = hasattr(sys, "real_prefix") or (
        hasattr(sys, "base_prefix") and sys.base_prefix != sys.prefix
    )
    print(f"🔧 Virtual environment: {'Yes' if in_venv else 'No'}")

    # Run basic checks
    print("\n🧪 Running basic checks:")

    # Platform-specific commands
    if os.name == "nt":  # Windows
        checks = [
            ("python -m pip list | findstr pytest", "Check if pytest is installed"),
            ("python -m pip list | findstr tox", "Check if tox is installed"),
            (
                "python -m pip list | findstr pre-commit",
                "Check if pre-commit is installed",
            ),
        ]
    else:  # Unix-like
        checks = [
            (
                "python -m pip list | grep -E '(pytest|tox|pre-commit)'",
                "Check if testing dependencies are installed",
            ),
        ]

    # Add owlnest import check
    checks.append(
        (
            "python -c \"import owlnest; print('Owlnest imported successfully')\"",
            "Check if owlnest can be imported",
        )
    )

    all_checks_passed = True
    for cmd, desc in checks:
        if not run_command(cmd, desc):
            all_checks_passed = False

    # Summary
    print("\n" + "=" * 50)
    if all_files_exist and all_checks_passed:
        print("🎉 All CI checks passed! Your setup is ready for GitHub Actions.")
        print("\nNext steps:")
        print("1. Push your changes to GitHub")
        print("2. Check the Actions tab to see the workflow run")
        print("3. Monitor the CI pipeline for any issues")
    else:
        print("⚠️  Some checks failed. Please fix the issues before pushing to GitHub.")
        if not all_files_exist:
            print("   - Missing required configuration files")
        if not all_checks_passed:
            print("   - Some commands failed to execute")
        print("\nTroubleshooting:")
        print("1. Install missing dependencies: pip install -e '.[testing]'")
        print("2. Activate your virtual environment")
        print("3. Check file paths and permissions")

    return 0 if all_files_exist and all_checks_passed else 1


if __name__ == "__main__":
    sys.exit(main())
