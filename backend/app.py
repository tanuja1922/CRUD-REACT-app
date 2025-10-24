from flask import Flask, jsonify, request
from flask_cors import CORS
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)
CORS(app)  # Allow React frontend to access this API

# PostgreSQL connection config
DB_HOST = "localhost"
DB_NAME = "user"
DB_USER = "postgres"
DB_PASS = "1234"

def get_conn():
    return psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS,
        cursor_factory=RealDictCursor
    )

# --- CRUD routes ---

# Get all users
@app.route('/users', methods=['GET'])
def get_users():
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users ORDER BY id")
    users = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(users)

# Create a new user
@app.route('/users', methods=['POST'])
def create_user():
    data = request.get_json()
    name, email = data.get("name"), data.get("email")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO users (name, email) VALUES (%s, %s) RETURNING id", (name, email))
    conn.commit()
    new_id = cursor.fetchone()["id"]
    cursor.close()
    conn.close()
    return jsonify({"id": new_id, "message": "User added successfully"}), 201

# Update a user
@app.route('/users/<int:id>', methods=['PUT'])
def update_user(id):
    data = request.get_json()
    name, email = data.get("name"), data.get("email")
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("UPDATE users SET name=%s, email=%s WHERE id=%s", (name, email, id))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "User updated successfully"})

# Delete a user
@app.route('/users/<int:id>', methods=['DELETE'])
def delete_user(id):
    conn = get_conn()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id=%s", (id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "User deleted successfully"})

# Run server
if __name__ == "__main__":
    app.run(debug=True)
