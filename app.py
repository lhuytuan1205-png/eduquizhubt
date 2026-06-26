from flask import Flask, render_template, jsonify
import json
import os


app = Flask(__name__)


DATA_FOLDER = "static/data"



@app.route("/")
def home():


    files = []


    if os.path.exists(DATA_FOLDER):

        for f in os.listdir(DATA_FOLDER):

            if f.endswith(".json"):

                files.append(f)



    return render_template(
        "index.html",
        files=files
    )





@app.route("/load/<filename>")
def load_question(filename):


    path = os.path.join(
        DATA_FOLDER,
        filename
    )


    with open(
        path,
        "r",
        encoding="utf-8"
    ) as f:


        data = json.load(f)



    return jsonify(data)





@app.route("/quiz")
def quiz():

    return render_template(
        "quiz.html"
    )




if __name__ == "__main__":

    app.run(debug=True)