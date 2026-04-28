"""
supply_chain.py
---------------
Supply chain data models and a pre-built product-journey simulation.

The simulation traces a single batch of smartphones from raw-material
sourcing through manufacturing, QA, packaging, freight, customs,
warehousing, and final delivery — representing 8 realistic stages.

Project : PRJN26-090 — Secure Decentralized Data Storage for Supply Chain
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


# ======================================================================
# Data model
# ======================================================================


@dataclass
class SupplyChainEntry:
    """
    A single supply chain event to be stored inside a Block.

    Attributes
    ----------
    product_name : str
        Name or SKU of the product/batch being tracked.
    origin : str
        Location where this event originates.
    destination : str
        Next location the consignment is heading to.
    quantity : int
        Number of units involved in this event.
    status : str
        Short label for the event stage (e.g., ``"manufactured"``).
    handler : str
        Person, company, or system responsible for this event.
    notes : str
        Optional free-text remarks (quality results, seal IDs, etc.).
    """

    product_name: str
    origin: str
    destination: str
    quantity: int
    status: str
    handler: str
    notes: str = ""

    # Valid status labels the simulation uses
    VALID_STATUSES: List[str] = field(
        default_factory=lambda: [
            "raw_material_sourced",
            "manufactured",
            "quality_checked",
            "packaged",
            "shipped",
            "in_transit",
            "customs_cleared",
            "warehouse_stored",
            "out_for_delivery",
            "delivered",
        ],
        repr=False,
    )

    def to_dict(self) -> Dict[str, Any]:
        """Convert the entry to a plain dictionary for block storage."""
        return {
            "product_name": self.product_name,
            "origin": self.origin,
            "destination": self.destination,
            "quantity": self.quantity,
            "status": self.status,
            "handler": self.handler,
            "notes": self.notes,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "SupplyChainEntry":
        """Reconstruct a SupplyChainEntry from a plain dictionary."""
        return cls(
            product_name=data.get("product_name", ""),
            origin=data.get("origin", ""),
            destination=data.get("destination", ""),
            quantity=int(data.get("quantity", 0)),
            status=data.get("status", ""),
            handler=data.get("handler", ""),
            notes=data.get("notes", ""),
        )

    def __str__(self) -> str:
        return (
            f"[{self.status.upper()}] {self.product_name} | "
            f"Qty: {self.quantity} | {self.origin} → {self.destination}"
        )


# ======================================================================
# Simulation
# ======================================================================


class SupplyChainSimulation:
    """
    Pre-built 8-stage product journey used to seed the demo blockchain.

    The scenario: a batch of 1 000 smartphones travels from rare-earth
    mining (Inner Mongolia) → component assembly (Shenzhen) → QA lab →
    packaging facility → sea freight → customs → regional warehouse →
    last-mile courier → end customer in Mumbai.

    Methods
    -------
    get_simulation_entries()
        Return all stage entries as a list of plain dicts ready to pass
        to ``Blockchain.add_block()``.
    """

    PRODUCT = "SmartPhone X200"
    INITIAL_QTY = 1000

    # ------------------------------------------------------------------
    # Simulation stages
    # ------------------------------------------------------------------

    def get_simulation_entries(self) -> List[Dict[str, Any]]:
        """
        Build and return all 8 supply chain stage payloads.

        Returns
        -------
        list[dict]
            Each dict is ready to be passed directly to
            ``Blockchain.add_block(data)``.
        """
        entries: List[SupplyChainEntry] = [
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Inner Mongolia, China (Mining Site)",
                destination="Shenzhen Electronics Park, China",
                quantity=self.INITIAL_QTY,
                status="raw_material_sourced",
                handler="GlobalMinerals Ltd.",
                notes=(
                    "Batch #RM-2026-04A. Rare-earth materials (lithium, cobalt) "
                    "extracted and packed. Certificate of Origin attached."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Shenzhen Electronics Park, China",
                destination="Assembly Line B3, Shenzhen Factory",
                quantity=self.INITIAL_QTY,
                status="manufactured",
                handler="TechAssemble Corp.",
                notes=(
                    "PCB soldering, screen bonding, and chassis assembly completed. "
                    "Production batch ID: PROD-2026-B3-1000."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Assembly Line B3, Shenzhen Factory",
                destination="QA Lab — Floor 5, Shenzhen Factory",
                quantity=self.INITIAL_QTY,
                status="quality_checked",
                handler="QualityFirst Inspections",
                notes=(
                    "1 000/1 000 units passed functional and drop tests. "
                    "Defect rate: 0.0%. QA Report #QA-2026-0412."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="QA Lab, Shenzhen Factory",
                destination="Packaging Centre, Shenzhen",
                quantity=self.INITIAL_QTY,
                status="packaged",
                handler="PackPro Solutions",
                notes=(
                    "Retail boxes sealed with tamper-evident holographic tape. "
                    "Master cartons: 50 units each → 20 cartons. "
                    "Pallet ID: PLT-2026-SZ-020."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Shenzhen Port, China",
                destination="Nhava Sheva Port, Mumbai, India",
                quantity=self.INITIAL_QTY,
                status="shipped",
                handler="OceanFreight Carriers",
                notes=(
                    "Container: OOCL-4421987-B. Bill of Lading: BL-2026-SZ-MUM-0099. "
                    "Estimated transit: 18 days."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Nhava Sheva Port, Mumbai, India",
                destination="JNPT Customs Examination Area, Mumbai",
                quantity=self.INITIAL_QTY,
                status="customs_cleared",
                handler="IndiaCustoms Authority",
                notes=(
                    "Import declaration filed. Duties paid (₹12,40,000). "
                    "Clearance Certificate: CC-MUM-2026-7741. No contraband found."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="JNPT Customs Area, Mumbai",
                destination="Regional Distribution Warehouse, Navi Mumbai",
                quantity=self.INITIAL_QTY,
                status="warehouse_stored",
                handler="FastStore Logistics",
                notes=(
                    "Received at Rack-7, Bay-C. RFID tags scanned. "
                    "Warehouse Receipt #WR-NM-2026-3310."
                ),
            ),
            SupplyChainEntry(
                product_name=self.PRODUCT,
                origin="Regional Distribution Warehouse, Navi Mumbai",
                destination="Customer — Mumbai Metropolitan Area",
                quantity=self.INITIAL_QTY,
                status="delivered",
                handler="QuickDrop Couriers",
                notes=(
                    "All 1 000 units dispatched to 12 retail outlets. "
                    "Proof-of-Delivery signed. Delivery batch ref: DEL-2026-0501."
                ),
            ),
        ]

        return [entry.to_dict() for entry in entries]

    # ------------------------------------------------------------------
    # Interactive helper — builds a new entry from user input
    # ------------------------------------------------------------------

    @staticmethod
    def build_entry_from_input() -> Optional[Dict[str, Any]]:
        """
        Interactively prompt the user to fill in a new supply chain entry.

        Returns
        -------
        dict or None
            The validated entry as a plain dict, or ``None`` if the user
            cancels (enters an empty product name).
        """
        print("\n  --- New Supply Chain Entry ---")
        product_name = input("  Product name       : ").strip()
        if not product_name:
            print("  Cancelled — product name cannot be empty.")
            return None

        origin = input("  Origin location    : ").strip() or "Unknown"
        destination = input("  Destination        : ").strip() or "Unknown"

        while True:
            qty_str = input("  Quantity           : ").strip()
            if qty_str.isdigit() and int(qty_str) >= 0:
                quantity = int(qty_str)
                break
            print("  Please enter a non-negative integer.")

        print("  Status options: manufactured | shipped | delivered | quality_checked |")
        print("                  raw_material_sourced | packaged | in_transit |")
        print("                  customs_cleared | warehouse_stored | out_for_delivery")
        status = input("  Status             : ").strip() or "unknown"
        handler = input("  Handler / Company  : ").strip() or "Unknown"
        notes = input("  Notes (optional)   : ").strip()

        entry = SupplyChainEntry(
            product_name=product_name,
            origin=origin,
            destination=destination,
            quantity=quantity,
            status=status,
            handler=handler,
            notes=notes,
        )
        return entry.to_dict()
