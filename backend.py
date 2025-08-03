import pytesseract
from PIL import ImageGrab
from openai import OpenAI
from dotenv import load_dotenv
import os
from flask import Flask, request, jsonify
from flask_cors import CORS

load_dotenv(".env")
client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=os.getenv("GITHUB_TOKEN"),
)

screen_text = ""
chat_history = [
    {"role": "system", "content": "You're an assistant that describes and answers questions about what the user sees on their screen based on OCR text."}
]

app = Flask(__name__)
CORS(app)

def take_screenshot():
    return ImageGrab.grab()

def extract_text(image):
    return pytesseract.image_to_string(image).strip()

@app.route('/summarize', methods=['POST'])
def summarize_screen():
    global screen_text, chat_history
    try:
        image = take_screenshot()
        screen_text = extract_text(image)

        if not screen_text:
            return jsonify({"summary": "There's no readable text on the screen."})

        chat_history.append({
            "role": "user",
            "content": f"Here's what I see on my screen:\n{screen_text}\n\nPlease summarize it."
        })

        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=chat_history,
            temperature=0.5,
            max_tokens=500
        )

        summary = response.choices[0].message.content
        chat_history.append({"role": "assistant", "content": summary})
        return jsonify({"summary": summary})
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/followup', methods=['POST'])
def handle_followup():
    global chat_history
    try:
        user_input = request.json.get('user_input', '')
        if not user_input:
            return jsonify({"error": "No user_input provided."}), 400

        chat_history.append({"role": "user", "content": user_input})
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=chat_history,
            temperature=0.7,
            max_tokens=500
        )
        reply = response.choices[0].message.content
        chat_history.append({"role": "assistant", "content": reply})
        return jsonify({"reply": reply})
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(port=5005)