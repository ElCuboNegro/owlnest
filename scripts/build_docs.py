#!/usr/bin/env python3
"""
Documentation Build Script

This script builds the project documentation and checks for any build errors.
It can be used by pre-commit hooks and tox to ensure documentation is always buildable.
"""

import os
import subprocess
import sys
from pathlib import Path


def build_docs():
    """Build the documentation using Sphinx."""
    # Get the project root directory
    project_root = Path(__file__).parent.parent
    docs_dir = project_root / "docs"

    if not docs_dir.exists():
        print("ERROR: Documentation directory not found")
        return False

    # Change to docs directory
    os.chdir(docs_dir)

    print("Building documentation...")

    try:
        # Clean previous builds
        print("   Cleaning previous builds...")
        subprocess.run(
            [
                "python",
                "-c",
                "import shutil; shutil.rmtree('_build', ignore_errors=True)",
            ],
            check=True,
            capture_output=True,
        )

        # Build HTML documentation
        print("   Building HTML documentation...")
        result = subprocess.run(
            ["sphinx-build", "-b", "html", "-d", "_build/doctrees", ".", "_build/html"],
            check=True,
            capture_output=True,
            text=True,
        )

        print("SUCCESS: Documentation built successfully!")

        # Check for warnings
        if "warning" in result.stdout.lower():
            print("WARNING: Documentation built with warnings:")
            for line in result.stdout.split("\n"):
                if "warning" in line.lower():
                    print(f"   {line.strip()}")

        return True

    except subprocess.CalledProcessError as e:
        print("ERROR: Documentation build failed!")
        print(f"   Error: {e}")
        if e.stdout:
            print(f"   stdout: {e.stdout}")
        if e.stderr:
            print(f"   stderr: {e.stderr}")
        return False
    except Exception as e:
        print(f"ERROR: Unexpected error building documentation: {e}")
        return False


def main():
    """Main function."""
    success = build_docs()
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
