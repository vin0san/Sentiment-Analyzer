from fastapi import FastAPI
from pydantic import BaseModel
from transformers import pipeline
import joblib
import re

app = FastAPI()

baseline_model = None
baseline_vectorizer = None
classifier = None

class TextInput(BaseModel):
    text: str

def clean_tweet(text: str) -> str:
    text = text.lower()
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    text = re.sub(r"[^a-zA-Z\s]", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

@app.on_event("startup")
def load_model():
    global baseline_model, baseline_vectorizer, classifier

    # Free Tier
    baseline_model = joblib.load('models/logistic-sentiment-model/baseline.pkl')
    baseline_vectorizer = joblib.load('models/logistic-sentiment-model/vectorizer.pkl')
    # Advanced Tier
    classifier = pipeline('sentiment-analysis', model='models/distilbert-sentiment-model')
@app.post("/predict_free")
def predict(data: TextInput):
    if baseline_model is None or baseline_vectorizer is None:
        return {"error": "Baseline model not loaded."}
    
    cleaned_text = clean_tweet(data.text)
    result = baseline_model.predict(baseline_vectorizer.transform([cleaned_text]))[0]
    sentiment = "POSITIVE" if result == 1 else "NEGATIVE"
    return {
        "input_text": data.text,
        "predicted_sentiment": sentiment
        }

@app.post("/predict_advanced")
def predict_advanced(data: TextInput):
    if classifier is None:
        return {"error": "Advanced model not loaded."}
    
    clean_text = clean_tweet(data.text)

    result = classifier(clean_text)[0]
    return {
        "input_text": data.text,
        "predicted_sentiment": result['label'],
        "confidence_score": round(result['score'], 4)
    }
