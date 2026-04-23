import os
import csv
import random

from flask import Flask, request, redirect, render_template, session
from flask_session import Session

# layout.html template from Bootstrap, big help:
# https://getbootstrap.com/docs/4.0/examples/starter-template/#

# Configure application
app = Flask(__name__)
app.secret_key = 'yo'
# Configure session to use filesystem (to track user sessions without logins)


# Jinja templates autoescape, autoformat, etc
app.jinja_env.auto_reload = True

# To make sure that when the user presses back in browser, it won't break game by invalidating session cookies
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.route("/")
def index():
    # Only possible difficulties
    difficulties = ["Easy", "Medium", "Hard"]
    session["wordCounter"] = 0
    session["words"] = 0
    del session["words"]
    session["score"] = 0

    return render_template("index.html", difficulties=difficulties)

@app.route("/game", methods=["GET", "POST"])
def game():
    difficulty = request.args.get("difficulty")
    word = ""
    # Player will start game with GET
    if request.method == "GET":
        difficulties = ["easy", "medium", "hard"]

        # Cases for invalid difficulties
        if difficulty is None or not difficulty or (difficulty.isalpha() == False) or difficulty.lower() not in difficulties:
            message = "Invalid difficulty."
            return render_template("error.html", message=message)

        # If valid difficulty, then load game page
        elif difficulty.lower() in difficulties:
            session["words"] = load_words(difficulty)
            word = session["words"][session["wordCounter"]]
            session["difficulty"] = difficulty
            return render_template("game.html", difficulty=difficulty, word=word)
        
    # POST requests are for when the user submits a word
    # Also assumes that it is a valid game and it passed all edge cases, so no need for checks of valid difficulty now
    else:
        word = session["words"][session["wordCounter"]]
        word_count = session["wordCounter"]

        return render_template("game.html", difficulty=session["difficulty"], word=word)

@app.route("/check", methods=["GET", "POST"])
def check():
    # Post will only be after a user submits their word
    if request.method == "POST":
        correctWord = session["words"][session["wordCounter"]]
        word_count = session["wordCounter"]
        answer = request.form.get("answer")
        session["wordCounter"] += 1

        # len(words) - 1 is the end of the words, as word_count is zero indexed
        if word_count == len(session["words"]) - 1:
            return render_template("score.html", score=session["score"])
        
        # Wrong answer case
        elif answer is None or not answer:
            return render_template("wrong.html", correctWord=correctWord, score=session["score"])
        
        # Correct answer case
        elif answer.lower() == correctWord["word"]:
            session["score"] += 1
            return render_template("correct.html", correctWord=correctWord, score=session["score"])
        
        # Wrong answer case again, whatever cases I missed to avoid edge case hell
        else:
            return render_template("wrong.html", correctWord=correctWord, score=session["score"])

    else:
        return redirect("/")
        

@app.route("/history")
def history():
    
    return render_template("history.html")


def load_words(difficulty):
    # Initializing a list for the word:definition 
    words = []

    # .csv files are all named (difficulty.lower()).csv
    word_csv = f"{difficulty.lower()}.csv"
    with open(word_csv, newline="") as file:
        reader = csv.DictReader(file)
        # Fills the list with dicts of word and definition
        for row in reader:
            words.append(row)

    random.shuffle(words)
    return words

