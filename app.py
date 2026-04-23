import os
import csv
import sqlite3

from flask import Flask, request, render_template, redirect, session
from flask_session import Session

# Configure application
app = Flask(__name__)

# Session tracking independent of browser/logins
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# To make sure that when the user presses back in browser, it won't break program by invalidating session cookies
@app.after_request
def add_no_cache_headers(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Pragma"] = "no-cache"
    response.headers["Expires"] = "0"
    return response

@app.route("/")
def index():
    session["question_count"] = 0
    session["questions"] = load_questions()
    session["possible_answers"] = ["a", "b", "c", "d"]
    session["answers"] = []
    session["answers"].clear()

    return render_template("index.html")

@app.route("/question", methods=["GET", "POST"])
def question():
    # POST only if they willingly start from index
    if request.method == "POST":
        index = session["question_count"]

        # Case for if on 2nd or further question
        if index > 0 and index < len(session["questions"]):
            answer = request.form.get("answers")

            if answer in session["possible_answers"]:
                session["answers"].append(answer)

            else:
                return redirect("/")
            
        elif index == len(session["questions"]):
            answer = request.form.get("answers")
            session["answers"].append(answer)
            user_answers = session["answers"]

            return render_template("confirm.html", answers=user_answers)

        question = session["questions"][index]
        session["question_count"] += 1

        return render_template("question.html", question=question)
    
    else:
        return redirect("/")
    
@app.route("/submitted", methods=["GET", "POST"])
def submitted():
    # POST only if they willingly submit survey from question 10
    if request.method == "POST":
        if len(session["answers"]) == 9:
            add_history()
            session["answers"] = []
            session["question_count"] == 0
            return render_template("submitted.html")

    else:
        return redirect("/")
    
@app.route("/history")
def history():
        history = load_history()
        id = []
        survey_count = len(history)
        for row in history:
            id.append(row["id"])
        return render_template("history.html", history=history, id=id, survey_count=survey_count)

@app.route("/delete", methods=["GET", "POST"])
def delete():
        if request.method == "POST":
            id = request.form.get("delete")
            delete = show_survey_to_delete(id)

            return render_template("delete.html", delete=delete, id=id)
        
        else:
            return redirect('/')

@app.route("/deleted", methods=["GET", "POST"])
def deleted():
        if request.method == "POST":
            id = request.form.get("delete")
            delete_survey(id)
            return render_template("deleted.html")
        
        else:
            return redirect('/')
        
@app.route("/tally")
def tally():
    tally = tally_surveys()
    survey_count = len(load_history())
    return render_template("tally.html", survey_count=survey_count, tally=tally)
    
def load_questions():
    questions = []
    with open("questions.csv") as file:
        reader = csv.DictReader(file)
        for row in reader:
            questions.append(row)

        return questions
    
def add_history():
    answers = session["answers"]

    with sqlite3.connect('surveys.db') as connection:
        cursor = connection.cursor()
        
        cursor.execute("INSERT INTO history (Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9) VALUES(?, ?, ?, ?, ?, ?, ?, ?, ?)", 
                       answers)
        
        connection.commit()

def load_history():
    with sqlite3.connect('surveys.db') as connection:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM history")

        # Get column names
        column_names = [description[0] for description in cursor.description]

        # Fetch all results (returns a list of tuples by default)
        rows_as_tuples = cursor.fetchall()

        # Manually create a list of dictionaries using zip()
        list_of_dicts = [dict(zip(column_names, row)) for row in rows_as_tuples]

        return list_of_dicts

def show_survey_to_delete(id):
    with sqlite3.connect('surveys.db') as connection:
        cursor = connection.cursor()

        cursor.execute("SELECT * FROM history WHERE id = ?", [id])

        # Get column names
        column_names = [description[0] for description in cursor.description]

        # Fetch all results (returns a list of tuples by default)
        rows_as_tuples = cursor.fetchall()

        # Manually create a list of dictionaries using zip()
        survey_to_delete = [dict(zip(column_names, row)) for row in rows_as_tuples]

        return survey_to_delete

def delete_survey(id):
    with sqlite3.connect('surveys.db') as connection:
        cursor = connection.cursor()

        cursor.execute("DELETE FROM history WHERE id = ?", [id])

        connection.commit()

def tally_surveys():
    answers = ['a', 'b', 'c', 'd']
    question_count = 9

    tally = [{} for _ in range(question_count)]

    with sqlite3.connect('surveys.db') as connection:
        cursor = connection.cursor()

        for i in range(question_count):
            question = i + 1

            for answer in answers:
                cursor.execute(f"SELECT COUNT(*) FROM history WHERE Q{question} = '{answer}'")

                row = cursor.fetchone()[0]

                tally[i][answer] = row

    return tally
            