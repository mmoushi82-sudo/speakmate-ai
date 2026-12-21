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


# ==========================================
# APP CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="SpeakMate AI",
    version="4.0.0",
    description="English practice and Python interview assistant"
)

create_tables()

if STATIC_DIR.exists():
    app.mount(
        "/static",
        StaticFiles(directory=str(STATIC_DIR)),
        name="static"
    )


# ==========================================
# REQUEST MODELS
# ==========================================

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


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def normalise_email(email):
    return email.strip().lower()


# ==========================================
# IMPROVED FREE DEMO CHAT
# ==========================================

def make_demo_reply(message, name="there"):

    original = message.strip()
    text = re.sub(r"\s+", " ", original.lower()).strip()

    if not text:
        return "Please type something. Let's practise English together!"

    # Greetings
    if re.fullmatch(r"(hi|hello|hey|hii|hiii)[!. ]*", text):
        return (
            f"Hello {name}! How are you today? "
            "What did you do today?"
        )

    if "good morning" in text:
        return (
            "Good morning! How did you sleep? "
            "What are your plans for today?"
        )

    if "good afternoon" in text:
        return (
            "Good afternoon! How is your day going? "
            "Have you had lunch?"
        )

    if "good evening" in text:
        return (
            "Good evening! How was your day? "
            "Tell me one interesting thing about it."
        )

    if "good night" in text:
        return "Good night! Keep practising English every day. See you tomorrow!"

    # Common questions
    if "how are you" in text or "how r u" in text:
        return (
            "I'm doing well, thank you! "
            "How are you feeling today? "
            "What have you been doing?"
        )

    if "who are you" in text or "what is your name" in text:
        return (
            "I'm SpeakMate AI, your English practice assistant. "
            "I help you practise everyday conversations, vocabulary "
            "and Python interview questions."
        )

    if "what can you do" in text or text == "help":
        return (
            "I can help with everyday English conversations, "
            "vocabulary practice, basic grammar prompts and "
            "Python interview preparation. "
            "Which one would you like to practise?"
        )

    if "where are you" in text:
        return (
            "I'm an online assistant. "
            "What about you? Which city are you from?"
        )

    # Introduction
    if "my name is " in text:
        person = original.split("my name is", 1)[-1].strip(" .!?")
        return (
            f"Nice to meet you, {person}! "
            "What do you do? Are you studying or working?"
        )

    if "i am " in text or "i'm " in text:
        return (
            "That's nice! Can you tell me a little more about yourself? "
            "What do you enjoy doing in your free time?"
        )

    if "i am from " in text or "i'm from " in text:
        return (
            "That's interesting! What do you like most about your city? "
            "Tell me about your favourite place there."
        )

    if "i live in " in text:
        return (
            "That's nice! How long have you lived there? "
            "What is your favourite thing about that place?"
        )

    if "i like " in text or "i love " in text:
        return (
            "That's great! Why do you enjoy it? "
            "How often do you do it?"
        )

    if "i want to " in text:
        return (
            "That's a good goal! What made you interested in that? "
            "Tell me more about your plan."
        )

    if "i don't know" in text or "i do not know" in text:
        return (
            "That's okay! Learning takes time. "
            "Would you like me to explain it with a simple example?"
        )

    # English learning
    if (
        "practice english" in text
        or "speak english" in text
        or "improve my english" in text
    ):
        return (
            "Let's practise! Imagine we just met for the first time. "
            "Tell me about yourself in three simple sentences."
        )

    if "grammar" in text:
        return (
            "Let's learn grammar! A simple sentence usually has "
            "a subject and a verb. Example: I play cricket. "
            "Would you like to practise making sentences?"
        )

    if "correct" in text or "correction" in text:
        return (
            "Send me your English sentence. "
            "I can give you a basic practice suggestion. "
            "Full AI grammar correction is not available in this demo."
        )

    if "meaning of " in text or "what does " in text:
        return (
            "Tell me the exact English word you want to learn. "
            "I'll try to explain it with a simple example."
        )

    # Python
    if "python" in text:

        if "variable" in text:
            return (
                "A variable is a name used to store a value in Python. "
                "Example: age = 21. Here, age is the variable. "
                "Would you like another Python question?"
            )

        if "list" in text:
            return (
                "A list is an ordered and changeable collection "
                "of items in Python. Example: fruits = ['apple', 'mango']. "
                "Can you tell me one use of a list?"
            )

        if "tuple" in text:
            return (
                "A tuple is an ordered collection that cannot be changed "
                "after creation. Example: numbers = (10, 20, 30). "
                "Do you know the difference between a list and tuple?"
            )

        if "function" in text:
            return (
                "A function is a reusable block of code. "
                "We create a function using the def keyword. "
                "Example: def greet(): print('Hello')."
            )

        if "loop" in text:
            return (
                "A loop repeats a block of code. Python has for loops "
                "and while loops. Can you give me an example?"
            )

        if "dictionary" in text:
            return (
                "A dictionary stores data as key-value pairs. "
                "Example: student = {'name': 'Moushi', 'age': 21}."
            )

        return (
            "Python is a high-level programming language used in "
            "automation, web development, data analysis and AI. "
            "Which Python topic are you learning now?"
        )

    # Interview
    if "interview" in text:
        return (
            "Let's practise a Python interview question! "
            "What is a variable in Python? "
            "Try answering in your own words."
        )

    if "job" in text or "career" in text:
        return (
            "That's an important topic! "
            "What kind of job are you interested in? "
            "Let's practise explaining your career goals in English."
        )

    # Vocabulary
    if "vocabulary" in text or "new word" in text:
        words = [
            ("confident", "feeling sure about your abilities"),
            ("improve", "to make something better"),
            ("achieve", "to successfully reach a goal"),
            ("communicate", "to share information or ideas"),
            ("opportunity", "a chance to do something"),
            ("creative", "having new and original ideas"),
            ("patient", "able to wait calmly"),
            ("successful", "achieving a desired goal"),
            ("curious", "wanting to learn something"),
            ("responsible", "being trusted to do something")
        ]

        word, meaning = random.choice(words)

        return (
            f"Today's word is '{word}'. "
            f"It means {meaning}. "
            f"Example: I want to become a confident speaker. "
            "Can you make your own sentence?"
        )

    # Daily conversation
    if "food" in text or "eat" in text or "biryani" in text:
        return (
            "Food is always an interesting topic! "
            "What is your favourite dish? "
            "Do you enjoy cooking too?"
        )

    if "cricket" in text or "volleyball" in text or "football" in text:
        return (
            "That's a fun activity! "
            "Do you play it with your friends or watch it? "
            "Tell me about your experience."
        )

    if "family" in text:
        return (
            "Family is important. "
            "Can you tell me about your family? "
            "What do you enjoy doing together?"
        )

    if "friend" in text:
        return (
            "Friends make life interesting! "
            "What do you usually enjoy doing with your friends?"
        )

    if "today" in text or "my day" in text:
        return (
            "Tell me three things about your day. "
            "What did you do in the morning, afternoon and evening?"
        )

    # Thanks and goodbye
    if "thank you" in text or "thanks" in text:
        return (
            "You're welcome! You're doing well. "
            "Let's keep practising English!"
        )

    if text in ["bye", "goodbye", "see you"]:
        return (
            "Goodbye! It was nice practising with you. "
            "Keep learning and have a great day!"
        )

    # General questions
    if text.endswith("?"):
        return (
            "That's an interesting question! "
            "This free demo has limited built-in knowledge. "
            "Can you give me a little more context? "
            "I'll help you practise explaining it in English."
        )

    # Other messages
    responses = [
        "That's interesting! Can you explain a little more about it?",
        "Good effort! Can you give me one example?",
        "I understand. What happened after that?",
        "Nice! Can you tell me why you feel that way?",
        "Let's continue our conversation. What else would you like to share?",
        "Good sentence! Can you make another sentence using the same idea?",
        "Interesting answer! Can you describe your experience in more detail?"
    ]

    return random.choice(responses)


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    index_path = STATIC_DIR / "index.html"

    if not index_path.exists():
        raise HTTPException(
            status_code=404,
            detail="static/index.html not found"
        )

    return FileResponse(str(index_path))


# ==========================================
# HEALTH CHECK
# ==========================================

@app.get("/health")
def health():

    return {
        "status": "running",
        "app": "SpeakMate AI",
        "version": "4.0.0",
        "chat_mode": "FREE_DEMO",
        "api_required": False
    }


# ==========================================
# SIGNUP
# ==========================================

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


# ==========================================
# LOGIN
# ==========================================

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


# ==========================================
# CHAT
# ==========================================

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


# ==========================================
# DASHBOARD
# ==========================================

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


# ==========================================
# VOCABULARY
# ==========================================

@app.get("/api/vocabulary")
def vocabulary():

    return {
        "success": True,
        "words": get_vocabulary()
    }


# ==========================================
# QUIZ
# ==========================================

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


# ==========================================
# QUIZ SUBMISSION
# ==========================================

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


# ==========================================
# PROGRESS
# ==========================================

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


# ==========================================
# STARTUP
# ==========================================

@app.on_event("startup")
def startup():

    print("--------------------------------")
    print("SpeakMate AI Started")
    print("Version: 4.0.0")
    print("Mode: FREE DEMO")
    print("OpenAI API: Not Required")
    print("--------------------------------")
