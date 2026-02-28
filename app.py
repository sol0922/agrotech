from flask import Flask, render_template, request, jsonify
import sqlite3
import random
import datetime

app = Flask(__name__)

# ----------------------------
# DATABASE INITIALIZATION
# ----------------------------

def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    # Users Table
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT UNIQUE
                )''')

    # OTP Table
    c.execute('''CREATE TABLE IF NOT EXISTS otp_table (
                    email TEXT,
                    otp TEXT,
                    expiry TIMESTAMP
                )''')

    # File Content Table
    c.execute('''CREATE TABLE IF NOT EXISTS files (
                    id INTEGER PRIMARY KEY,
                    content TEXT
                )''')

    # Insert default file row if not exists
    c.execute("INSERT OR IGNORE INTO files (id, content) VALUES (1, 'Initial File Content')")

    conn.commit()
    conn.close()

init_db()

# ----------------------------
# HTML ROUTES
# ----------------------------
@app.route("/")
def first_page():
    return render_template("sign.html")

@app.route("/")
def home():
    return render_template("hom.html")

@app.route("/about")
def about():
    return render_template("abou.html")

@app.route("/tech")
def tech():
    return render_template("tech.html")

@app.route("/contact")
def contact():
    return render_template("con.html")

@app.route("/security")
def security():
    return render_template("sec.html")

@app.route("/farming")
def farming():
    return render_template("farming.html")

@app.route("/suggestion")
def suggestion():
    return render_template("suger.html")

@app.route("/otp")
def otp_page():
    return render_template("op.html")

@app.route("/signin")
def signin():
    return render_template("sign.html")



# ----------------------------
# REQUEST OTP
# ----------------------------

@app.route("/request_otp", methods=["POST"])
def request_otp():
    data = request.get_json()
    email = data.get("email")

    otp = str(random.randint(1000, 9999))
    expiry = datetime.datetime.now() + datetime.timedelta(minutes=2)

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("DELETE FROM otp_table WHERE email=?", (email,))
    c.execute("INSERT INTO otp_table VALUES (?,?,?)", (email, otp, expiry))

    conn.commit()
    conn.close()

    print("Generated OTP:", otp)  # For testing (remove in production)

    return jsonify({"message": "OTP Generated"})

# ----------------------------
# VERIFY OTP & MODIFY FILE
# ----------------------------

@app.route("/verify_otp", methods=["POST"])
def verify_otp():

    data = request.get_json()
    email = data.get("email")
    user_otp = data.get("otp")
    new_content = data.get("new_content")

    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT otp, expiry FROM otp_table WHERE email=?", (email,))
    result = c.fetchone()

    if result:
        stored_otp, expiry = result
        expiry_time = datetime.datetime.strptime(expiry, "%Y-%m-%d %H:%M:%S.%f")

        if datetime.datetime.now() > expiry_time:
            conn.close()
            return jsonify({"status": "expired"})

        if stored_otp == user_otp:

            # Update File Content
            if new_content:
                c.execute("UPDATE files SET content=? WHERE id=1", (new_content,))
                conn.commit()

            conn.close()
            return jsonify({"status": "success"})

    conn.close()
    return jsonify({"status": "fail"})

# ----------------------------
# GET FILE CONTENT
# ----------------------------

@app.route("/get_file")
def get_file():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()

    c.execute("SELECT content FROM files WHERE id=1")
    content = c.fetchone()[0]

    conn.close()

    return jsonify({"content": content})

# ----------------------------

if __name__ == "__main__":
    app.run(debug=True)