from pathlib import Path
import random
import re

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from database import (
    create_tables,
    register_user,
    login_user,
    get_user,
    get_dashboard,
    get_vocabulary,
    get_quiz_questions,
    save_quiz_result,
    add_activity
)


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="SpeakMate AI",
    version="3.0.0"
)

create_tables()

if STATIC_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(STATIC_DIR)),
        name="static"
    )


# -------------------------------
# REQUEST MODELS
# -------------------------------

class SignupRequest(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=8, max_length=72)


class LoginRequest(BaseModel):
    email: str
    password: str


class ChatRequest(BaseModel):
    email: str
    message: str = Field(min_length=1, max_length=2000)


class QuizSubmitRequest(BaseModel):
    email: str
    answers: dict[str, int]


# -------------------------------
# HELPER FUNCTIONS
# -------------------------------

def normalise_email(email):
    return email.strip().lower()


def make_demo_reply(message, name="there"):
    original = message.strip()
    text = re.sub(r"\s+", " ", original.lower())

    if not text:
        return "Type a message and let's practise together."

    greetings = {
        "hi": f"Hi {name}! How are you today?",
        "hello": f"Hello {name}! What would you like to practise today?",
        "hey": f"Hey {name}! Let's practise English together.",
        "good morning": "Good morning! Tell me one thing you plan to do today.",
        "good evening": "Good evening! How was your day?",
        "good night": "Good night! Keep practising a little every day."
    }

    for key, reply in greetings.items():
        if text == key or text.startswith(key + " "):
            return reply

    if "how are you" in text or "how r u" in text:
        return "I'm doing well, thank you! How are you feeling today?"

    if "who are you" in text or "your name" in text:
        return (
            "I'm SpeakMate, your English and learning practice assistant. "
            "This project is currently running in Free Demo Mode."
        )

    if "what can you do" in text or text == "help":
        return (
            "I can help you practise everyday English, learn vocabulary, "
            "try basic grammar prompts, and prepare for Python interviews. "
            "Use the Dashboard tabs to open vocabulary and quiz activities."
        )

    if "python" in text:
        return (
            "Python is a high-level, interpreted programming language. "
            "It is used in automation, web development, data analysis and AI. "
            "Would you like to practise a Python interview question?"
        )

    if "interview" in text:
        return (
            "Let's practise! Question: What is a Python variable? "
            "Try answering in your own words. A variable is a name used "
            "to store a value."
        )

    if "vocabulary" in text or "new word" in text:
        words = [
            ("confident", "feeling sure about your abilities"),
            ("improve", "to make something better"),
            ("achieve", "to successfully reach a goal"),
            ("communicate", "to share information or ideas"),
            ("opportunity", "a chance to do something")
        ]

        word, meaning = random.choice(words)

        return (
            f"Today's word is '{word}'. It means {meaning}. "
            "Try writing one sentence with this word."
        )

    if "correct" in text and len(original.split()) > 2:
        return (
            "I can help with basic English practice, but this free demo "
            "does not have full AI grammar correction. Try writing a "
            "short sentence, and I can suggest a practice prompt."
        )

    if (
        "practice english" in text
        or "speak english" in text
        or "english practice" in text
    ):
        return (
            "Great! Answer this in English: "
            "What do you usually do in the morning?"
        )

    if "thank you" in text or "thanks" in text:
        return "You're welcome! Keep practising. Small steps make progress."

    if (
        "i am " in text
        or "my name is " in text
        or "i like " in text
    ):
        return (
            "Nice! That's a good start. Can you add one more sentence "
            "to explain a little more?"
        )

    prompts = [
        "Interesting! Can you tell me one more detail?",
        "Good effort. Try explaining that in one or two simple English sentences.",
        "Let's keep practising. Can you give me an example?",
        "I understand. What happened next?"
    ]

    return random.choice(prompts)


# -------------------------------
# HOME
# -------------------------------

