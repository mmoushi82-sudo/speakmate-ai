import sqlite3
import bcrypt
import json
from pathlib import Path
from datetime import date


# --------------------------------
# DATABASE CONFIGURATION
# --------------------------------

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "speakmate.db"


def get_connection():
    connection = sqlite3.connect(str(DB_PATH))
    connection.row_factory = sqlite3.Row
    return connection


# --------------------------------
# VOCABULARY DATA
# --------------------------------

VOCABULARY = [
    {
        "word": "Confident",
        "meaning": "Feeling sure about your abilities.",
        "example": "I am confident about my interview."
    },
    {
        "word": "Improve",
        "meaning": "To make something better.",
        "example": "I want to improve my English."
    },
    {
        "word": "Achieve",
        "meaning": "To successfully reach a goal.",
        "example": "I want to achieve my career goals."
    },
    {
        "word": "Communicate",
        "meaning": "To share information or ideas.",
        "example": "I communicate with my team."
    },
    {
        "word": "Opportunity",
        "meaning": "A chance to do something.",
        "example": "This job is a good opportunity."
    },
    {
        "word": "Creative",
        "meaning": "Having the ability to create new ideas.",
        "example": "She is a creative person."
    },
    {
        "word": "Responsible",
        "meaning": "Having a duty to do something.",
        "example": "I am responsible for this task."
    },
    {
        "word": "Knowledge",
        "meaning": "Information and understanding gained through learning.",
        "example": "Knowledge helps us grow."
    },
    {
        "word": "Experience",
        "meaning": "Knowledge gained by doing something.",
        "example": "I want to gain work experience."
    },
    {
        "word": "Develop",
        "meaning": "To grow or improve something.",
        "example": "I want to develop my skills."
    }
]


# --------------------------------
# QUIZ DATA - 50 QUESTIONS
# --------------------------------

