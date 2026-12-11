from transformers import pipeline
_classifier = None
def ai_probability(path, model_id):
    """Probability (0-1) that the image is AI-generated, from a pretrained classifier."""
    global _classifier
    if _classifier is None:
        _classifier = pipeline("image-classification", model=model_id)
    for item in _classifier(path):
        label = item["label"].lower()
        if "ai" in label or "fake" in label or "synthetic" in label:
            return float(item["score"])
    return 0.0