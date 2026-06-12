
import os
import sqlite3
import time
from datetime import datetime
from google import genai

WEIGHTS = {
    "text": 0.45,
    "face": 0.30,
    "voice": 0.25
}

def calculate_fusion_score(text_score, face_score, voice_score):
    final_score = (
        text_score * WEIGHTS["text"] +
        face_score * WEIGHTS["face"] +
        voice_score * WEIGHTS["voice"]
    )
    return round(final_score, 1)

def get_wellness_label(score):
    if score >= 8:
        return "Thriving", "🌟"
    elif score >= 6:
        return "Doing Well", "😊"
    elif score >= 4:
        return "Struggling Slightly", "😐"
    elif score >= 2:
        return "Needs Attention", "😔"
    else:
        return "Crisis Alert", "🆘"

def get_final_gemini_response(text, text_score, face_emotion, face_score, voice_label, voice_score, final_score):
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    prompt = f"""
You are MindBridge, a compassionate AI mental wellness companion for college students in India.

Here is today's multi-modal wellness analysis for a student:

JOURNAL ENTRY: "{text}"
TEXT SENTIMENT SCORE: {text_score}/10
FACIAL EMOTION: {face_emotion} (score: {face_score}/10)
VOICE ENERGY: {voice_label} (score: {voice_score}/10)
OVERALL WELLNESS SCORE: {final_score}/10

Based on ALL THREE signals, give a warm, personalized response (5-6 sentences) that:
1. Acknowledges what you noticed across text, face, and voice
2. Validates their feelings genuinely
3. Points out any mismatch (e.g. text says sad but face shows neutral)
4. Gives 2 specific micro-actions they can do RIGHT NOW
5. Ends with an encouraging note

Keep it conversational, warm, and specific — not generic.
"""
    # Retry up to 3 times if server is busy
    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            return response.text
        except Exception as e:
            if "503" in str(e) and attempt < 2:
                print(f"⏳ Gemini busy, retrying in 10 seconds... (attempt {attempt+1}/3)")
                time.sleep(10)
            else:
                return f"MindBridge is temporarily unavailable. Your wellness score is {final_score}/10. Please try again shortly."

def save_to_database(final_score, text_score, face_score, voice_score, face_emotion, wellness_label):
    db_path = "/app/database/wellness.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS wellness_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            time TEXT,
            final_score REAL,
            text_score REAL,
            face_score REAL,
            voice_score REAL,
            face_emotion TEXT,
            wellness_label TEXT
        )
    """)
    now = datetime.now()
    cursor.execute("""
        INSERT INTO wellness_log
        (date, time, final_score, text_score, face_score, voice_score, face_emotion, wellness_label)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        now.strftime("%Y-%m-%d"),
        now.strftime("%H:%M:%S"),
        final_score, text_score, face_score,
        voice_score, face_emotion, wellness_label
    ))
    conn.commit()
    conn.close()
    print("✅ Wellness data saved to database!")

def get_mood_trend():
    db_path = "/app/database/wellness.db"
    if not os.path.exists(db_path):
        return []
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT date, final_score, wellness_label
        FROM wellness_log
        ORDER BY id DESC
        LIMIT 7
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows

def run_full_analysis(text, text_result, face_result, voice_result):
    print("\n" + "="*50)
    print("🧠 MINDBRIDGE WELLNESS ANALYSIS")
    print("="*50)

    text_score = text_result["wellness_score"]
    face_score = face_result["wellness_score"]
    voice_score = voice_result["wellness_score"]
    face_emotion = face_result["dominant_emotion"]
    voice_label = voice_result["label"]

    final_score = calculate_fusion_score(text_score, face_score, voice_score)
    wellness_label, emoji = get_wellness_label(final_score)

    print(f"\n📊 SCORE BREAKDOWN:")
    print(f"   📝 Text Score  : {text_score}/10")
    print(f"   📸 Face Score  : {face_score}/10  ({face_emotion})")
    print(f"   🎤 Voice Score : {voice_score}/10  ({voice_label})")
    print(f"\n{'='*50}")
    print(f"   {emoji} FINAL WELLNESS SCORE: {final_score}/10")
    print(f"   STATUS: {wellness_label}")
    print(f"{'='*50}")

    if final_score <= 2.5:
        print("\n🆘 CRISIS ALERT:")
        print("   We noticed you might be really struggling.")
        print("   Please reach out:")
        print("   📞 iCall: 9152987821")
        print("   📞 Vandrevala: 1860-2662-345")

    print("\n🤖 MindBridge AI Response:")
    print("-"*50)
    gemini_response = get_final_gemini_response(
        text, text_score, face_emotion,
        face_score, voice_label, voice_score, final_score
    )
    print(gemini_response)

    trend = get_mood_trend()
    if trend:
        print("\n📈 YOUR RECENT MOOD TREND:")
        print("-"*50)
        for row in reversed(trend):
            date, score, label = row
            bar = "█" * int(score)
            print(f"   {date} : {bar} {score}/10 — {label}")

    save_to_database(final_score, text_score, face_score, voice_score, face_emotion, wellness_label)

    return {
        "final_score": final_score,
        "wellness_label": wellness_label,
        "gemini_response": gemini_response
    }
