from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)
DB_NAME = 'tasks.db'

# Initialize database
def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS tasks
                        (id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        description TEXT,
                        status TEXT DEFAULT 'pending')''')
init_db()

# Home route
@app.route('/', methods=['GET'])
def home():
    return jsonify({
        "message": "Welcome to Task Manager API",
        "endpoints": {
            "GET /tasks": "Fetch all tasks",
            "POST /tasks": "Add a new task",
            "PUT /tasks/<id>": "Update an existing task",
            "DELETE /tasks/<id>": "Delete a task"
        }
    })

# Get all tasks
@app.route('/tasks', methods=['GET'])
def get_tasks():
    with sqlite3.connect(DB_NAME) as conn:
        cursor = conn.execute("SELECT * FROM tasks")
        tasks = [dict(id=row[0], title=row[1], description=row[2], status=row[3]) for row in cursor.fetchall()]
    return jsonify(tasks)

# Add new task
@app.route('/tasks', methods=['POST'])
def add_task():
    data = request.get_json()
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("INSERT INTO tasks (title, description) VALUES (?, ?)",
                     (data['title'], data.get('description', '')))
        conn.commit()
    return jsonify({"message": "Task added successfully"}), 201

# Update task
@app.route('/tasks/<int:task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.get_json()
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("UPDATE tasks SET title=?, description=?, status=? WHERE id=?",
                     (data['title'], data.get('description', ''), data.get('status', 'pending'), task_id))
        conn.commit()
    return jsonify({"message": "Task updated successfully"})

# Delete task
@app.route('/tasks/<int:task_id>', methods=['DELETE'])
def delete_task(task_id):
    with sqlite3.connect(DB_NAME) as conn:
        conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
        conn.commit()
    return jsonify({"message": "Task deleted successfully"})

if __name__ == '__main__':
    app.run(debug=True)
