"""
main.py
-------
Entry point and interactive CLI for the Supply Chain Blockchain demo.

Run this file directly:
    python main.py

The programme seeds the blockchain with a pre-built 8-stage product
journey, then presents a menu that lets you explore, extend, validate,
and intentionally tamper with the chain to observe the integrity checks.

Project : PRJN26-090 — Secure Decentralized Data Storage for Supply Chain
"""

import sys
from typing import Optional

from blockchain import Blockchain
from supply_chain import SupplyChainSimulation
from utils import (
    bold,
    cyan,
    get_int_input,
    green,
    log_action,
    print_chain,
    print_menu,
    print_validation_result,
    red,
    format_block_detail,
    yellow,
    _SEPARATOR,
    _THIN_SEP,
)


# ======================================================================
# Initialisation
# ======================================================================


def initialise_blockchain() -> Blockchain:
    """
    Create a fresh Blockchain and populate it with the 8-stage simulation.

    Returns
    -------
    Blockchain
        A blockchain with 9 blocks (genesis + 8 supply chain stages).
    """
    bc = Blockchain()
    simulation = SupplyChainSimulation()

    for entry_data in simulation.get_simulation_entries():
        block = bc.add_block(entry_data)
        log_action(
            f"Block #{block.index} added | status={entry_data['status']} "
            f"| hash={block.hash[:16]}..."
        )

    return bc


# ======================================================================
# Menu handlers — one function per option
# ======================================================================


def handle_view_chain(bc: Blockchain) -> None:
    """(a) Display every block with its validity status."""
    log_action("User requested: view entire blockchain")
    print_chain(bc)


def handle_add_entry(bc: Blockchain) -> None:
    """(b) Interactively add a new block to the chain."""
    from supply_chain import SupplyChainSimulation

    log_action("User requested: add new supply chain entry")
    data = SupplyChainSimulation.build_entry_from_input()

    if data is None:
        return

    block = bc.add_block(data)
    log_action(
        f"Block #{block.index} added | status={data.get('status')} "
        f"| hash={block.hash[:16]}..."
    )
    print(green(f"\n  Block #{block.index} added successfully."))
    print(f"  Hash : {yellow(block.hash)}\n")


def handle_validate(bc: Blockchain) -> None:
    """(c) Run chain validation and display the result."""
    log_action("User requested: validate chain integrity")
    is_valid, first_bad = bc.validate_chain()
    log_action(
        f"Validation result: {'VALID' if is_valid else f'INVALID (first bad block: #{first_bad})'}"
    )
    print_validation_result(is_valid, first_bad, len(bc))


def handle_tamper(bc: Blockchain) -> None:
    """
    (d) Tamper demo — overwrite a block's data WITHOUT fixing its hash.

    The user picks a block index and provides new quantity/notes values.
    After tampering, the chain is re-validated so they can see the
    breakage immediately.
    """
    log_action("User requested: tamper demo")

    print(f"\n{bold(_SEPARATOR)}")
    print(bold(f"  {red('TAMPER DEMO')} — This will corrupt the chain on purpose."))
    print(_THIN_SEP)
    print(f"  Chain has {len(bc)} blocks (indices 0 – {len(bc) - 1}).")
    print("  Block #0 is the genesis block (tampering it is allowed but has max impact).")
    print(bold(_SEPARATOR))

    # Pick the block to tamper
    index = get_int_input(
        f"  Enter block index to tamper (0–{len(bc) - 1}): ",
        min_val=0,
        max_val=len(bc) - 1,
    )
    if index is None:
        return

    block = bc.get_block(index)
    if block is None:
        print(red("  Block not found."))
        return

    print(f"\n  Current data in block #{index}:")
    print(f"    Product  : {block.data.get('product_name', 'N/A')}")
    print(f"    Quantity : {block.data.get('quantity', 'N/A')}")
    print(f"    Status   : {block.data.get('status', 'N/A')}")
    print(f"    Notes    : {block.data.get('notes', '')}")

    print(f"\n  Enter replacement values (leave blank to keep current):")
    new_qty_str = input(f"  New quantity [{block.data.get('quantity')}]: ").strip()
    new_notes   = input(f"  New notes    [{block.data.get('notes','')}]: ").strip()

    # Build the tampered payload
    tampered = dict(block.data)
    if new_qty_str.isdigit():
        tampered["quantity"] = int(new_qty_str)
    if new_notes:
        tampered["notes"] = new_notes
    tampered["status"] = tampered.get("status", "tampered") + "  [TAMPERED]"

    bc.tamper_block(index, tampered)

    log_action(
        f"TAMPER applied to block #{index} | "
        f"new_qty={tampered.get('quantity')} | new_notes={tampered.get('notes', '')[:40]}"
    )

    print(red(f"\n  Block #{index} has been tampered with (hash NOT recalculated)."))
    print("  Re-validating chain...\n")

    is_valid, first_bad = bc.validate_chain()
    print_validation_result(is_valid, first_bad, len(bc))

    if not is_valid:
        print(
            red(
                f"  As expected, the chain is now BROKEN from block #{first_bad} onwards.\n"
                f"  This proves that any alteration to historical data is immediately detectable."
            )
        )
        print()


def handle_view_block(bc: Blockchain) -> None:
    """(e) Show full details of a single block chosen by the user."""
    log_action("User requested: view specific block details")

    index = get_int_input(
        f"  Enter block index (0–{len(bc) - 1}): ",
        min_val=0,
        max_val=len(bc) - 1,
    )
    if index is None:
        return

    block = bc.get_block(index)
    if block is None:
        print(red("  Block not found."))
        return

    # Also show validity status for this block
    is_valid, first_bad = bc.validate_chain()
    if block.index == 0 or first_bad is None or block.index < first_bad:
        validity = green("[VALID]")
        validity_log = "VALID"
    else:
        validity = red("[INVALID — chain broken here or before this block]")
        validity_log = "INVALID"

    print(f"\n  Validity status: {validity}")
    print(format_block_detail(block))
    log_action(f"Viewed block #{index} | validity={validity_log}")


# ======================================================================
# Main loop
# ======================================================================


def main() -> None:
    """
    Main entry point.

    Initialises the blockchain with the simulation data, then runs the
    interactive CLI menu until the user chooses to exit.
    """
    print(f"\n{bold('=' * 72)}")
    print(bold("  Initialising Supply Chain Blockchain …"))
    print(bold("=" * 72))

    bc = initialise_blockchain()

    print(green(f"  Blockchain ready — {len(bc)} blocks loaded (genesis + 8 stages)."))
    log_action(f"Blockchain initialised with {len(bc)} blocks.")

    # Dispatch table for menu options
    handlers = {
        "a": handle_view_chain,
        "b": handle_add_entry,
        "c": handle_validate,
        "d": handle_tamper,
        "e": handle_view_block,
    }

    while True:
        print_menu()
        choice = input("  Enter choice (a–f): ").strip().lower()

        if choice == "f":
            log_action("User exited the application.")
            print(cyan("\n  Goodbye! All actions have been logged to chain_log.txt\n"))
            sys.exit(0)

        if choice in handlers:
            handlers[choice](bc)
        else:
            print(red("  Invalid option. Please enter a, b, c, d, e, or f."))


# ======================================================================

if __name__ == "__main__":
    main()
