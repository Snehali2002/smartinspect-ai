# 🔍 SmartInspect AI – Quality Report Automation

An AI-powered inspection reporting system built with Streamlit, LangGraph, and OpenAI APIs. Upload manufacturing inspection data, detect defects automatically, run root cause analysis, and download a structured PDF report.

---

## 🚀 Quick Start

### 1. Clone & install dependencies

```bash
git clone https://github.com/yourname/smartinspect-ai.git
cd smartinspect-ai
pip install -r requirements.txt
```

### 2. Set your OpenAI API key

Create a `.env` file:
```
OPENAI_API_KEY=sk-...
```

Or enter it directly in the Streamlit sidebar at runtime.

### 3. Run the app

```bash
streamlit run app.py
```

---

## 📁 Project Structure

```
smartinspect-ai/
├── app.py                        # Streamlit UI entry point
├── pipeline/
│   ├── ingest.py                 # CSV/JSON data loading
│   ├── preprocess.py             # Data cleaning & normalization
│   ├── detect.py                 # Defect detection via OpenAI
│   ├── rca.py                    # Root cause analysis (LangGraph)
│   └── report.py                 # PDF report generation
├── vectorstore/
│   └── embeddings.py             # ChromaDB vector store
├── prompts/
│   └── templates.py              # Prompt templates
├── sample_data/
│   └── inspection_sample.csv     # Test dataset
├── requirements.txt
└── README.md
```

---

## 🔧 How It Works

1. **Ingest** – Upload a CSV or JSON file with inspection readings
2. **Preprocess** – Auto-clean nulls, duplicates, and outliers
3. **Detect** – GPT-4o analyzes data in batches and flags defects by type and severity
4. **RCA** – LangGraph orchestrates retrieval of similar past cases from ChromaDB + GPT root cause analysis
5. **Report** – Download a formatted PDF with defect table + RCA findings

---

## 🧪 Sample Data

Use `sample_data/inspection_sample.csv` to test. It contains 15 inspection records with 4 intentional anomalies:
- High temperature spike (PRD-003)
- Abnormal vibration (PRD-006)
- Pressure anomaly (PRD-011)
- Surface roughness defect (PRD-014)

---

## 🛠 Tech Stack

| Component | Tool |
|---|---|
| UI | Streamlit |
| LLM | OpenAI GPT-4o |
| Orchestration | LangGraph |
| Embeddings | OpenAI text-embedding-3-small |
| Vector DB | ChromaDB (persistent) |
| PDF | fpdf2 |
| Data | pandas, numpy |

---

## 📌 Resume Points This Covers

- RAG pipeline with embeddings and vector database (ChromaDB)
- LangGraph workflow orchestration
- Prompt engineering for defect detection and root cause analysis
- Streamlit frontend for non-technical users
- Automated PDF report generation
- Scalable batch processing design
