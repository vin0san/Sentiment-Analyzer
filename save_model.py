from transformers import pipeline
import os

os.makedirs('backend/models', exist_ok=True)

classifier = pipeline('sentiment-analysis', model='distilbert-base-uncased-finetuned-sst-2-english')
classifier.save_pretrained('backend/models/distilbert-sentiment-model')
print("Model saved to 'backend/models/distilbert-sentiment-model'")
