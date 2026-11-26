import os
import sqlite3
import matplotlib.pyplot as plt
import pandas as pd
from flask import Flask,redirect, render_template, request, session, send_file
from werkzeug.security import check_password_hash, generate_password_hash
from helpers import login_required,apology
from datetime import timedelta
from dotenv import load_dotenv
import hashlib

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SESSION_PERMANENT"]= True
app.permanent_session_lifetime = timedelta(days = 30)

def bar(data_frame, filename, user_id):
    try:
        x_col = data_frame.columns[0]
        y_col = data_frame.columns[1]
        image_path = os.path.join("uploads", str(user_id), "graphs", filename)
        plt.bar(data_frame[x_col], data_frame[y_col])
        plt.xlabel(x_col)
        plt.ylabel(y_col)

        plt.savefig(image_path)
        plt.close()
        return True
    except (TypeError, ValueError, OSError):
        plt.close()
        return False

def line(data_frame, filename, user_id):
    try:
        x_col = data_frame.columns[0]
        y_col = data_frame.columns[1]
        image_path = os.path.join("uploads", str(user_id), "graphs", filename)
        plt.plot(data_frame[x_col], data_frame[y_col], color="black")
        plt.xlabel(x_col)
        plt.ylabel(y_col)
        plt.savefig(image_path)
        plt.close()
        return True
    except (TypeError, ValueError, OSError):
        plt.close()
        return False


graph_types = {
    1: "line",
    2: "bar"
}

graph_functions = {
    "line" : line,
    "bar" : bar
}

@app.after_request
def after_request(response):
    #Ensures no responses are cached
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

@app.route("/")
@login_required
def home():

    return render_template("home.html")
    
    



@app.route("/history",methods = ["GET","POST"])
@login_required
def history():
    user_id = session["user_id"]
    conn = sqlite3.connect("users.db")
    if request.method == "POST":
        file_id = request.form.get("file")
        graphs = conn.execute("""
        SELECT GRAPHS.filename, FILES.id, GRAPHS.graph_type
        FROM GRAPHS
        JOIN FILES ON GRAPHS.file_id = FILES.id
        WHERE GRAPHS.file_id = ?
        AND FILES.user_id = ?
        """, (file_id, user_id)).fetchall()
        if not graphs:
            conn.close()
            return apology("ERROR")
        conn.close()
        return render_template("existing_graphs.html", graphs=graphs, back_url="/history")

    files = conn.execute("SELECT id,filename FROM FILES WHERE user_id = ? ORDER BY id",(user_id,)).fetchall()
    conn.close()
    return render_template("history.html",files= files)




@app.route("/generate_graph", methods=["POST"])
@login_required
def generate_graph():
    try:
        graph_type_id = int(request.form.get("graph_type"))
        file_id = int(request.form.get("file_id"))
    except (TypeError, ValueError):
        return apology("ERROR")
    user_id = session["user_id"]
    conn = sqlite3.connect("users.db")
    file_exists = conn.execute("SELECT id FROM FILES WHERE user_id = ? AND id = ?", (user_id, file_id)).fetchone()
    if not file_exists:
        conn.close()
        return apology("ERROR")
    path = os.path.join("uploads",str(user_id) ,str(file_id))
    try:
        data_frame = pd.read_csv(path)
    except FileNotFoundError:
        conn.close()
        return apology("Please reupload the file")
    except (
        PermissionError,
        UnicodeDecodeError,
        pd.errors.EmptyDataError,
        pd.errors.ParserError
        ):
        conn.close()
        return apology("There is a problem with the data set uploaded")

    result = conn.execute("SELECT filename FROM GRAPHS WHERE file_id = ? AND graph_type = ?", (file_id, graph_type_id)).fetchone()
    if not result:
        if graph_type_id not in graph_types:
                    conn.close()
                    return apology("ERROR")
        graph_type = graph_types[graph_type_id]
        filename = str(file_id) + "_" + str(graph_type) + ".png"
        
        if graph_functions[graph_type](data_frame, filename, user_id):
            conn.execute("INSERT INTO GRAPHS (file_id,graph_type,filename) VALUES (?,?,?)", (file_id, graph_type_id, filename))
            graph_name =  filename.removesuffix(".png")
            conn.commit()
        else:
            conn.commit()
            conn.close()
            return apology("Failed to generate graph")
    else:
        graph_name = result[0].removesuffix(".png")
    conn.close()
    return render_template("graph.html",graph_name  = graph_name)



