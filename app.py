from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import requests
import json

app = Flask(__name__)
CORS(app)

API_KEY = "AIzaSyCZQbif92P7LjuYy9vHHfwpkG5jdr1JZuY"

# Load dataset safely
try:
    with open("medical_data.json") as f:
        medical_data = json.load(f)
except FileNotFoundError:
    medical_data = {}

SYSTEM_PROMPT = (
    "You are a friendly medical assistant. "
    "Give simple health advice and home remedies. "
    "Do not diagnose diseases. "
    "Keep answers short and clear."
)

# Try models in order until one works
GEMINI_MODELS = [
    "gemini-1.5-flash",
    "gemini-1.5-pro",
    "gemini-pro",
    "gemini-2.0-flash",
]

def call_gemini(user_msg: str) -> str:
    """Try each Gemini model until one succeeds. Returns the AI reply text."""
    prompt = SYSTEM_PROMPT + "\nUser: " + user_msg

    for model in GEMINI_MODELS:
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/"
            f"{model}:generateContent?key={API_KEY}"
        )
        payload = {
            "contents": [{"parts": [{"text": prompt}]}]
        }

        try:
            res = requests.post(url, json=payload, timeout=15)
            data = res.json()

            # Gemini returns an error dict when the model isn't available
            if "error" in data:
                print(f"Model {model} error: {data['error'].get('message')}")
                continue

            # Safely dig out the text
            text = (
                data
                .get("candidates", [{}])[0]
                .get("content", {})
                .get("parts", [{}])[0]
                .get("text", "")
                .strip()
            )

            if text:
                return text          # ✅ success

            print(f"Model {model} returned empty text, trying next.")

        except requests.exceptions.Timeout:
            print(f"Model {model} timed out, trying next.")
        except Exception as e:
            print(f"Model {model} unexpected error: {e}")

    return None   # all models failed


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_msg = (request.json or {}).get("message", "").strip().lower()

    if not user_msg:
        return jsonify({"reply": "Please type a symptom or question!"})

    # ── 1. Dataset lookup ──────────────────────────────────────────────────
    dataset_reply = ""
    for symptom, data in medical_data.items():
        if symptom in user_msg:
            dataset_reply = f"💡 {data.get('advice', '')}\n⚠️ {data.get('doctor', '')}"
            break

    # ── 2. Gemini call ─────────────────────────────────────────────────────
    ai_text = call_gemini(user_msg)

    if ai_text is None:
        # Gemini totally unavailable — still return dataset info if we have it
        if dataset_reply:
            return jsonify({"reply": dataset_reply + "\n\n⚠️ AI unavailable right now."})
        return jsonify({"reply": "⚠️ Could not reach the AI. Please try again in a moment."})

    # ── 3. Combine and return ──────────────────────────────────────────────
    parts = []
    if dataset_reply:
        parts.append(dataset_reply)
    parts.append("🤖 " + ai_text)

    return jsonify({"reply": "\n\n".join(parts)})


if __name__ == "__main__":
    app.run(debug=True)