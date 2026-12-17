
import os
import json
from dotenv import load_dotenv
from groq import Groq

from hindsight_memory import recall_memory

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY is missing from your .env file.")

client = Groq(api_key=GROQ_API_KEY)

MODEL_NAME = "openai/gpt-oss-120b"


def analyze_invoice(
    invoice_id,
    vendor,
    invoice_amount,
    po_amount,
    variance_percent,
    vendor_policy,
    memory_enabled=True
):

    memories = []

    # -----------------------------------
    # RETRIEVE HUMAN FEEDBACK
    # -----------------------------------

    if memory_enabled:

        try:

            query = f"""
            Historical human approval decisions for vendor {vendor}.
            Previous invoice amounts, purchase order amounts,
            variance percentages, vendor surcharge policies,
            approval decisions, rejection decisions, escalation reasons,
            and explanations for similar invoice discrepancies.
            """

            memories = recall_memory(
                query,
                vendor_name=vendor
            )

        except Exception as error:

            print("Hindsight retrieval error:", error)

    memory_context = (
        "\n".join(memories)
        if memories
        else "No relevant historical human decisions found."
    )

    # -----------------------------------
    # INVOICE DATA
    # -----------------------------------

    invoice_details = {

        "invoice_id": invoice_id,

        "vendor": vendor,

        "invoice_amount": float(invoice_amount),

        "purchase_order_amount": float(po_amount),

        "variance_percent": float(variance_percent),

        "vendor_policy": vendor_policy,

        "historical_human_feedback": memory_context

    }

    # -----------------------------------
    # SYSTEM PROMPT
    # -----------------------------------

    system_prompt = """
You are an Accounts Payable Exception Agent.

You analyze invoices and recommend decisions based on:

1. Vendor policy.
2. Invoice and Purchase Order amounts.
3. Percentage variance.
4. Previous human approval decisions.
5. Reasons given by human approvers.
6. Similar historical invoice cases.

Your objective is to make accurate, explainable recommendations.

DECISION OPTIONS:
APPROVE
REJECT
ESCALATE
MANUAL REVIEW

HUMAN FEEDBACK LEARNING RULES:

- Treat previous human decisions as historical evidence.
- Identify patterns in repeated human approvals and rejections.
- Learn vendor-specific exception policies from human explanations.
- If a human previously approved a surcharge for a vendor,
  consider that decision when analyzing similar invoices.
- Do not apply one vendor's policy to another vendor.
- If a previous decision conflicts with the current vendor policy,
  explain the conflict and recommend MANUAL REVIEW.
- If historical evidence is insufficient, recommend ESCALATE
  or MANUAL REVIEW.
- Never claim that a human approved an invoice if no such memory exists.
- Never invent historical decisions.
- Do not blindly copy a previous decision.
- The final approval always belongs to a human.

Return valid JSON only:

{
    "decision": "APPROVE, REJECT, ESCALATE, or MANUAL REVIEW",
    "reason": "Explanation of the recommendation",
    "memory_used": "Historical decisions or policies used",
    "learned_pattern": "Pattern identified from previous human feedback",
    "confidence": "HIGH, MEDIUM, or LOW"
}
"""

    user_prompt = f"""
Analyze this invoice using the vendor policy and historical human feedback.

Invoice Information:

{json.dumps(invoice_details, indent=4)}

Return only valid JSON.
"""

    # -----------------------------------
    # GROQ LLM ANALYSIS
    # -----------------------------------

    try:

        response = client.chat.completions.create(

            model=MODEL_NAME,

            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],

            temperature=0.2

        )

        answer = response.choices[0].message.content.strip()

        if answer.startswith("```"):

            answer = answer.replace("```json", "")

            answer = answer.replace("```", "").strip()

        result = json.loads(answer)

        allowed_decisions = {

            "APPROVE",
            "REJECT",
            "ESCALATE",
            "MANUAL REVIEW"

        }

        decision = result.get("decision", "").upper()

        if decision not in allowed_decisions:

            decision = "MANUAL REVIEW"

        return {

            "invoice_id": invoice_id,

            "vendor": vendor,

            "decision": decision,

            "reason": result.get(
                "reason",
                "No explanation provided."
            ),

            "memory_used": result.get(
                "memory_used",
                "No historical memory explanation."
            ),

            "learned_pattern": result.get(
                "learned_pattern",
                "No historical pattern identified."
            ),

            "confidence": result.get(
                "confidence",
                "LOW"
            ).upper(),

            "memories_retrieved": len(memories)

        }

    except json.JSONDecodeError:

        return {

            "invoice_id": invoice_id,

            "vendor": vendor,

            "decision": "MANUAL REVIEW",

            "reason": "The LLM returned an invalid JSON response.",

            "memory_used": "Unable to parse historical memory analysis.",

            "learned_pattern": "Unavailable",

            "confidence": "LOW",

            "memories_retrieved": len(memories)

        }

    except Exception as error:

        return {

            "invoice_id": invoice_id,

            "vendor": vendor,

            "decision": "MANUAL REVIEW",

            "reason": f"LLM analysis failed: {error}",

            "memory_used": "LLM analysis unavailable.",

            "learned_pattern": "Unavailable",

            "confidence": "LOW",

            "memories_retrieved": len(memories)

        }


if __name__ == "__main__":

    result = analyze_invoice(

        invoice_id="DEMO001",

        vendor="Northwind Logistics",

        invoice_amount=10900,

        po_amount=10000,

        variance_percent=9,

        vendor_policy=(
            "Fuel surcharge allowed up to 10%. "
            "Payment terms Net 30."
        ),

        memory_enabled=True

    )

    print("\n===== HUMAN FEEDBACK LEARNING ANALYSIS =====\n")

    print(json.dumps(result, indent=4))
