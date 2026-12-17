import streamlit as st
import pandas as pd

from invoice_processor import process_invoices
from hindsight_memory import recall_memory, store_memory
from llm_agent import analyze_invoice


# -----------------------------------
# PAGE CONFIGURATION
# -----------------------------------

st.set_page_config(
    page_title="AP Exception Agent",
    page_icon="🧾",
    layout="wide"
)


# -----------------------------------
# CUSTOM DESIGN
# -----------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0E1117;
    color: white;
}

div[data-testid="stMetric"] {
    background-color: #1B2330;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #303846;
}

h1, h2, h3 {
    color: #E6EDF3;
}

div.stButton > button {
    background-color: #26364A;
    color: white;
    border-radius: 8px;
    border: 1px solid #41536A;
}

div.stButton > button:hover {
    background-color: #36506D;
    color: white;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------------
# HEADER
# -----------------------------------

st.title("🧾 Accounts Payable Exception Agent")

st.markdown(
    "### Intelligent Invoice Processing with LLM Reasoning, Human Feedback and Hindsight Memory"
)

st.caption(
    "Groq analyzes invoices using vendor policies and previous human decisions."
)

st.divider()


# -----------------------------------
# PROCESS INVOICES
# -----------------------------------

invoices = process_invoices()


# -----------------------------------
# DASHBOARD METRICS
# -----------------------------------

total_invoices = len(invoices)

approved = len(invoices[invoices["status"] == "APPROVE"])

exceptions = len(invoices[invoices["status"] == "ESCALATE"])

rejected = len(invoices[invoices["status"] == "REJECT"])


col1, col2, col3, col4 = st.columns(4)

col1.metric("Total Invoices", total_invoices)

col2.metric("Approved", approved)

col3.metric("Exceptions", exceptions)

col4.metric("Rejected", rejected)


st.divider()


# -----------------------------------
# ANALYTICS
# -----------------------------------

st.subheader("📊 Invoice Analytics")

chart_col1, chart_col2 = st.columns(2)

with chart_col1:

    st.markdown("#### Decision Distribution")

    st.bar_chart(invoices["status"].value_counts())


with chart_col2:

    st.markdown("#### Invoice Variance Analysis")

    if "variance_percent" in invoices.columns:

        variance_data = invoices[
            ["invoice_id", "variance_percent"]
        ].set_index("invoice_id")

        st.bar_chart(variance_data)

    else:

        st.info("Variance data is not available.")


st.divider()


# -----------------------------------
# INVOICE TABLE
# -----------------------------------

st.subheader("📋 Invoice Overview")

st.dataframe(
    invoices,
    use_container_width=True,
    hide_index=True
)


# -----------------------------------
# SELECT INVOICE
# -----------------------------------

st.divider()

st.subheader("🔍 Invoice Investigation")

invoice_id = st.selectbox(
    "Select an invoice",
    invoices["invoice_id"].tolist()
)

invoice = invoices[
    invoices["invoice_id"] == invoice_id
].iloc[0]


# -----------------------------------
# INVOICE DETAILS
# -----------------------------------

col1, col2 = st.columns(2)

with col1:

    st.markdown("### Invoice Details")

    st.write("Invoice ID:", invoice["invoice_id"])

    st.write("Vendor:", invoice["vendor"])

    st.write("Invoice Amount:", invoice["invoice_amount"])

    st.write("Purchase Order Amount:", invoice["po_amount"])

    st.write("Variance:", invoice["variance_percent"], "%")


with col2:

    st.markdown("### Vendor Policy")

    st.write(
        "Payment Terms:",
        invoice["payment_terms"]
    )

    st.write(
        "Fuel Surcharge Allowed:",
        invoice["fuel_surcharge_allowed"]
    )

    st.write(
        "Maximum Surcharge:",
        invoice["max_surcharge_percent"],
        "%"
    )

    st.write(
        "Initial Rule-Based Decision:",
        invoice["status"]
    )

    st.write(
        "Initial Reason:",
        invoice["reason"]
    )


# -----------------------------------
# HINDSIGHT MEMORY
# -----------------------------------

st.divider()

st.subheader("🧠 Hindsight Memory")

if st.button("Retrieve Vendor Memory"):

    try:

        memories = recall_memory(
            f"Human approval decisions and vendor policies for {invoice['vendor']}",
            vendor_name=invoice["vendor"]
        )

        if memories:

            for memory in memories:

                st.info(memory)

        else:

            st.warning("No relevant historical decisions found.")

    except Exception as error:

        st.error(f"Memory retrieval failed: {error}")


# -----------------------------------
# LLM ANALYSIS
# -----------------------------------

st.divider()

st.subheader("🤖 AI Invoice Analysis")

memory_enabled = st.toggle(
    "Enable Hindsight Memory",
    value=True
)

if memory_enabled:

    st.success("Hindsight Memory is ENABLED")

else:

    st.warning("Hindsight Memory is DISABLED")


if st.button("Analyze Invoice with AI", type="primary"):

    vendor_policy = f"""
Vendor: {invoice['vendor']}

Payment Terms: {invoice['payment_terms']}

Fuel Surcharge Allowed: {invoice['fuel_surcharge_allowed']}

Maximum Allowed Fuel Surcharge: {invoice['max_surcharge_percent']}%

Invoice Amount: {invoice['invoice_amount']}

Purchase Order Amount: {invoice['po_amount']}

Variance Percentage: {invoice['variance_percent']}%

Original Rule-Based Decision: {invoice['status']}

Original Reason: {invoice['reason']}

Use this vendor policy and the invoice data to analyze the invoice.
Do not invent missing policy information.
"""

    with st.spinner("Groq AI is analyzing the invoice..."):

        result = analyze_invoice(
            invoice_id=invoice["invoice_id"],
            vendor=invoice["vendor"],
            invoice_amount=invoice["invoice_amount"],
            po_amount=invoice["po_amount"],
            variance_percent=invoice["variance_percent"],
            vendor_policy=vendor_policy,
            memory_enabled=memory_enabled
        )

    st.session_state["llm_result"] = result

    st.session_state["llm_invoice_id"] = invoice["invoice_id"]


# -----------------------------------
# DISPLAY AI RESULT
# -----------------------------------

if (
    "llm_result" in st.session_state
    and st.session_state.get("llm_invoice_id") == invoice["invoice_id"]
):

    result = st.session_state["llm_result"]

    st.markdown("### AI Recommendation")

    if result["decision"] == "APPROVE":

        st.success(f"AI Decision: {result['decision']}")

    elif result["decision"] == "REJECT":

        st.error(f"AI Decision: {result['decision']}")

    else:

        st.warning(f"AI Decision: {result['decision']}")

    st.write("**Reasoning:**", result["reason"])

    st.write("**Historical Memory Used:**", result["memory_used"])

    st.write("**Confidence:**", result["confidence"])

    st.write("**Memories Retrieved:**", result["memories_retrieved"])


# -----------------------------------
# HUMAN APPROVAL
# -----------------------------------

st.divider()

st.subheader("👨‍💼 Human Approval")

decision = st.radio(
    "Choose final decision",
    ["APPROVE", "REJECT", "ESCALATE"],
    horizontal=True
)

reason = st.text_area(
    "Reason for your decision",
    placeholder="Explain why you made this decision..."
)


if st.button("Submit Human Decision"):

    if not reason.strip():

        st.warning("Please enter a reason for your decision.")

    else:

        memory_text = (
            f"Invoice {invoice['invoice_id']} from vendor "
            f"{invoice['vendor']} for "
            f"${invoice['invoice_amount']} "
            f"with PO amount ${invoice['po_amount']} and "
            f"variance {invoice['variance_percent']}%. "
            f"Vendor policy: fuel surcharge allowed "
            f"{invoice['fuel_surcharge_allowed']}, maximum "
            f"{invoice['max_surcharge_percent']}%. "
            f"Human decision: {decision}. "
            f"Reason: {reason}"
        )

        try:

            store_memory(memory_text)

            st.success(
                "Human decision successfully stored in Hindsight!"
            )

            st.info(
                "This decision can help the agent analyze similar invoices in the future."
            )

        except Exception as error:

            st.error(f"Could not store decision: {error}")


# -----------------------------------
# FOOTER
# -----------------------------------

st.divider()

st.caption(
    "AP Exception Agent | Python | Streamlit | Groq LLM | Hindsight Agent Memory"
)