QUESTION_DATA = [
    ("What is Python?", ["A programming language", "An operating system", "A browser", "A database"], 0, "Python", "Beginner"),
    ("Which symbol is used for comments in Python?", ["//", "#", "/*", "--"], 1, "Python", "Beginner"),
    ("Which function displays output?", ["input()", "print()", "show()", "display()"], 1, "Python", "Beginner"),
    ("Which data type stores True or False?", ["int", "str", "bool", "list"], 2, "Python", "Beginner"),
    ("Which brackets create a list?", ["()", "{}", "[]", "<>"], 2, "Python", "Beginner"),
    ("Which collection is immutable?", ["List", "Tuple", "Set", "Dictionary"], 1, "Python", "Beginner"),
    ("Which keyword defines a function?", ["function", "define", "def", "fun"], 2, "Python", "Beginner"),
    ("Which loop repeats while a condition is true?", ["for", "while", "if", "def"], 1, "Python", "Beginner"),
    ("Which operator checks equality?", ["=", "==", "!=", ">"], 1, "Python", "Beginner"),
    ("Which function gets the length of a list?", ["count()", "size()", "len()", "length()"], 2, "Python", "Beginner"),
    ("What is a variable?", ["A storage name for a value", "A loop", "A function", "A comment"], 0, "Python", "Beginner"),
    ("Which method adds an item to a list?", ["add()", "append()", "insertEnd()", "push()"], 1, "Python", "Beginner"),
    ("Which method removes the last list item by default?", ["delete()", "remove()", "pop()", "clearAll()"], 2, "Python", "Beginner"),
    ("Which keyword is used for a condition?", ["if", "for", "def", "import"], 0, "Python", "Beginner"),
    ("Which function converts a value to an integer?", ["str()", "float()", "int()", "bool()"], 2, "Python", "Beginner"),
    ("Which data type stores key-value pairs?", ["List", "Tuple", "Dictionary", "String"], 2, "Python", "Beginner"),
    ("What does break do in a loop?", ["Skips one item", "Stops the loop", "Restarts the loop", "Does nothing"], 1, "Python", "Intermediate"),
    ("What does continue do?", ["Stops the program", "Skips to the next iteration", "Deletes a list", "Returns a value"], 1, "Python", "Intermediate"),
    ("What does len('Hello') return?", ["4", "5", "6", "Hello"], 1, "Python", "Beginner"),
    ("Which operator performs exponentiation?", ["^", "**", "//", "%"], 1, "Python", "Intermediate"),
    ("What does // perform?", ["Division with decimal", "Floor division", "Multiplication", "Power"], 1, "Python", "Intermediate"),
    ("Which method converts text to lowercase?", ["lower()", "small()", "case()", "down()"], 0, "Python", "Beginner"),
    ("What is the result of 10 % 3?", ["3", "1", "0", "10"], 1, "Python", "Beginner"),
    ("What is a module?", ["A Python file containing reusable code", "A variable", "A loop", "An operator"], 0, "Python", "Intermediate"),
    ("Which keyword handles exceptions?", ["check", "error", "except", "catch"], 2, "Python", "Intermediate"),
    ("What does None represent?", ["Zero", "An empty string", "No value", "False only"], 2, "Python", "Intermediate"),
    ("What is the purpose of return?", ["Prints output", "Sends a value back from a function", "Starts a loop", "Imports a module"], 1, "Python", "Intermediate"),
    ("Which method adds multiple items from an iterable to a list?", ["append()", "extend()", "remove()", "pop()"], 1, "Python", "Intermediate"),
    ("What does sorted() return?", ["A sorted new list", "The original tuple", "A dictionary", "Nothing"], 0, "Python", "Intermediate"),
    ("What is indentation used for?", ["Naming variables", "Defining code blocks", "Creating comments", "Importing files"], 1, "Python", "Beginner"),
    ("Choose the correct greeting.", ["I is fine.", "I am fine.", "I be fine.", "I are fine."], 1, "English", "Beginner"),
    ("What is the opposite of 'early'?", ["Fast", "Late", "Quick", "Soon"], 1, "English", "Beginner"),
    ("Choose the correct article: ___ apple.", ["A", "An", "Thee", "No article"], 1, "English", "Beginner"),
    ("What is the past tense of 'go'?", ["Goed", "Gone", "Went", "Going"], 2, "English", "Beginner"),
    ("Choose the correct sentence.", ["She work daily.", "She works daily.", "She working daily.", "She are work daily."], 1, "English", "Beginner"),
    ("What is the opposite of 'difficult'?", ["Hard", "Easy", "Complex", "Tough"], 1, "English", "Beginner"),
    ("Choose the correct question.", ["Where you live?", "Where do you live?", "Where does you live?", "Where living you?"], 1, "English", "Beginner"),
    ("What is a synonym of 'happy'?", ["Sad", "Angry", "Glad", "Tired"], 2, "English", "Beginner"),
    ("Choose the correct form: They ___ students.", ["is", "am", "are", "be"], 2, "English", "Beginner"),
    ("What is the plural of 'child'?", ["Childs", "Children", "Childes", "Childrens"], 1, "English", "Beginner"),
    ("What is a Python list comprehension?", ["A short way to create a list", "A type of database", "A loop error", "A comment"], 0, "Python", "Advanced"),
    ("What is a lambda function?", ["An anonymous function", "A class", "A module", "A loop"], 0, "Python", "Advanced"),
    ("What does *args collect?", ["Keyword arguments", "Positional arguments", "Only strings", "Only integers"], 1, "Python", "Advanced"),
    ("What does **kwargs collect?", ["Keyword arguments", "Positional arguments", "List items", "Tuple items"], 0, "Python", "Advanced"),
    ("What is inheritance in Python?", ["A class using features of another class", "Deleting a class", "Copying a file", "Sorting objects"], 0, "Python", "Advanced"),
    ("What is a constructor commonly named?", ["start()", "__init__()", "create()", "new()"], 1, "Python", "Advanced"),
    ("What does try-except help with?", ["Handling exceptions", "Sorting data", "Creating loops", "Defining variables"], 0, "Python", "Intermediate"),
    ("What is a set?", ["An ordered list with duplicates", "A collection of unique elements", "A key-value collection", "A string"], 1, "Python", "Intermediate"),
    ("What does enumerate() provide?", ["Index and value pairs", "Only values", "Only indexes", "Sorted values"], 0, "Python", "Advanced"),
    ("What is the purpose of __name__ == '__main__'?", ["Run code when the file is executed directly", "Create a variable", "Import a package", "Stop a loop"], 0, "Python", "Advanced")
]

QUIZ = [
    {
        "id": f"q{i + 1}",
        "question": item[0],
        "options": item[1],
        "answer": item[2],
        "category": item[3],
        "level": item[4]
    }
    for i, item in enumerate(QUESTION_DATA)
]


