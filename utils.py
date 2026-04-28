"""
utils.py
--------
Display formatting, colour output, and file-based logging helpers.

Colour support requires the ``colorama`` package.  If it is not installed
the module falls back gracefully to plain-text output — nothing breaks.

Project : PRJN26-090 — Secure Decentralized Data Storage for Supply Chain
"""

import logging
import os
import sys
from datetime import datetime
from typing import TYPE_CHECKING, Optional, Tuple

if TYPE_CHECKING:
    from blockchain import Block, Blockchain

# ======================================================================
# Colour setup (optional dependency)
# ======================================================================

try:
    from colorama import Fore, Style, init as colorama_init

    colorama_init(autoreset=True)
    _COLOR_AVAILABLE = True
except ImportError:
    _COLOR_AVAILABLE = False

    class _FallbackColor:
        """No-op colour stub used when colorama is not installed."""

        def __getattr__(self, _: str) -> str:
            return ""

    Fore = _FallbackColor()   # type: ignore[assignment]
    Style = _FallbackColor()  # type: ignore[assignment]


# ======================================================================
# Logging setup
# ======================================================================

LOG_FILE = os.path.join(os.path.dirname(__file__), "chain_log.txt")

_logger = logging.getLogger("supply_chain_blockchain")
_logger.setLevel(logging.DEBUG)

_file_handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
_file_handler.setLevel(logging.DEBUG)
_file_handler.setFormatter(
    logging.Formatter("%(asctime)s | %(levelname)-8s | %(message)s",
                      datefmt="%Y-%m-%d %H:%M:%S")
)
_logger.addHandler(_file_handler)


def log_action(message: str, level: str = "info") -> None:
    """
    Write a message to ``chain_log.txt`` with a timestamp.

    Parameters
    ----------
    message : str
        Human-readable description of the action performed.
    level : str
        Logging level: ``"info"``, ``"warning"``, or ``"error"``.
    """
    method = getattr(_logger, level.lower(), _logger.info)
    method(message)


# ======================================================================
# Colour / style helpers
# ======================================================================

def _c(text: str, colour: str) -> str:
    """Wrap *text* in a colorama colour code (if available)."""
    if _COLOR_AVAILABLE:
        return f"{colour}{text}{Style.RESET_ALL}"
    return text


def green(text: str) -> str:
    """Return *text* styled in green."""
    return _c(text, Fore.GREEN)


def red(text: str) -> str:
    """Return *text* styled in red."""
    return _c(text, Fore.RED)


def yellow(text: str) -> str:
    """Return *text* styled in yellow."""
    return _c(text, Fore.YELLOW)


def cyan(text: str) -> str:
    """Return *text* styled in cyan."""
    return _c(text, Fore.CYAN)


def bold(text: str) -> str:
    """Return *text* in bold (bright) style."""
    if _COLOR_AVAILABLE:
        return f"{Style.BRIGHT}{text}{Style.RESET_ALL}"
    return text


# ======================================================================
# Block display helpers
# ======================================================================

_SEPARATOR = "=" * 72
_THIN_SEP  = "-" * 72


def _hash_short(h: str) -> str:
    """Return the first 16 characters of a hash for compact display."""
    return h[:16] + "..."


def format_block_summary(block: "Block", valid: Optional[bool] = None) -> str:
    """
    Return a one-line summary string for a block, used in chain listings.

    Parameters
    ----------
    block : Block
    valid : bool or None
        If provided, a validity indicator is appended (green ✓ or red ✗).
    """
    status_label = block.data.get("status", "N/A").upper()
    product = block.data.get("product_name", "N/A")

    validity_str = ""
    if valid is True:
        validity_str = "  " + green("[VALID]")
    elif valid is False:
        validity_str = "  " + red("[INVALID]")

    return (
        f"  Block #{bold(str(block.index)):>3}  "
        f"| {cyan(status_label):<24} "
        f"| {product:<20} "
        f"| hash: {yellow(_hash_short(block.hash))}"
        f"{validity_str}"
    )


def format_block_detail(block: "Block") -> str:
    """
    Return a fully detailed multi-line string representation of a block.

    Parameters
    ----------
    block : Block

    Returns
    -------
    str
        Formatted string ready to print to stdout.
    """
    lines = [
        bold(_SEPARATOR),
        bold(f"  BLOCK #{block.index}"),
        _THIN_SEP,
        f"  Timestamp      : {block.timestamp}",
        "",
        bold("  Supply Chain Data"),
        f"    Product      : {block.data.get('product_name', 'N/A')}",
        f"    Status       : {cyan(block.data.get('status', 'N/A').upper())}",
        f"    Origin       : {block.data.get('origin', 'N/A')}",
        f"    Destination  : {block.data.get('destination', 'N/A')}",
        f"    Quantity     : {block.data.get('quantity', 'N/A')} units",
        f"    Handler      : {block.data.get('handler', 'N/A')}",
        f"    Notes        : {block.data.get('notes', '')}",
        "",
        bold("  Cryptographic Links"),
        f"    Prev Hash    : {yellow(block.previous_hash)}",
        f"    Block Hash   : {green(block.hash)}",
        bold(_SEPARATOR),
    ]
    return "\n".join(lines)


