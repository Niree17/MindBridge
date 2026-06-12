
from transformers import pipeline
from google import genai
import os
import time

sentiment_model = pipeline(
    "sentiment-analysis",
    model="distilbert-base-uncased-finetuned-sst-2-english"
)

distortion_patterns = {
    "always/never thinking": ["always", "never", "every time", "constantly"],
    "catastrophizing": ["disaster", "terrible", "horrible", "ruined", "worst"],
    "mind reading": ["they hate", "nobody cares", "everyone thinks", "they think"],
    "self-blame": ["my fault", "i failed", "i ruined", "because of me"],
    "hopelessness": ["no point", "give up", "cant go on", "whats the use", "hopeless"]
}

def detect_distortions(text):
    text_lower = text.lower()
    found = []
    for distortion, keywords in distortion_patterns.items():
        for kw in keywords:
            if kw in text_lower:
                found.append(distortion)
                break
    return list(set(found))

def analyze_sentiment(text):
    result = sentiment_model(text[:512])[0]
    return result["label"], round(result["score"] * 10, 2)

def get_wellness_score(sentiment_label, confidence, distortions):
    base_score = confidence if sentiment_label == "POSITIVE" else 10 - confidence
    penalty = len(distortions) * 1.5
    return max(1, round(base_score - penalty, 1))

def get_gemini_response(text, score, distortions):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    distortion_text = ", ".join(distortions) if distortions else "none detected"
    prompt = f"""
You are a compassionate mental wellness assistant for college students.
A student wrote: "{text}"
Wellness Score: {score}/10
Cognitive distortions detected: {distortion_text}
Give a SHORT (3-4 sentences) warm, supportive response that:
1. Acknowledges their feelings
2. Gently challenges any distortions if present
3. Suggests ONE simple micro-action they can take right now
"""
    for attempt in range(4):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" in str(e) and attempt < 3:
                wait = (attempt + 1) * 15
                print(f"⏳ Gemini busy, retrying in {wait}s... ({attempt+1}/4)")
                time.sleep(wait)
            else:
                return "MindBridge is temporarily unavailable. Please try again in a moment."

def analyze_text(text):
    print("\n🔍 Analyzing your journal entry...\n")
    sentiment, confidence = analyze_sentiment(text)
    distortions = detect_distortions(text)
    score = get_wellness_score(sentiment, confidence, distortions)
    gemini_reply = get_gemini_response(text, score, distortions)
    print(f"📊 Sentiment     : {sentiment} (confidence: {confidence}/10)")
    print(f"🧠 Distortions   : {distortions if distortions else 'None detected'}")
    print(f"💚 Wellness Score: {score}/10")
    print(f"\n🤖 MindBridge says:\n{gemini_reply}")
    return {
        "sentiment": sentiment,
        "confidence": confidence,
        "distortions": distortions,
        "wellness_score": score,
        "response": gemini_reply
    }
