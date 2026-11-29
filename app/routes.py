from flask import Blueprint, jsonify, request
from marshmallow import ValidationError

from .extensions import db, limiter
from .models import Task
from .schemas import TaskSchema, TaskUpdateSchema

api = Blueprint("api", __name__)
task_schema = TaskSchema()
tasks_schema = TaskSchema(many=True)
task_update_schema = TaskUpdateSchema()


@api.get("/")
def index():
    return jsonify({
        "name": "SCA Demo Task API",
        "description": "A small Flask API for dependency scanning practice.",
        "endpoints": ["/health", "/api/tasks", "/api/tasks/<id>"],
    })


@api.get("/health")
def health():
    return jsonify({"status": "healthy"})


@api.get("/api/tasks")
def list_tasks():
    tasks = Task.query.order_by(Task.id.asc()).all()
    return jsonify(tasks_schema.dump(tasks))


@api.post("/api/tasks")
@limiter.limit("20 per minute")
def create_task():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    try:
        data = task_schema.load(payload)
    except ValidationError as error:
        return jsonify({"error": "Validation failed", "details": error.messages}), 400

    task = Task(**data)
    db.session.add(task)
    db.session.commit()
    return jsonify(task_schema.dump(task)), 201


@api.get("/api/tasks/<int:task_id>")
def get_task(task_id):
    task = db.get_or_404(Task, task_id)
    return jsonify(task_schema.dump(task))


@api.put("/api/tasks/<int:task_id>")
def update_task(task_id):
    task = db.get_or_404(Task, task_id)
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object."}), 400

    try:
        data = task_update_schema.load(payload)
    except ValidationError as error:
        return jsonify({"error": "Validation failed", "details": error.messages}), 400

    for key, value in data.items():
        setattr(task, key, value)

    db.session.commit()
    return jsonify(task_schema.dump(task))


@api.delete("/api/tasks/<int:task_id>")
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    db.session.delete(task)
    db.session.commit()
    return "", 204
