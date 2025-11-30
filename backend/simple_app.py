import os
import sqlite3
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

DB_FILE = 'app.db'
# Ensure uploads folder is in the backend directory
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            age INTEGER,
            address TEXT,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            input_text TEXT,
            input_image_path TEXT,
            prediction_type TEXT,
            score REAL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    conn.commit()
    conn.close()

# Initialize DB
init_db()

# --- Static File Serving ---
@app.route('/uploads/<path:filename>')
def serve_upload(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

# --- User Routes ---
@app.route('/user/create', methods=['POST'])
def create_user():
    data = request.json
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute('INSERT INTO users (name, age, address, notes) VALUES (?, ?, ?, ?)',
                   (data.get('name'), data.get('age'), data.get('address'), data.get('notes')))
    conn.commit()
    user_id = cursor.lastrowid
    conn.close()
    return jsonify({'id': user_id, 'message': 'User created'}), 201

@app.route('/user/update/<int:id>', methods=['PUT'])
def update_user(id):
    data = request.json
    conn = get_db()
    conn.execute('UPDATE users SET name=?, age=?, address=?, notes=? WHERE id=?',
                 (data.get('name'), data.get('age'), data.get('address'), data.get('notes'), id))
    conn.commit()
    conn.close()
    return jsonify({'message': 'User updated'})

@app.route('/users/all', methods=['GET'])
def get_all_users():
    conn = get_db()
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return jsonify([dict(u) for u in users])

@app.route('/user/<int:id>', methods=['GET'])
def get_user(id):
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE id = ?', (id,)).fetchone()
    conn.close()
    if user:
        return jsonify(dict(user))
    return jsonify({'error': 'User not found'}), 404

def calculate_score(text, filename):
    # Simple rule-based scoring
    if text:
        text_lower = text.lower()
        high_risk_keywords = ['hurt', 'kill', 'die', 'pain', 'end it', 'suicide', 'hopeless']
        if any(k in text_lower for k in high_risk_keywords):
            return 0.9
        return 0.1
    return 0.5

@app.route('/submit', methods=['POST'])
def submit_prediction():
    user_id = request.form.get('user_id')
    text = request.form.get('text')
    prediction_type = request.form.get('prediction_type')
    image = request.files.get('image')
    
    input_image_path = None
    score = calculate_score(text, image.filename if image else None)

    conn = get_db()
    try:
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO submissions (user_id, input_text, prediction_type, score, input_image_path)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, text, prediction_type, score, None))
        
        submission_id = cursor.lastrowid
        
        if image:
            ext = os.path.splitext(image.filename)[1] or '.png'
            filename = f"{submission_id}{ext}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            image.save(filepath)
            input_image_path = filename
            
            cursor.execute('UPDATE submissions SET input_image_path = ? WHERE id = ?', (input_image_path, submission_id))

        conn.commit()
        print(f"Saved submission {submission_id}, image: {input_image_path}")
        return jsonify({'score': score, 'submission_id': submission_id})
    except Exception as e:
        print(f"Error: {e}")
        conn.rollback()
        raise e
    finally:
        conn.close()

@app.route('/history', methods=['GET'])
def get_history():
    user_id = request.args.get('user_id')
    conn = get_db()
    submissions = conn.execute('''
        SELECT * FROM submissions 
        WHERE user_id = ? 
        ORDER BY created_at DESC
    ''', (user_id,)).fetchall()
    conn.close()
    
    result = []
    for sub in submissions:
        item = dict(sub)
        if item['input_image_path']:
            item['image_url'] = f"/uploads/{item['input_image_path']}"
        result.append(item)
        
    return jsonify(result)

@app.route('/submission/<int:id>', methods=['DELETE'])
def delete_submission(id):
    conn = get_db()
    # Get file path to delete
    sub = conn.execute('SELECT input_image_path FROM submissions WHERE id = ?', (id,)).fetchone()
    
    if sub and sub['input_image_path']:
        file_path = os.path.join(UPLOAD_FOLDER, sub['input_image_path'])
        if os.path.exists(file_path):
            os.remove(file_path)
            
    conn.execute('DELETE FROM submissions WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return jsonify({'message': 'Deleted'})

if __name__ == '__main__':
    app.run(debug=True, port=5000)