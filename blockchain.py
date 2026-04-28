"""
blockchain.py
-------------
Core blockchain implementation for the Supply Chain Integrity System.
Provides Block and Blockchain classes with SHA256-based immutable linking.

Project : PRJN26-090 — Secure Decentralized Data Storage for Supply Chain
"""

import hashlib
import json
from datetime import datetime
from typing import Any, Dict, Optional, Tuple


class Block:
    """
    Represents a single block in the supply chain blockchain.

    Each block stores supply chain event data and is cryptographically
    linked to the previous block via SHA256 hashing, forming an immutable chain.

    Attributes
    ----------
    index : int
        Position of this block in the chain (0 = genesis).
    timestamp : str
        ISO-8601 timestamp of when the block was created.
    data : dict
        Supply chain event payload (product, origin, destination, etc.).
    previous_hash : str
        SHA256 hash of the preceding block.
    hash : str
        SHA256 hash of this block's own contents.
    """

    def __init__(self, index: int, data: Dict[str, Any], previous_hash: str) -> None:
        self.index: int = index
        self.timestamp: str = datetime.now().isoformat()
        self.data: Dict[str, Any] = data
        self.previous_hash: str = previous_hash
        self.hash: str = self.calculate_hash()

    # ------------------------------------------------------------------
    # Hashing
    # ------------------------------------------------------------------

    def calculate_hash(self) -> str:
        """
        Compute the SHA256 hash of this block's contents.

        The hash is derived from a deterministic JSON serialisation of
        index, timestamp, data, and previous_hash, so any change to any
        field produces a completely different hash.

        Returns
        -------
        str
            64-character hexadecimal SHA256 digest.
        """
        block_content = {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
        }
        block_string = json.dumps(block_content, sort_keys=True)
        return hashlib.sha256(block_string.encode("utf-8")).hexdigest()

    # ------------------------------------------------------------------
    # Serialisation helpers
    # ------------------------------------------------------------------

    def to_dict(self) -> Dict[str, Any]:
        """Return a plain-dict representation of the block."""
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash,
        }

    def __repr__(self) -> str:
        return (
            f"Block(index={self.index}, "
            f"hash={self.hash[:12]}..., "
            f"prev={self.previous_hash[:12]}...)"
        )


# ======================================================================


class Blockchain:
    """
    An append-only chain of Blocks for supply chain event tracking.

    Each block's ``previous_hash`` field equals the ``hash`` of the block
    before it. Altering any historical block breaks every subsequent link,
    making tampering immediately detectable via ``validate_chain()``.

    Attributes
    ----------
    chain : list[Block]
        Ordered list of blocks starting with the genesis block.
    """

    def __init__(self) -> None:
        self.chain: list[Block] = [self._create_genesis_block()]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _create_genesis_block(self) -> Block:
        """
        Create block #0 (the genesis block).

        The genesis block has no real predecessor, so its ``previous_hash``
        is set to the sentinel value ``"0"``.

        Returns
        -------
        Block
            The newly created genesis block.
        """
        genesis_data: Dict[str, Any] = {
            "product_name": "GENESIS",
            "origin": "N/A",
            "destination": "N/A",
            "quantity": 0,
            "status": "genesis",
            "handler": "System",
            "notes": "Origin block of the supply chain blockchain.",
        }
        return Block(index=0, data=genesis_data, previous_hash="0")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    @property
    def latest_block(self) -> Block:
        """Return the most recently added block."""
        return self.chain[-1]

    def add_block(self, data: Dict[str, Any]) -> Block:
        """
        Append a new block containing ``data`` to the chain.

        Parameters
        ----------
        data : dict
            Supply chain event payload to store in the new block.

        Returns
        -------
        Block
            The newly created and appended block.
        """
        new_block = Block(
            index=len(self.chain),
            data=data,
            previous_hash=self.latest_block.hash,
        )
        self.chain.append(new_block)
        return new_block

    def validate_chain(self) -> Tuple[bool, Optional[int]]:
        """
        Verify the integrity of every block in the chain.

        Two checks are performed for each block (except genesis):
          1. The block's stored ``hash`` equals a freshly computed hash
             of its own contents — detects in-place field edits.
          2. The block's ``previous_hash`` equals the ``hash`` of the
             preceding block — detects broken links caused by tampering.

        Returns
        -------
        (is_valid, first_bad_index)
            ``(True, None)`` when the chain is intact.
            ``(False, i)`` where ``i`` is the index of the first corrupt block.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]

            # Check 1 — block's own hash is still correct
            if current.hash != current.calculate_hash():
                return False, i

            # Check 2 — previous_hash pointer is still valid
            if current.previous_hash != previous.hash:
                return False, i

        return True, None

    def tamper_block(self, index: int, new_data: Dict[str, Any]) -> bool:
        """
        Silently overwrite the data of an existing block WITHOUT
        recalculating its hash.

        This method exists **only** to demonstrate how tampering breaks the
        chain.  In a real system this operation would not exist.

        Parameters
        ----------
        index : int
            Index of the block to tamper with.
        new_data : dict
            Replacement payload to inject into the block.

        Returns
        -------
        bool
            ``True`` if the block was found and modified, ``False`` otherwise.
        """
        if index < 0 or index >= len(self.chain):
            return False
        self.chain[index].data = new_data
        # Deliberately do NOT recalculate the hash — this is the "tamper"
        return True

    def get_block(self, index: int) -> Optional[Block]:
        """
        Retrieve a block by its index.

        Parameters
        ----------
        index : int
            Zero-based position in the chain.

        Returns
        -------
        Block or None
        """
        if 0 <= index < len(self.chain):
            return self.chain[index]
        return None

    def __len__(self) -> int:
        return len(self.chain)

    def __repr__(self) -> str:
        return f"Blockchain(blocks={len(self.chain)})"