@app.route("/graphs/<graph_name>")
@login_required
def graph(graph_name):
    user_id = session["user_id"]
    graph_filename = graph_name + ".png"
    conn = sqlite3.connect("users.db")
    file_id = conn.execute("""
    SELECT GRAPHS.file_id
    FROM GRAPHS
    JOIN FILES ON GRAPHS.file_id = FILES.id
    WHERE GRAPHS.filename = ?
      AND FILES.user_id = ?
    """, (graph_filename, user_id)).fetchone()
    if not file_id:
        conn.close()
        return apology("ERROR")
    path = os.path.join("uploads", str(user_id), "graphs", graph_filename)
    conn.close()
    return send_file(path)

    
        


    


@app.route("/graph_menu", methods=["GET", "POST"])
@login_required
def graph_menu():
    uploaded_file = request.files.get("data")
    if not uploaded_file:
        return apology("No file returned")
    user_id = session["user_id"]
    #Create a hash representing the data
    file_hash = hashlib.sha256(uploaded_file.read()).hexdigest()
    uploaded_file.seek(0)
    conn = sqlite3.connect("users.db")
    #Checking if file already exists within database
    existing_file = conn.execute(
    "SELECT id FROM FILES WHERE user_id = ? AND file_hash = ?",
    (user_id, file_hash)
).fetchone()

    if not existing_file:
        try:
            file_id = None
            user_folder = os.path.join("uploads",str(user_id))
            graph_folder = os.path.join(user_folder,"graphs")
            os.makedirs(user_folder,exist_ok=True)
            os.makedirs(graph_folder,exist_ok=True)
            file_name = uploaded_file.filename
            cursor = conn.execute("INSERT INTO FILES (user_id,filename,file_hash) VALUES (?,?,?)",(user_id,file_name,file_hash))
            conn.commit()
            file_id = cursor.lastrowid
            file_path = os.path.join(user_folder,str(file_id))
            uploaded_file.save(file_path)
        except OSError:
            if file_id is None:
                pass
            else:
                conn.execute("DELETE FROM FILES where id = ?",(file_id,))
                conn.commit()
            conn.close()
            return apology("Upload wasn't succesful")
        
    else:
        file_id = existing_file[0]
    conn.close()
    return render_template("graph_menu.html", file_id=file_id)







@app.route("/register", methods = ["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    conn = sqlite3.connect("users.db")
    username = request.form.get("username")
    password = request.form.get("password")
    password_confirmation = request.form.get("password_confirmation")
    if not (username and password and password_confirmation):
        conn.close()
        return apology("You cannot leave any of these fields empty")
    if password != password_confirmation:
        conn.close()
        return apology("Password and its confirmation do not match")
    password_hash = generate_password_hash(password)
    try:
        conn.execute("INSERT INTO users (username,password_hash) VALUES (?,?)", (username, password_hash))
    except sqlite3.IntegrityError:
        conn.close()
        return apology("Username already exists")
    conn.commit()
    session["user_id"] = conn.execute("SELECT user_id FROM users WHERE username = ?",(username,)).fetchone()[0]
    conn.close()
    return redirect("/")

@app.route("/login", methods = ["GET","POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")
    session.clear()
    conn = sqlite3.connect("users.db")
    username = request.form.get("username")
    password = request.form.get("password")
    if not (username and password):
        conn.close()
        return apology("You cannot leave thse fields empty")
    row = conn.execute("SELECT user_id, password_hash FROM users WHERE username = ?", (username,)).fetchone()
    if row is None or not check_password_hash(row[1], password):
        conn.close()
        return apology("Invalid username or password")
    session["user_id"] = row[0]
    conn.close()
    return redirect("/")


@app.route("/logout",methods = ["GET"])
def logout():
    session.clear()
    return redirect("/login")



    


