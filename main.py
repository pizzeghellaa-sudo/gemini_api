#!/usr/bin/env python3
"""
Gemini API Billing & Cost Investigation Tool

Evaluates five claims about Gemini API and Google Cloud billing
against official Google documentation. Prints a structured verdict report.

Usage:
    python main.py
    GEMINI_API_KEY=your_key python main.py
"""

from __future__ import annotations

import os
import sys
import textwrap
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional


# ─── Section 1: Config ───────────────────────────────────────────────────────


def load_api_key() -> Optional[str]:
    """Read GEMINI_API_KEY or GOOGLE_API_KEY from environment variables."""
    return os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY") or None


def ask_api_key_source() -> Optional[str]:
    """Interactively prompt user to choose API key source. Returns key or None."""
    print("\nAPI Key Configuration:")
    print("  1) Use environment variable (GEMINI_API_KEY / GOOGLE_API_KEY)")
    print("  2) Enter key manually")
    print("  3) Continue without key (docs-only mode)")

    while True:
        choice = input("Choice [1-3]: ").strip()
        if choice == "1":
            key = load_api_key()
            if key:
                masked = key[:6] + "..." + key[-4:] if len(key) > 10 else "***"
                print(f"  API key loaded: {masked}")
                return key
            print("  No key found in environment variables.")
            return None
        elif choice == "2":
            key = input("  Enter API key: ").strip()
            return key if key else None
        elif choice == "3":
            return None
        else:
            print("  Invalid choice. Enter 1, 2, or 3.")


# ─── Section 2: Data Models ──────────────────────────────────────────────────

class Verdict(Enum):
    VERIFIED = "VERIFIED"
    PARTIALLY_VERIFIED = "PARTIALLY VERIFIED"
    NOT_VERIFIED = "NOT VERIFIED"
    NOT_SUPPORTED = "NOT SUPPORTED BY OFFICIAL DOCS"


@dataclass
class Source:
    url: str
    description: str


@dataclass
class VerificationResult:
    claim_id: int
    claim_text: str
    verdict: Verdict
    reasoning: str
    sources: list[Source]
    notes: str = ""


@dataclass
class ApiCheckResult:
    capability: str
    supported: bool
    details: str
    error: Optional[str] = None
# ─── Section 3: Verification Engine ──────────────────────────────────────────
# ─── Section 4: Gemini API Capability Check ──────────────────────────────────
# ─── Section 5: Report Printer ───────────────────────────────────────────────
# ─── Section 6: CLI ──────────────────────────────────────────────────────────


def main() -> None:
    """Entry point — implemented in Task 8."""
    pass


if __name__ == "__main__":
    main()
