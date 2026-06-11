import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash


DB_NAME = "history.db"


def connect_db():

    connection = sqlite3.connect(
        DB_NAME
    )

    connection.row_factory = (
        sqlite3.Row
    )

    return connection


def create_table():

    connection = connect_db()

    cursor = connection.cursor()

    # Create users table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    # Create prediction history table
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS prediction_history (

            id INTEGER
            PRIMARY KEY
            AUTOINCREMENT,

            fruit TEXT
            NOT NULL,

            freshness TEXT
            NOT NULL,

            confidence REAL
            NOT NULL,

            image_name TEXT
            NOT NULL,

            created_at
            TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        )
        """
    )

    connection.commit()

    connection.close()


def save_prediction(

    fruit,
    freshness,
    confidence,
    image_name

):

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO
        prediction_history (

            fruit,
            freshness,
            confidence,
            image_name

        )

        VALUES (
            ?, ?, ?, ?
        )
        """,

        (
            fruit,
            freshness,
            confidence,
            image_name
        )
    )

    connection.commit()

    connection.close()


def get_history():

    connection = connect_db()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT *
        FROM prediction_history
        ORDER BY
        created_at DESC
        """
    )

    history = (
        cursor.fetchall()
    )

    connection.close()

    return history


# ===== USER AUTHENTICATION FUNCTIONS =====

def register_user(email, username, password):
    """Register a new user with email, username and password"""
    try:
        connection = connect_db()
        cursor = connection.cursor()
        
        hashed_password = generate_password_hash(password, method='pbkdf2:sha256')
        
        cursor.execute(
            """
            INSERT INTO users (email, username, password)
            VALUES (?, ?, ?)
            """,
            (email, username, hashed_password)
        )
        
        connection.commit()
        connection.close()
        return True, "User registered successfully"
    except sqlite3.IntegrityError as e:
        if "email" in str(e):
            return False, "Email already exists"
        elif "username" in str(e):
            return False, "Username already exists"
        return False, "Registration failed"
    except Exception as e:
        return False, str(e)


def verify_user(email_or_username, password):
    """Verify user credentials using email or username"""
    try:
        connection = connect_db()
        cursor = connection.cursor()
        
        # Check if input is email or username
        cursor.execute(
            """
            SELECT * FROM users 
            WHERE email = ? OR username = ?
            """,
            (email_or_username, email_or_username)
        )
        
        user = cursor.fetchone()
        connection.close()
        
        if user and check_password_hash(user['password'], password):
            return True, user
        else:
            return False, None
    except Exception as e:
        return False, None


def get_user(email_or_username):
    """Get user by email or username"""
    try:
        connection = connect_db()
        cursor = connection.cursor()
        
        cursor.execute(
            """
            SELECT id, email, username FROM users 
            WHERE email = ? OR username = ?
            """,
            (email_or_username, email_or_username)
        )
        
        user = cursor.fetchone()
        connection.close()
        return user
    except Exception as e:
        return None