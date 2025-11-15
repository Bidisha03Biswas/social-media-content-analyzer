from textblob import TextBlob

@app.post("/analyze/")
async def analyze_text(data: dict):
    text = data.get("text", "")
    if not text:
        return {"error": "No text provided"}

    blob = TextBlob(text)
    sentiment = "Positive" if blob.sentiment.polarity > 0 else "Negative" if blob.sentiment.polarity < 0 else "Neutral"

    word_count = len(text.split())
    readability = "Easy" if word_count < 100 else "Moderate" if word_count < 250 else "Hard"

    suggestions = []
    if sentiment == "Negative":
        suggestions.append("Try making the tone more positive or encouraging.")
    if readability == "Hard":
        suggestions.append("Consider shortening sentences or simplifying language.")
    if len(text.split()) < 50:
        suggestions.append("Add more details to make your post engaging.")

    return {
        "sentiment": sentiment,
        "readability": readability,
        "suggestions": " ".join(suggestions) or "Looks good!"
    }
