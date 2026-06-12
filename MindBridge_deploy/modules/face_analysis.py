
from deepface import DeepFace
import cv2
import numpy as np
import base64
import os
from IPython.display import display, Javascript
from google.colab.output import eval_js

# Emotion to wellness score mapping
emotion_scores = {
    "happy": 9.0,
    "surprise": 7.0,
    "neutral": 6.0,
    "fear": 3.5,
    "sad": 2.5,
    "angry": 2.0,
    "disgust": 2.0
}

def capture_photo():
    """Capture photo from webcam inside Colab"""
    js = Javascript("""
        async function takePhoto() {
            const div = document.createElement('div');
            const capture = document.createElement('button');
            capture.textContent = '📸 Click to Capture Photo';
            capture.style.fontSize = '16px';
            capture.style.padding = '10px 20px';
            capture.style.margin = '10px';
            capture.style.cursor = 'pointer';
            capture.style.backgroundColor = '#4CAF50';
            capture.style.color = 'white';
            capture.style.border = 'none';
            capture.style.borderRadius = '5px';
            div.appendChild(capture);

            const video = document.createElement('video');
            video.style.display = 'block';
            video.style.margin = '10px';
            div.appendChild(video);
            document.body.appendChild(div);

            const stream = await navigator.mediaDevices.getUserMedia({video: true});
            video.srcObject = stream;
            await video.play();

            await new Promise((resolve) => capture.onclick = resolve);

            const canvas = document.createElement('canvas');
            canvas.width = video.videoWidth;
            canvas.height = video.videoHeight;
            canvas.getContext('2d').drawImage(video, 0, 0);
            stream.getTracks().forEach(track => track.stop());
            div.remove();
            return canvas.toDataURL('image/jpeg', 0.8);
        }
        takePhoto()
    """)
    display(js)
    data = eval_js('takePhoto()')
    binary = base64.b64decode(data.split(',')[1])
    img_array = np.frombuffer(binary, dtype=np.uint8)
    img = cv2.imdecode(img_array, cv2.IMREAD_COLOR)
    return img

def analyze_face(img=None, img_path=None):
    print("\n📸 Analyzing facial emotion...\n")
    try:
        if img is not None:
            # Analyze from image array
            result = DeepFace.analyze(
                img_path=img,
                actions=["emotion"],
                enforce_detection=False
            )
        else:
            result = DeepFace.analyze(
                img_path=img_path,
                actions=["emotion"],
                enforce_detection=False
            )

        if isinstance(result, list):
            result = result[0]

        dominant_emotion = result["dominant_emotion"]
        emotions = result["emotion"]
        confidence = round(emotions[dominant_emotion], 2)
        wellness_score = emotion_scores.get(dominant_emotion, 5.0)

        print(f"😊 Dominant Emotion : {dominant_emotion.upper()}")
        print(f"📊 Confidence       : {confidence}%")
        print(f"💚 Face Score       : {wellness_score}/10")
        print(f"\n🎭 All Emotions Detected:")
        for emotion, score in sorted(emotions.items(), key=lambda x: x[1], reverse=True):
            bar = "█" * int(score / 10)
            print(f"   {emotion:<10}: {bar} {round(score, 1)}%")

        return {
            "dominant_emotion": dominant_emotion,
            "confidence": confidence,
            "wellness_score": wellness_score,
            "all_emotions": emotions
        }

    except Exception as e:
        print(f"❌ Error analyzing face: {e}")
        return {
            "dominant_emotion": "neutral",
            "confidence": 0,
            "wellness_score": 5.0,
            "all_emotions": {}
        }