def print_chain(blockchain: "Blockchain") -> None:
    """
    Pretty-print every block in the blockchain, annotating each block's
    validity status by running ``validate_chain()`` first.

    Parameters
    ----------
    blockchain : Blockchain
    """
    is_valid, first_bad = blockchain.validate_chain()

    print("\n" + bold(_SEPARATOR))
    print(bold(f"  SUPPLY CHAIN BLOCKCHAIN  —  {len(blockchain)} blocks"))
    print(bold(_SEPARATOR))

    for block in blockchain.chain:
        if block.index == 0:
            # Genesis block is always shown as valid
            print(format_block_summary(block, valid=True))
        elif first_bad is not None and block.index >= first_bad:
            print(format_block_summary(block, valid=False))
        else:
            print(format_block_summary(block, valid=True))

    print(_SEPARATOR)

    if is_valid:
        print(green(f"\n  Chain integrity: VALID — all {len(blockchain)} blocks are intact.\n"))
    else:
        print(
            red(f"\n  Chain integrity: COMPROMISED — "
                f"corruption detected from block #{first_bad} onwards.\n")
        )


def print_validation_result(
    is_valid: bool,
    first_bad: Optional[int],
    chain_length: int,
) -> None:
    """
    Print a clear validation result banner.

    Parameters
    ----------
    is_valid : bool
    first_bad : int or None
        Index of the first corrupt block, or ``None`` if chain is intact.
    chain_length : int
        Total number of blocks in the chain.
    """
    print("\n" + bold(_SEPARATOR))
    print(bold("  CHAIN INTEGRITY VALIDATION"))
    print(_THIN_SEP)
    print(f"  Total blocks checked : {chain_length}")

    if is_valid:
        print(f"  Result               : {green('VALID')}")
        print("  All block hashes and previous-hash links are consistent.")
    else:
        print(f"  Result               : {red('INVALID / TAMPERED')}")
        print(f"  First corrupt block  : #{first_bad}")
        print(
            f"  {red('WARNING')} — The chain has been tampered with. "
            f"Block #{first_bad} and all subsequent blocks are untrustworthy."
        )

    print(bold(_SEPARATOR) + "\n")


# ======================================================================
# CLI menu helpers
# ======================================================================

MENU_TEXT = f"""
{bold('=' * 72) if not _COLOR_AVAILABLE else bold('=' * 72)}
  SUPPLY CHAIN BLOCKCHAIN  —  PRJN26-090
  Secure Decentralized Data Storage for Supply Chain Integrity
{'=' * 72}

  (a) View entire blockchain
  (b) Add new supply chain entry
  (c) Validate chain integrity
  (d) Tamper with a block  [DEMO — shows chain breakage]
  (e) View specific block details
  (f) Exit

{'=' * 72}
"""


def print_menu() -> None:
    """Print the main CLI menu."""
    # Rebuild each time so colour codes are fresh
    sep = bold("=" * 72)
    print(f"\n{sep}")
    print(bold("  SUPPLY CHAIN BLOCKCHAIN  —  PRJN26-090"))
    print("  Secure Decentralized Data Storage for Supply Chain Integrity")
    print(sep)
    print(f"  {cyan('(a)')} View entire blockchain")
    print(f"  {cyan('(b)')} Add new supply chain entry")
    print(f"  {cyan('(c)')} Validate chain integrity")
    print(f"  {cyan('(d)')} {red('Tamper with a block')}  [DEMO — shows chain breakage]")
    print(f"  {cyan('(e)')} View specific block details")
    print(f"  {cyan('(f)')} Exit")
    print(sep)


def get_int_input(prompt: str, min_val: int, max_val: int) -> Optional[int]:
    """
    Prompt for an integer in [min_val, max_val].  Returns None on invalid input.

    Parameters
    ----------
    prompt : str
    min_val : int
    max_val : int

    Returns
    -------
    int or None
    """
    raw = input(prompt).strip()
    if raw.lstrip("-").isdigit():
        val = int(raw)
        if min_val <= val <= max_val:
            return val
    print(red(f"  Please enter a number between {min_val} and {max_val}."))
    return None
