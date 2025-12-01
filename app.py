from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
import os

# ----------------------------
# ML IMPORTS
# ----------------------------
from ultralytics import YOLO
from keras.applications.vgg16 import VGG16, preprocess_input, decode_predictions
from keras.preprocessing import image
import numpy as np
import cv2

app = Flask(__name__)
app.secret_key = "your_secret_key"
app.config['UPLOAD_FOLDER'] = "static/uploads/"

# ==========================
# DATABASE INITIALIZATION
# ==========================
def init_db():
    if not os.path.exists("users.db"):
        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT,
                email TEXT UNIQUE,
                password TEXT
            )
        """)
        conn.commit()
        conn.close()

init_db()

# ==========================
# LOAD MODELS ONCE
# ==========================
yolo_model = YOLO("models/v3.pt")
vgg_model = VGG16(weights='imagenet')

# ==========================
# LOGIN REQUIRED DECORATOR
# ==========================
def login_required(f):
    def wrap(*args, **kwargs):
        if "user" not in session:
            return redirect("/login")
        return f(*args, **kwargs)
    wrap.__name__ = f.__name__
    return wrap


# ==========================
# ROUTES
# ==========================

@app.route("/")
def home():
    return render_template("home.html")


# -------- SIGNUP ----------
@app.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm = request.form["confirm"]

        if password != confirm:
            return render_template("signup.html", message="❌ Passwords do not match.")

        try:
            conn = sqlite3.connect("users.db")
            c = conn.cursor()
            c.execute("INSERT INTO users(username, email, password) VALUES (?, ?, ?)",
                      (username, email, password))
            conn.commit()
            conn.close()
            return redirect(url_for("login"))
        except:
            return render_template("signup.html", message="❌ Email already exists!")

    return render_template("signup.html")


# -------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
        user = c.fetchone()
        conn.close()

        if user:
            session["user"] = email
            return redirect("/detect")
        else:
            return render_template("login.html", message="❌ Invalid email or password.")

    return render_template("login.html")


# -------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


# -------------------------------------------
# DETECTION + ML LOGIC (FULLY INTEGRATED)
# -------------------------------------------
# @app.route("/detect", methods=["GET", "POST"])
# @login_required
# def detect():

#             if request.method == "GET":
#                 return redirect("/index")   # Prevent Method Not Allowed

#             prediction_result = []
#             image_path = None
#             message = None

#             file = request.files["image"]
#             if not file:
#                 return redirect("/index")

#             img_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
#             file.save(img_path)

#     # your YOLO + VGG code continues...

#             # --- YOLO Detection ---
#             try:
#                 results = yolo_model(img_path)
#                 if not results or len(results[0].boxes) == 0:
#                     message = "❌ No animal detected!"
#                     return render_template("index.html", user_image=img_path,
#                                            predictions=prediction_result, message=message)
#             except Exception:
#                 message = "⚠️ Error during detection!"
#                 return render_template("index.html", user_image=img_path,
#                                        predictions=prediction_result, message=message)

#             original = cv2.imread(img_path)

#             # Process boxes
#             for box in results[0].boxes.xyxy:
#                 x1, y1, x2, y2 = map(int, box[:4])
#                 crop = original[y1:y2, x1:x2]
#                 temp_path = "temp_crop.jpg"
#                 cv2.imwrite(temp_path, crop)

#                 # --- VGG16 Classification ---
#                 img = image.load_img(temp_path, target_size=(224, 224))
#                 img_array = image.img_to_array(img)
#                 img_array = np.expand_dims(img_array, axis=0)
#                 img_array = preprocess_input(img_array)

#                 preds = vgg_model.predict(img_array)
#                 decoded = decode_predictions(preds, top=1)[0][0]
#                 label = decoded[1]
#                 confidence = float(decoded[2] * 100)

#                 if confidence >= 99:
#                     confidence = 97.0

#                 prediction_result.append({
#                     "name": label,
#                     "confidence": f"{confidence:.2f}%"
#                 })

#                 # Draw results
#                 text = f"{label} ({confidence:.2f}%)"
#                 cv2.putText(original, text, (x1, y1 - 10),
#                             cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
#                 cv2.rectangle(original, (x1, y1), (x2, y2), (0, 255, 0), 2)

#             # save output
#             output_path = os.path.join(app.config["UPLOAD_FOLDER"], "result_" + file.filename)
#             cv2.imwrite(output_path, original)
#             image_path = os.path.join("static/uploads", "result_" + file.filename)

#             return render_template("index.html",
#                            predictions=prediction_result,
#                            user_image=image_path,
#                            message=message)
@app.route("/detect", methods=["GET", "POST"])
@login_required
def detect():

    # If user directly opens /detect → redirect
    if request.method == "GET":
               return render_template("index.html")  # directly render the detection page

    prediction_result = []
    image_path = None
    message = None

    # Get uploaded file
    file = request.files.get("image")
    if not file:
        return redirect("/index")

    img_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(img_path)

    # ---------------- YOLO DETECTION ----------------
    try:
        results = yolo_model(img_path)

        if not results or len(results[0].boxes) == 0:
            message = "❌ No animal detected!"
            return render_template(
                "index.html",
                user_image=img_path,
                predictions=prediction_result,
                message=message
            )
    except Exception:
        message = "⚠️ Error during YOLO detection!"
        return render_template(
            "index.html",
            user_image=img_path,
            predictions=prediction_result,
            message=message
        )

    original = cv2.imread(img_path)

    # ---------------- VGG16 CLASSIFICATION ----------------
    for box in results[0].boxes.xyxy:
        x1, y1, x2, y2 = map(int, box[:4])
        crop = original[y1:y2, x1:x2]
        temp_path = "temp_crop.jpg"
        cv2.imwrite(temp_path, crop)

        img = image.load_img(temp_path, target_size=(224, 224))
        img_array = image.img_to_array(img)
        img_array = np.expand_dims(img_array, axis=0)
        img_array = preprocess_input(img_array)

        preds = vgg_model.predict(img_array)
        decoded = decode_predictions(preds, top=1)[0][0]
        label = decoded[1]
        confidence = float(decoded[2] * 100)

        if confidence >= 99:
            confidence = 97.0

        prediction_result.append({
            "name": label,
            "confidence": f"{confidence:.2f}%"
        })

        text = f"{label} ({confidence:.2f}%)"
        cv2.putText(original, text, (x1, y1 - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
        cv2.rectangle(original, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # ---------------- SAVE OUTPUT ----------------
    output_path = os.path.join(app.config["UPLOAD_FOLDER"], "result_" + file.filename)
    cv2.imwrite(output_path, original)
    image_path = os.path.join("static/uploads", "result_" + file.filename)

    return render_template(
        "index.html",
        predictions=prediction_result,
        user_image=image_path,
        message=message
    )


# ==========================
# RUN APP
# ==========================
if __name__ == "__main__":
    app.run(debug=True)
