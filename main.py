from flask import Flask, request, jsonify, send_from_directory
from transformers import pipeline
from gtts import gTTS
from flask import Flask, render_template, request, jsonify
import os

app = Flask(__name__, template_folder="templates", static_folder="static")

# Static folder set for serving audio files
STATIC_FOLDER = "static"
if not os.path.exists(STATIC_FOLDER):
    os.makedirs(STATIC_FOLDER)

# Summarization model load (specific model set)
summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")


if not os.path.exists("output"):
    os.makedirs("output")

@app.route('/')
def home():
    # Frontpage.html ko render karega
    return render_template("template.html")

@app.route('/summarize', methods=['POST'])
def summarize_text():
    data = request.get_json()
    text = data.get("text", "")

    if not text.strip():
        return jsonify({"error": "Text is required"}), 400

    # Summarize text
    summary = summarizer(text, max_length=100, min_length=30, do_sample=False)[0]['summary_text']

    # Save summary to text file (optional)
    summary_file = os.path.join(STATIC_FOLDER, "summary.txt")
    with open(summary_file, "w", encoding="utf-8") as f:
        f.write(summary)

    # Convert summary to speech (saved inside static folder)
    audio_file = os.path.join(STATIC_FOLDER, "summary.mp3")
    tts = gTTS(text=summary, lang='en')
    tts.save(audio_file)

    # Response with summary + audio URL
    return jsonify({
        "summary": summary,
        "audio_url": "/static/summary.mp3"
    })

# Static route to serve audio
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(STATIC_FOLDER, filename)

if __name__ == "__main__":
    app.run(debug=True)