@app.get("/")
def home():
    index_path = STATIC_DIR / "index.html"

    if not index_path.exists():
        raise HTTPException(
            status_code=404,
            detail="static/index.html not found"
        )

    return FileResponse(str(index_path))


# -------------------------------
# HEALTH CHECK
# -------------------------------

@app.get("/health")
def health():
    return {
        "status": "running",
        "app": "SpeakMate AI",
        "version": "3.0.0",
        "chat_mode": "FREE_DEMO",
        "api_required": False
    }


# -------------------------------
# SIGNUP
# -------------------------------

@app.post("/signup")
def signup(data: SignupRequest):
    email = normalise_email(data.email)

    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(
            status_code=400,
            detail="Enter a valid email address."
        )

    if not data.name.strip():
        raise HTTPException(
            status_code=400,
            detail="Name is required."
        )

    if len(data.password.encode("utf-8")) > 72:
        raise HTTPException(
            status_code=400,
            detail="Password is too long."
        )

    success = register_user(
        data.name.strip(),
        email,
        data.password
    )

    if not success:
        raise HTTPException(
            status_code=409,
            detail="This email is already registered."
        )

    return {
        "success": True,
        "message": "Account created successfully!"
    }


# -------------------------------
# LOGIN
# -------------------------------

@app.post("/login")
def login(data: LoginRequest):
    email = normalise_email(data.email)

    if not login_user(email, data.password):
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password."
        )

    user = get_user(email)

    return {
        "success": True,
        "message": "Login successful!",
        "email": email,
        "name": user["name"] if user else "Learner"
    }


# -------------------------------
# CHAT
# -------------------------------

@app.post("/chat")
def chat(data: ChatRequest):
    email = normalise_email(data.email)
    user = get_user(email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Please log in again."
        )

    reply = make_demo_reply(
        data.message,
        user["name"]
    )

    add_activity(email, "chat", 1)

    return {
        "success": True,
        "reply": reply,
        "mode": "FREE_DEMO"
    }


# -------------------------------
# DASHBOARD
# -------------------------------

@app.get("/api/dashboard")
def dashboard(email: str):
    email = normalise_email(email)
    user = get_user(email)

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Please log in again."
        )

    return {
        "success": True,
        "name": user["name"],
        **get_dashboard(email)
    }


# -------------------------------
# VOCABULARY
# -------------------------------

@app.get("/api/vocabulary")
def vocabulary():
    return {
        "success": True,
        "words": get_vocabulary()
    }


# -------------------------------
# QUIZ - 50 QUESTIONS
# -------------------------------

@app.get("/api/quiz")
def quiz():
    questions = get_quiz_questions()

    public_questions = [
        {
            "id": q["id"],
            "question": q["question"],
            "options": q["options"],
            "category": q.get("category", "General"),
            "level": q.get("level", "Beginner")
        }
        for q in questions
    ]

    return {
        "success": True,
        "total_questions": len(public_questions),
        "questions": public_questions
    }


# -------------------------------
# QUIZ SUBMISSION
# -------------------------------

@app.post("/api/quiz/submit")
def submit_quiz(data: QuizSubmitRequest):
    email = normalise_email(data.email)

    if not get_user(email):
        raise HTTPException(
            status_code=401,
            detail="Please log in again."
        )

    result = save_quiz_result(
        email,
        data.answers
    )

    return {
        "success": True,
        **result
    }


# -------------------------------
# PROGRESS
# -------------------------------

@app.get("/api/progress")
def progress(email: str):
    email = normalise_email(email)

    if not get_user(email):
        raise HTTPException(
            status_code=401,
            detail="Please log in again."
        )

    return {
        "success": True,
        **get_dashboard(email)
    }


# -------------------------------
# STARTUP
# -------------------------------

@app.on_event("startup")
def startup():
    print("--------------------------------")
    print("SpeakMate AI Started")
    print("Version: 3.0.0")
    print("Mode: FREE DEMO")
    print("OpenAI API: Not Required")
    print("--------------------------------")