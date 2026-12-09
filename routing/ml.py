import csv
from pathlib import Path
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
BASE = Path(__file__).resolve().parent
DATA = BASE / "data" / "training.csv"
MODEL = BASE / "data" / "classifier.joblib"
MIN_CONFIDENCE = 0.30
KEYWORDS = {
    "water": ["water", "borewell", "tap", "pipeline", "tank", "well", "lake"],
    "sanitation": ["garbage", "toilet", "drain", "sewage", "waste", "dustbin", "sanitation"],
    "energy": ["electricity", "power cut", "transformer", "street light", "solar", "voltage"],
    "health": ["hospital", "doctor", "medicine", "fever", "dengue", "ambulance", "clinic"],
    "agriculture": ["crop", "farmer", "irrigation", "soil", "seed", "harvest", "paddy"],
    "livelihood": ["job", "unemployed", "income", "skill", "self help group", "vendor", "loan"],
}
_model = None
def train(test_size=0.2):
    """Train on training.csv, save the model, and return held-out accuracy."""
    with open(DATA, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    texts = [r["text"] for r in rows]
    labels = [r["category"] for r in rows]
    x_train, x_test, y_train, y_test = train_test_split(
        texts, labels, test_size=test_size, random_state=42, stratify=labels)
    pipe = make_pipeline(
        TfidfVectorizer(ngram_range=(1, 2), stop_words="english", sublinear_tf=True),
        LogisticRegression(max_iter=2000, C=10))
    pipe.fit(x_train, y_train)
    accuracy = accuracy_score(y_test, pipe.predict(x_test))
    pipe.fit(texts, labels)          # final model uses all rows
    joblib.dump(pipe, MODEL)
    return accuracy
def keyword_category(text):
    text = text.lower()
    best, best_hits = "other", 0
    for category, words in KEYWORDS.items():
        hits = sum(1 for w in words if w in text)
        if hits > best_hits:
            best, best_hits = category, hits
    return best
def predict_category(text):
    global _model
    if _model is None and MODEL.exists():
        _model = joblib.load(MODEL)
    if _model is not None:
        probs = _model.predict_proba([text])[0]
        i = int(probs.argmax())
        if probs[i] >= MIN_CONFIDENCE:
            return str(_model.classes_[i])
    return keyword_category(text)
