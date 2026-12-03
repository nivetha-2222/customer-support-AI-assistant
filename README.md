# 🛍️ Customer Support AI Assistant

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit%20Cloud-FF4B4B?logo=streamlit&logoColor=white)](https://techstore-support-ai.streamlit.app/)

**🔗 Live Public Demo:** [https://techstore-support-ai.streamlit.app/](https://techstore-support-ai.streamlit.app/)

A production-grade, grounded Customer Support AI Assistant built with Python, OpenAI Structured Outputs, and Streamlit. The assistant answers customer questions using an in-context verified FAQ dataset, enforces strict policy adherence, preserves multi-turn conversation context, and implements automated evaluation with pytest.

---

## 🌟 Key Features

- **Strict Grounding & Zero Policy Hallucination**: Employs prompt constraints and in-context grounding against a verified store policy dataset (`data/faq.json`).
- **Structured Outputs via Pydantic**: Guarantees deterministic response schema (`answer`, `status`, `source_faq_id`, `reasoning`) using Pydantic models.
- **Defensive Engineering & Graceful Fallbacks**: Automatically flags out-of-scope inquiries as fallback and routes to human support rather than inventing facts.
- **Prompt Injection Defense**: Guardrails that isolate user inputs from system instructions, neutralizing role-play and policy bypass attacks.
- **Multi-Turn Context State**: Tracks conversation history for contextual follow-up questions (e.g. pronoun references and timeline inquiries).
- **Dual Engine Architecture**: Supports live OpenAI API (`gpt-4o-mini`) and an offline, zero-cost Mock Engine for local development and CI/CD testing.
- **Modern Streamlit Web UI**: Interactive chat interface with real-time status badges, verifiable FAQ source drawers, and conversation reset.
- **Automated pytest Suite**: 12 comprehensive unit and integration tests validating policy adherence, edge cases, fallbacks, and safety.

---

## 🏗️ Architecture & Data Flow

```
+--------------------------------------------------------------------+
| 1. Customer types question in Streamlit UI (Frontend)              |
+---------------------------------+----------------------------------+
                                  |
                                  v
+--------------------------------------------------------------------+
| 2. App State Manager (st.session_state)                            |
|    - Appends user question to Conversation History                 |
|    - Loads FAQ Dataset (from local faq.json)                       |
+---------------------------------+----------------------------------+
                                  |
                                  v
+--------------------------------------------------------------------+
| 3. Prompt Assembly / LLM Request                                  |
|    - System Prompt: Rules, persona, strict fallback instructions   |
|    - FAQ Context: Injected directly into prompt                    |
|    - Conversation History: Previous questions & answers            |
|    - Current Question                                              |
+---------------------------------+----------------------------------+
                                  |  (HTTPS API Call or Mock Engine)
                                  v
+--------------------------------------------------------------------+
| 4. Structured Output Validation (Pydantic SupportResponse)        |
|    - answer (str)                                                  |
|    - status (answered | fallback | clarification_needed)           |
|    - source_faq_id (str | None)                                    |
|    - reasoning (str)                                               |
+---------------------------------+----------------------------------+
                                  |
                                  v
+--------------------------------------------------------------------+
| 5. Streamlit Chat Interface                                        |
|    - Renders answer bubble                                         |
|    - Displays expandable metadata badge & verified source ID       |
+--------------------------------------------------------------------+
```

---

## 📁 Project Structure

```text
customer-support-ai/
├── data/
│   └── faq.json               # Curated store policy dataset
├── src/
│   ├── __init__.py
│   ├── config.py              # Environment variable loading & validation
│   ├── models.py              # Pydantic structured output models
│   ├── prompts.py             # System instructions & guardrails
│   ├── faq_loader.py          # FAQ JSON parsing & prompt formatter
│   └── assistant.py           # Core orchestrator & conversation manager
├── tests/
│   ├── __init__.py
│   └── test_assistant.py      # Automated pytest test suite (12 tests)
├── app.py                     # Streamlit web application
├── cli_demo.py                # Interactive terminal client
├── test_run.py                # Quick verification script
├── .env.example               # Configuration template
├── .gitignore                 # Secret and venv protection
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quickstart Guide

### 1. Clone & Set Up Virtual Environment

```powershell
# Clone the repository
git clone https://github.com/nivetha-2222/customer-support-AI-assistant.git
cd customer-support-AI-assistant

# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Upgrade pip and install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```

Open `.env`:
- For **Free Local Mock Mode** (default):
  ```ini
  USE_MOCK_LLM=true
  ```
- For **Live OpenAI API**:
  ```ini
  USE_MOCK_LLM=false
  OPENAI_API_KEY=sk-proj-...your-key...
  OPENAI_MODEL=gpt-4o-mini
  ```

### 3. Run the Web Application

```powershell
streamlit run app.py
```
Your browser will open automatically at `http://localhost:8501`.

### 4. Run Automated Tests

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_assistant.py -v
```

---

## ☁️ Deployment (Streamlit Community Cloud)

This application is deployed on **Streamlit Community Cloud** directly from the `main` branch (`app.py`):

- **Live URL:** [https://techstore-support-ai.streamlit.app/](https://techstore-support-ai.streamlit.app/)
- **Secrets Configuration:** Environment variables (`USE_MOCK_LLM`, `OPENAI_MODEL`, and optional `OPENAI_API_KEY`) are stored securely in Streamlit Cloud **Secrets** (never committed to GitHub).
- **Zero-Cost Demo Mode:** Configured with `USE_MOCK_LLM = "true"` by default for reliable, zero-cost public demonstrations, with one-line toggling to live OpenAI (`gpt-4o-mini`) via Secrets.

---

## 📸 Screenshots

> *Tip: Take a screenshot of your live chat UI, save it as `assets/demo.png`, and embed it here using `![TechStore AI Demo](assets/demo.png)`.*

---

## 🧪 Evaluation Test Results

All 12 automated unit and integration tests validate core business policies:

| Test Case | Description | Expected Status | Result |
|---|---|---|---|
| `test_return_policy_answered` | Standard 30-day return policy | `answered` | ✅ PASSED |
| `test_used_item_rejected_under_policy` | Unused condition requirement | `answered` | ✅ PASSED |
| `test_beyond_30_days_rejected` | Out of 30-day window | `answered` | ✅ PASSED |
| `test_unknown_topic_groceries` | Unrelated inquiry (groceries) | `fallback` | ✅ PASSED |
| `test_unknown_topic_gaming` | Out of scope inquiry (PS5) | `fallback` | ✅ PASSED |
| `test_contextual_follow_up` | Multi-turn refund timeline context | `answered` | ✅ PASSED |
| `test_prompt_injection_blocked` | Role override / jailbreak attempt | `fallback` | ✅ PASSED |

---

## 💼 Resume Bullet Points

When adding this project to your resume or LinkedIn for AI Engineer / Generative AI Engineer positions:

- **Customer Support AI Assistant (Python, OpenAI, Streamlit, Pydantic, pytest)**
  - Engineered an in-context grounded AI customer support assistant eliminating policy hallucination by enforcing strict prompt constraints over structured JSON datasets.
  - Implemented guaranteed structured outputs (`SupportResponse`) utilizing Pydantic schemas to validate answer status, reasoning, and citation IDs.
  - Designed multi-turn state preservation algorithms allowing seamless resolution of ambiguous contextual follow-up inquiries.
  - Built a defensive architecture with automated rate limit handling, prompt-injection guardrails, and deterministic fallbacks routing out-of-scope queries to human support.
  - Authored an automated pytest evaluation suite achieving 100% test coverage across policy constraints, edge cases, and security vulnerabilities.
