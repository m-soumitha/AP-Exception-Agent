import pandas as pd
from pathlib import Path
from datetime import datetime
from hindsight_memory import store_memory

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"

INVOICES_FILE = DATA_DIR / "invoices.csv"
VENDORS_FILE = DATA_DIR / "vendors.csv"
DECISIONS_FILE = DATA_DIR / "human_decisions.csv"


def collect_human_feedback():

    # Read invoice and vendor information
    invoices = pd.read_csv(INVOICES_FILE)
    vendors = pd.read_csv(VENDORS_FILE)

    # Add vendor names to invoice information
    invoices = invoices.merge(
        vendors[["vendor_id", "vendor_name"]],
        on="vendor_id",
        how="left"
    )

    print("\n===================================")
    print("     HUMAN APPROVAL SYSTEM")
    print("===================================\n")

    decisions = []

    for _, invoice in invoices.iterrows():

        invoice_id = invoice["invoice_id"]
        vendor_name = invoice["vendor_name"]
        vendor_id = invoice["vendor_id"]
        amount = invoice["invoice_amount"]

        print("\n-----------------------------------")
        print(f"Invoice ID : {invoice_id}")
        print(f"Vendor     : {vendor_name}")
        print(f"Amount     : ${amount}")
        print("-----------------------------------")

        # Get human decision
        while True:
            decision = input(
                "Enter decision (APPROVE/REJECT/ESCALATE): "
            ).strip().upper()

            if decision in ["APPROVE", "REJECT", "ESCALATE"]:
                break

            print("Invalid decision. Please try again.")

        # Get reason
        reason = input("Enter reason for your decision: ").strip()

        if not reason:
            reason = "No reason provided."

        # Prepare decision record
        decision_record = {
            "invoice_id": invoice_id,
            "vendor_id": vendor_id,
            "vendor_name": vendor_name,
            "invoice_amount": amount,
            "decision": decision,
            "reason": reason,
            "decision_date": datetime.now().isoformat()
        }

        decisions.append(decision_record)

        # Store the decision in Hindsight
        memory_text = (
            f"Invoice {invoice_id} from vendor {vendor_name} "
            f"(vendor ID: {vendor_id}) had an invoice amount of "
            f"${amount}. The human approver decided to {decision}. "
            f"Reason: {reason}"
        )

        try:
            store_memory(memory_text)
            print("Decision stored in Hindsight successfully!")

        except Exception as error:
            print("Warning: Could not store decision in Hindsight.")
            print("Error:", error)

    # Save all decisions to CSV
    new_decisions = pd.DataFrame(decisions)

    if DECISIONS_FILE.exists():
        old_decisions = pd.read_csv(DECISIONS_FILE)
        new_decisions = pd.concat(
            [old_decisions, new_decisions],
            ignore_index=True
        )

    new_decisions.to_csv(DECISIONS_FILE, index=False)

    print("\n===================================")
    print("Human decisions saved successfully!")
    print("===================================")


if __name__ == "__main__":
    collect_human_feedback()