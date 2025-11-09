<h1 align="center">🧠 Sentiment Analyzer</h1>

<p align="center">
A full-stack AI-powered sentiment analysis platform with both <b>Free</b> (Logistic Regression) and <b>Advanced</b> (DistilBERT) tiers.  
Built with <b>Go</b> + <b>FastAPI</b> + <b>Streamlit</b>.
</p>

---

## ⚙️ Architecture
`User → Streamlit (Frontend) → Go (Gateway, JWT Auth) → FastAPI (Model APIs)`


| Layer | Tech Stack | Purpose |
|-------|-------------|----------|
| 🧩 **Frontend** | Streamlit | User interface for login & predictions |
| 🔐 **Gateway** | Go + JWT | Authentication and API routing |
| 🧠 **Backend** | FastAPI + Scikit-learn + Transformers | Model inference and API serving |

---

## Setup Instructions

### 1️⃣ Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload
```
### 2️⃣ Gateway (Go)
```bash
cd gateway
go run main.go
```
### 3️⃣ Frontend (Streamlit)
```bash
cd frontend
pip install streamlit requests
streamlit run app.py
```
## Models
Place your model files in the `backend/models` directory:

- `backend/models/logistic-sentiment-model/model.pkl`
- `backend/models/logistic-sentiment-model/vectorizer.pkl`
- `backend/models/distilbert-sentiment-model/` (Hugging Face model folder)

You can download pretrained weights from your local copy or from Hugging Face:
[https://huggingface.co/distilbert-base-uncased](https://huggingface.co/distilbert-base-uncased)


## Usage

Open http://localhost:8501

Login using your credentials.

Enter text → Choose Free (Logistic) or Advanced (DistilBERT).

View the predicted sentiment and confidence score.

## Features

- ✅ Two-tier sentiment prediction
- ✅ Secure JWT-based auth via Go gateway
- ✅ Clean Streamlit UI (glassmorphic design)
- ✅ Modular structure (easy to expand or replace models)

## 🚧 Upcoming Features

- 🔑 User database (SQLite/PostgreSQL)

- ⚡ Enhanced NLP model (BERT or RoBERTa)

- 📊 Real-time sentiment analytics dashboard

- 🧾 Token-based usage limits (Pro tier)

## Folder Structure

```bash
Sentiment-Analyzer/
│
├── backend/        # FastAPI app + ML models
├── gateway/        # Go-based JWT API gateway
├── frontend/       # Streamlit UI
├── requirements.txt
└── README.md
```

---
<p align="center">  Built with code </p> 