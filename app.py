import os

from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'tasks.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# Database Model
class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    task = db.Column(db.String(200), nullable=False)
    status = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            "id" : self.id,
            "task" : self.task,
            "status" : self.status
        }
        

### Get all tasks 
@app.route("/api/tasks", methods=["GET"])
def get_all_tasks():    
    querry = db.select(Task)
    tasks = db.session.execute(querry).scalars().all()
    return jsonify([{"id":t.id, "task": t.task, "status": t.status} for t in tasks]), 200


### Get one task
@app.route("/api/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):

    task = db.session.get(Task, task_id)
    if not task :
        return jsonify({"error": "Task not found"}), 404

    return jsonify(task.to_dict()), 200


### Add task 
@app.route("/api/tasks", methods=["POST"])
def add_task():

    data = request.json

    if not data or "task" not in data:
        return jsonify({"message":"task is required"}), 400

    new_task = Task(**data)
    db.session.add(new_task)
    db.session.commit()

    return jsonify(new_task.to_dict()), 201


### Update task 
@app.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):

    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404

    data = request.json
    
    task.task = data.get("task", task.task)
    task.status = data.get("status", task.status)
    db.session.commit()

    return jsonify(task.to_dict()), 200


### Delete task 
@app.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):

    task = db.session.get(Task, task_id)
    if task is None:
        return jsonify({"error": "Task not found"}), 404

    db.session.delete(task)
    db.session.commit()
    
    return jsonify({"message":"task deleted"}), 200


if __name__ == "__main__": 
    
    # Create the database file
    with app.app_context():
        db.create_all()
        if not Task.query.first():
            sample_data = [
                Task(task="land an internship", status=True),
                Task(task="Get a job", status=False),
                Task(task="retire parents", status=False),
                ]
            
            db.session.add_all(sample_data)
            db.session.commit()
            print("Database seeded with sample data!")
            
    app.run(debug=True, port=5000)
    