# --------------------------------
# CREATE TABLES
# --------------------------------

def create_tables():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS activities (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                activity_type TEXT NOT NULL,
                amount INTEGER DEFAULT 1,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percentage REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.commit()

    finally:
        connection.close()


# Backward-compatible name
def create_table():
    create_tables()


# --------------------------------
# USER REGISTRATION
# --------------------------------

def register_user(name, email, password):
    connection = get_connection()

    try:
        hashed_password = bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        connection.execute(
            """
            INSERT INTO users (name, email, password)
            VALUES (?, ?, ?)
            """,
            (name, email, hashed_password)
        )

        connection.commit()
        return True

    except sqlite3.IntegrityError:
        return False

    finally:
        connection.close()


# --------------------------------
# USER LOGIN
# --------------------------------

def login_user(email, password):
    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT password FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        if not user:
            return False

        stored_password = user["password"]

        return bcrypt.checkpw(
            password.encode("utf-8"),
            stored_password.encode("utf-8")
        )

    finally:
        connection.close()


# --------------------------------
# GET USER
# --------------------------------

def get_user(email):
    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT id, name, email FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        return dict(user) if user else None

    finally:
        connection.close()


# --------------------------------
# ACTIVITY TRACKING
# --------------------------------

def add_activity(email, activity_type, amount=1):
    connection = get_connection()

    try:
        connection.execute(
            """
            INSERT INTO activities (email, activity_type, amount)
            VALUES (?, ?, ?)
            """,
            (email, activity_type, amount)
        )

        connection.commit()

    finally:
        connection.close()


# --------------------------------
# DASHBOARD
# --------------------------------

def get_dashboard(email):
    connection = get_connection()

    try:
        chats = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM activities
            WHERE email = ? AND activity_type = 'chat'
            """,
            (email,)
        ).fetchone()["total"]

        quizzes = connection.execute(
            """
            SELECT COUNT(*) AS total
            FROM quiz_results
            WHERE email = ?
            """,
            (email,)
        ).fetchone()["total"]

        best = connection.execute(
            """
            SELECT COALESCE(MAX(score), 0) AS best
            FROM quiz_results
            WHERE email = ?
            """,
            (email,)
        ).fetchone()["best"]

        today = connection.execute(
            """
            SELECT COALESCE(SUM(amount), 0) AS total
            FROM activities
            WHERE email = ?
            AND date(created_at) = date('now', 'localtime')
            """,
            (email,)
        ).fetchone()["total"]

        quiz_totals = connection.execute(
            """
            SELECT
                COALESCE(SUM(score), 0) AS score_total,
                COALESCE(SUM(total), 0) AS questions_total
            FROM quiz_results
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        return {
            "chat_sessions": chats,
            "quizzes_completed": quizzes,
            "best_quiz_score": best,
            "today_activities": today,
            "quiz_score_total": quiz_totals["score_total"],
            "quiz_questions_total": quiz_totals["questions_total"]
        }

    finally:
        connection.close()


# --------------------------------
# VOCABULARY
# --------------------------------

def get_vocabulary():
    return VOCABULARY


# --------------------------------
# GET QUIZ QUESTIONS
# --------------------------------

def get_quiz_questions():
    return [
        {
            "id": question["id"],
            "question": question["question"],
            "options": question["options"],
            "category": question["category"],
            "level": question["level"]
        }
        for question in QUIZ
    ]


# --------------------------------
# SAVE QUIZ RESULT
# --------------------------------

def save_quiz_result(email, answers):
    connection = get_connection()

    try:
        score = 0
        total = len(QUIZ)

        for question in QUIZ:
            selected = answers.get(question["id"])

            if selected == question["answer"]:
                score += 1

        percentage = round((score / total) * 100, 2) if total else 0

        connection.execute(
            """
            INSERT INTO quiz_results
            (email, score, total, percentage)
            VALUES (?, ?, ?, ?)
            """,
            (email, score, total, percentage)
        )

        connection.commit()

        add_activity(email, "quiz", 1)

        return {
            "score": score,
            "total": total,
            "percentage": percentage
        }

    finally:
        connection.close()


# --------------------------------
# INITIALIZE DATABASE
# --------------------------------

create_tables()