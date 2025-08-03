import pytesseract
from PIL import ImageGrab
from openai import OpenAI
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv(".env")

# Initialize OpenAI client
client = OpenAI(
    base_url="https://models.inference.ai.azure.com",
    api_key=os.getenv("GITHUB_TOKEN"),
)

# Global state for screen text and chat history
screen_text = ""
chat_history = [
    {
        "role": "system",
        "content": (
            "You're an assistant that describes and answers questions about what the user sees "
            "on their screen based on OCR text."
        ),
    }
]

def take_screenshot():
    """Capture the current screen and return a PIL Image."""
    return ImageGrab.grab()

def extract_text(image):
    """Extract text from a PIL Image using pytesseract."""
    return pytesseract.image_to_string(image).strip()

def summarize_screen():
    """
    Capture the screen, extract text, and get a summary from the language model.
    Returns the summary string.
    """
    global screen_text, chat_history

    image = take_screenshot()
    screen_text = extract_text(image)

    if not screen_text:
        return "There's no readable text on the screen."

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
    return summary

def handle_followup(user_input):
    """
    Handle a follow-up question from the user based on the current chat history.
    Returns the assistant's reply string.
    """
    global chat_history

    chat_history.append({"role": "user", "content": user_input})
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=chat_history,
        temperature=0.7,
        max_tokens=500
    )
    reply = response.choices[0].message.content
    chat_history.append({"role": "assistant", "content": reply})
    return reply

# The module now only contains backend logic and can be imported into a Flask app or other backend service.