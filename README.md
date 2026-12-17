# AP Exception Agent
### AI-Powered Accounts Payable Exception Handling with Human Feedback and Hindsight Memory

An intelligent Accounts Payable (AP) Exception Agent that analyzes invoice discrepancies against purchase orders and vendor policies, recommends financial decisions using a Groq-powered LLM, and recalls previous human approval decisions through Hindsight memory to improve future recommendations.

---

## 🚩 Problem Statement

Accounts Payable teams manually review invoices to identify discrepancies between invoice amounts, purchase orders, and vendor agreements.

This process can be time-consuming, repetitive, and inconsistent, especially when handling recurring vendor exceptions.

Traditional rule-based systems can detect discrepancies but often lack the ability to use previous human decisions as context when reviewing future invoices.

## 💡 Our Solution

AP Exception Agent combines rule-based invoice validation, Large Language Model reasoning, and persistent human-decision memory to create an intelligent invoice review workflow.

The system:
- Validates invoices against purchase orders and vendor policies.
- Identifies invoice discrepancies and exceptions.
- Uses a Groq-powered LLM to analyze invoice details.
- Retrieves relevant historical human decisions from Hindsight.
- Recommends approval, rejection, escalation, or manual review.
- Stores human decisions and explanations for future reference.
- Provides an interactive Streamlit dashboard for invoice investigation and review.

## ✨ Key Features

- **Automated Invoice Validation:** Compares invoice amounts with purchase orders and vendor policies.
- **Exception Detection:** Identifies mismatches, unauthorized surcharges, and unusual invoice variations.
- **LLM-Powered Analysis:** Uses Groq to reason about invoice details and recommend decisions.
- **Hindsight Memory Integration:** Stores and retrieves previous human approval decisions.
- **Human-in-the-Loop Feedback:** Allows reviewers to approve, reject, or escalate invoices and provide explanations.
- **Memory-Informed Recommendations:** Uses relevant historical decisions as additional context when analyzing future invoices.
- **Interactive Dashboard:** Visualizes invoice statistics, exception distributions, and invoice-level analysis.
- **Explainable Decisions:** Provides reasoning, confidence, and historical patterns supporting recommendations.

## 🧠 How Hindsight Memory Works

Hindsight enables the agent to retain and recall previous human decisions.

1. The agent analyzes an invoice using its amount, purchase order, and vendor policy.
2. Hindsight retrieves relevant historical human decisions.
3. The Groq LLM considers the invoice information, vendor policy, and retrieved memories.
4. The agent generates a recommendation with reasoning and confidence.
5. A human reviewer confirms or corrects the recommendation.
6. The decision and explanation are stored in Hindsight.
7. Future invoice reviews can retrieve this experience as additional context.

**Important:** This is memory-informed reasoning, not LLM fine-tuning. The agent uses stored human decisions to inform future recommendations.

## 🏗️ System Architecture

```text
              Invoice / PO / Vendor CSV Data
                          |
                          v
               Invoice Processing Engine
                          |
                          v
                Exception Detection
                          |
                          v
                 Invoice Investigation
                          |
                +---------+---------+
                |                   |
                v                   v
          Hindsight Memory      Vendor Policy
          Recall Past           & Invoice Data
          Human Decisions            |
                |                    |
                +---------+----------+
                          |
                          v
                   Groq LLM Agent
                          |
                          v
               AI Decision & Reasoning
                          |
                          v
                Human Review Dashboard
                          |
                          v
              Human Decision & Feedback
                          |
                          v
                 Hindsight Retention
                          |
                          v
              Improved Future Context
```

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive dashboard |
| Pandas | Data processing and invoice analysis |
| Groq API | LLM-powered invoice reasoning |
| GPT-OSS 120B | Language model used for analysis |
| Hindsight | Persistent memory and decision recall |
| CSV | Invoice, purchase order, vendor, and decision data |
| python-dotenv | Environment variable and API key management |

## 📂 Project Structure

```text
AP-Exception-Agent/
│
├── app.py                  # Streamlit dashboard
├── agent.py                # Agent workflow
├── invoice_processor.py    # Invoice and PO validation
├── decision_engine.py      # Decision recommendation logic
├── llm_agent.py            # Groq LLM reasoning
├── hindsight_memory.py     # Hindsight memory integration
├── human_feedback.py       # Human decision capture
├── data_generator.py       # Synthetic data generation
│
├── data/
│   ├── invoices.csv
│   ├── purchase_orders.csv
│   ├── vendors.csv
│   └── human_decisions.csv
│
├── utils/
│   └── helpers.py
│
├── requirements.txt
├── .gitignore
└── README.md
```

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/m-soumitha/AP-Exception-Agent.git
cd AP-Exception-Agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure API Keys

Create a `.env` file in the project root.

Add your Groq and Hindsight credentials:

```env
GROQ_API_KEY=your_groq_api_key
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=your_hindsight_base_url
HINDSIGHT_BANK_ID=your_hindsight_bank_id
```

Replace the placeholders with your actual credentials and configuration.

**Never upload your `.env` file or expose API keys publicly.**

### 5. Run the Application

Launch the Streamlit dashboard:

```bash
python -m streamlit run app.py
```

Open the local URL displayed in your terminal to access the dashboard.

## 🎬 Demo Workflow

1. Open the Streamlit dashboard.
2. Select an invoice for investigation.
3. Review the invoice amount, PO amount, variance, and vendor policy.
4. Enable Hindsight memory retrieval.
5. Run the AI analysis.
6. View the recommendation, explanation, confidence, and historical patterns.
7. Submit a human decision with a reason.
8. Store the feedback in Hindsight.
9. Analyze another invoice and observe how previous decisions can inform the recommendation.

## 📈 Example Scenario

A logistics vendor submits an invoice that is 8% higher than its purchase order amount.

The vendor policy allows fuel surcharges up to 10%.

The agent:
- Detects the invoice variance.
- Checks the vendor's surcharge policy.
- Retrieves relevant historical approval decisions.
- Uses Groq to analyze the available evidence.
- Recommends approval with an explanation.

A human reviewer confirms the decision and provides feedback. That decision is retained in Hindsight and can be recalled during future invoice reviews.

## 🔮 Future Scope

- Integration with enterprise ERP and accounting platforms.
- Automated vendor communication for unresolved exceptions.
- Advanced anomaly detection for unusual invoice patterns.
- Multi-agent workflows for financial auditing and compliance.
- Continuous evaluation of recommendations against human decisions.
- Enhanced memory retrieval and vendor-specific decision policies.

## 🔐 Security

- API credentials are stored in environment variables.
- `.env` and virtual environment folders are excluded through `.gitignore`.
- No API keys should be committed to the public repository.

## 👥 Project

**AP Exception Agent**  
AI-powered Accounts Payable exception handling using Groq LLM and Hindsight memory.

Built with Python, Streamlit, Groq, and Hindsight.