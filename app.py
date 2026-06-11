from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from database import (
    create_table,
    save_prediction,
    get_history,
    register_user,
    verify_user,
    get_user
)

from pathlib import Path

from utils.predict_vit import (
    predict_image
)

from utils.predict_fruit import (
    predict_fruit
)

app = Flask(__name__)
app.secret_key = "super_secret_stale_fruit_key"
# -----------------------------
# HELPER FUNCTIONS FOR STATS
# -----------------------------

def get_stats():
    import sqlite3
    conn = sqlite3.connect("history.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    # Check if table exists
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='prediction_history'")
    if not cursor.fetchone():
        conn.close()
        return {"total": 0, "fresh": 0, "semi_rotten": 0, "rotten": 0, "avg_confidence": 0}
        
    cursor.execute("SELECT COUNT(*) as total FROM prediction_history")
    total = cursor.fetchone()["total"]
    
    cursor.execute("SELECT COUNT(*) as fresh FROM prediction_history WHERE freshness='fresh'")
    fresh = cursor.fetchone()["fresh"]
    
    cursor.execute("SELECT COUNT(*) as semi_rotten FROM prediction_history WHERE freshness='semi_rotten'")
    semi_rotten = cursor.fetchone()["semi_rotten"]
    
    cursor.execute("SELECT COUNT(*) as rotten FROM prediction_history WHERE freshness='rotten'")
    rotten = cursor.fetchone()["rotten"]
    
    cursor.execute("SELECT AVG(confidence) as avg_conf FROM prediction_history")
    avg_conf = cursor.fetchone()["avg_conf"]
    avg_confidence = round(avg_conf, 2) if avg_conf else 0.0
    
    conn.close()
    return {
        "total": total,
        "fresh": fresh,
        "semi_rotten": semi_rotten,
        "rotten": rotten,
        "avg_confidence": avg_confidence
    }

def get_dataset_size():
    dataset_path = Path(__file__).resolve().parent / "dataset"
    dataset_fruit_path = Path(__file__).resolve().parent / "dataset_fruit"
    count = 0
    if dataset_path.exists():
        count += len(list(dataset_path.glob("**/*.*")))
    if dataset_fruit_path.exists():
        count += len(list(dataset_fruit_path.glob("**/*.*")))
    return count if count > 0 else 1420

# -----------------------------
# ROUTES
# -----------------------------

@app.route("/", methods=["GET", "POST"])
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        email_or_username = request.form.get("login_field", "").strip()
        password = request.form.get("password", "").strip()
        
        if not email_or_username or not password:
            error = "Invalid login details"
            return render_template("login.html", error=error)
        
        # Verify user credentials
        success, user = verify_user(email_or_username, password)
        
        if success:
            session["user_logged_in"] = True
            session["user_id"] = user['id']
            session["username"] = user['username']
            session["email"] = user['email']
            return redirect(url_for("index_home"))
        else:
            error = "Invalid login details"
            return render_template("login.html", error=error)
    
    return render_template("login.html", error=error)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip()
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()
        
        # Validation
        if not email or not username or not password:
            flash("All fields are required", "error")
            return redirect(url_for("register"))
        
        if len(password) < 6:
            flash("Password must be at least 6 characters", "error")
            return redirect(url_for("register"))
        
        if password != confirm_password:
            flash("Passwords do not match", "error")
            return redirect(url_for("register"))
        
        # Register user
        success, message = register_user(email, username, password)
        
        if success:
            flash("Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))
        else:
            flash(message, "error")
            return redirect(url_for("register"))
    
    return render_template("register.html")

@app.route("/admin-login", methods=["GET", "POST"])
@app.route("/admin_login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        admin_id = request.form.get("admin_id")
        password = request.form.get("admin_password")
        if admin_id == "admin" and password == "admin":
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid administrator credentials", "error")
            return redirect(url_for("admin_login"))
    return render_template("admin_login.html")

@app.route("/admin-logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    return redirect(url_for("admin_login"))

@app.route("/logout")
def logout():
    session.pop("user_logged_in", None)
    return redirect(url_for("login"))

@app.route("/home")
@app.route("/index")
def index_home():
    stats_data = get_stats()
    return render_template("index.html", stats=stats_data)

@app.route("/dashboard")
def dashboard():
    stats_data = get_stats()
    history_data = get_history()
    return render_template("dashboard.html", stats=stats_data, history=history_data)

@app.route("/admin-dashboard")
@app.route("/admin_dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    stats_data = get_stats()
    dataset_size = get_dataset_size()
    return render_template(
        "admin_dashboard.html",
        stats=stats_data,
        dataset_size=dataset_size,
        total_users=14
    )

create_table()

# -----------------------------
# PATHS
# -----------------------------

BASE_DIR = (
    Path(__file__)
    .resolve()
    .parent
)

UPLOAD_FOLDER = (
    BASE_DIR /
    "uploads"
)

UPLOAD_FOLDER.mkdir(
    exist_ok=True
)

app.config[
    "UPLOAD_FOLDER"
] = UPLOAD_FOLDER


# -----------------------------
# HOME PAGE
# -----------------------------


#@app.route("/")
#def home():

#    return render_template(
 #       "index.html"
  #  )


# -----------------------------
# PREDICT
# -----------------------------

@app.route(
    "/predict",
    methods=["POST"]
)
def predict():

    if (
        "fruit_image"
        not in request.files
    ):

        return (
            "No image uploaded"
        )

    image = request.files[
        "fruit_image"
    ]

    if image.filename == "":

        return (
            "No file selected"
        )

    # -----------------------------
    # SAVE IMAGE
    # -----------------------------

    upload_path = (
        BASE_DIR /
        "uploads"
    )

    static_path = (
        BASE_DIR /
        "static"
    )

    upload_path.mkdir(
        exist_ok=True
    )

    static_path.mkdir(
        exist_ok=True
    )

    image_path = (
        upload_path /
        image.filename
    )

    image.save(
        str(image_path)
    )

    # Save copy for display

    static_image_path = (
        static_path /
        image.filename
    )

    image.stream.seek(0)

    image.save(
        str(static_image_path)
    )

    # -----------------------------
    # FRUIT PREDICTION
    # -----------------------------

    fruit_result = (
        predict_fruit(
            str(image_path)
        )
    )

    fruit_name = (
        fruit_result[
            "fruit"
        ]
    )

    # -----------------------------
    # FRESHNESS PREDICTION
    # -----------------------------

    freshness_result = (
        predict_image(
            str(image_path)
        )
    )

    prediction = (
        freshness_result[
            "prediction"
        ]
    )

    confidence = (
        freshness_result[
            "confidence"
        ]
    )

    # -----------------------------
    # SAVE TO DATABASE
    # -----------------------------

    save_prediction(

        fruit_name,

        prediction,

        confidence,

        image.filename

    )

    # -----------------------------
    # RESULT PAGE
    # -----------------------------

    return render_template(

        "result.html",

        fruit=
        fruit_name,

        prediction=
        prediction,

        confidence=
        confidence,

        image_name=
        image.filename
    )


# -----------------------------
# HISTORY PAGE
# -----------------------------

@app.route(
    "/history"
)
def history():

    history_data = (
        get_history()
    )

    return render_template(

        "history.html",

        history=
        history_data
    )


# -----------------------------
# RUN APP
# -----------------------------

if __name__ == "__main__":

    app.run(
        debug=True
    )