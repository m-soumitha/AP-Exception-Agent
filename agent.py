from invoice_processor import process_invoices
from hindsight_memory import recall_memory, close_client


def get_memory_recommendation(memories):

    if not memories:
        return "NO PREVIOUS EXPERIENCE"

    decisions = []

    for memory in memories:

        text = memory.upper()

        if "HUMAN DECISION: APPROVE" in text or "DECIDED TO APPROVE" in text:
            decisions.append("APPROVE")

        elif "HUMAN DECISION: REJECT" in text or "DECIDED TO REJECT" in text:
            decisions.append("REJECT")

        elif "HUMAN DECISION: ESCALATE" in text or "DECIDED TO ESCALATE" in text:
            decisions.append("ESCALATE")

    if not decisions:
        return "PREVIOUS INFORMATION FOUND - MANUAL REVIEW"

    unique_decisions = set(decisions)

    if len(unique_decisions) == 1:
        return decisions[0]

    return "CONFLICTING PAST DECISIONS - MANUAL REVIEW"


def run_agent():

    print("\n========================================")
    print("       ACCOUNTS PAYABLE AGENT")
    print("========================================")

    invoices = process_invoices()

    for _, invoice in invoices.iterrows():

        invoice_id = invoice["invoice_id"]
        vendor = invoice["vendor"]
        status = invoice["status"]
        reason = invoice["reason"]

        print("\n----------------------------------------")
        print("Invoice ID:", invoice_id)
        print("Vendor:", vendor)
        print("Invoice Amount:", invoice.get("invoice_amount", "N/A"))
        print("PO Amount:", invoice.get("po_amount", "N/A"))

        print("\nINITIAL AGENT DECISION:", status)
        print("Reason:", reason)

        query = (
            f"Human approval decisions and invoice policies "
            f"for vendor {vendor}"
        )

        try:

            memories = recall_memory(
                query,
                vendor_name=vendor
            )

            if memories:

                print("\n--- RELEVANT HINDSIGHT MEMORIES ---")

                for memory in memories:
                    print("-", memory)

            else:
                print("\nNo previous decisions found for this vendor.")

            memory_recommendation = get_memory_recommendation(memories)

            print("\n--- MEMORY-INFORMED RECOMMENDATION ---")
            print("Historical decision pattern:", memory_recommendation)

            if memory_recommendation in ["APPROVE", "REJECT", "ESCALATE"]:

                print(
                    "Suggestion: Consider the historical human decision "
                    "alongside the current invoice details."
                )

            else:

                print(
                    "Suggestion: Use manual review because there is "
                    "insufficient or conflicting historical information."
                )

        except Exception as error:

            print("Memory retrieval failed:", error)

        print("----------------------------------------")


if __name__ == "__main__":

    try:
        run_agent()

    finally:
        close_client()