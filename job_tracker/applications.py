from datetime import date
from flask import Blueprint, g, request, jsonify
from .security import require_auth
from .extensions import db
from .models import JobApplication


applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/applications", methods=["POST"])
@require_auth
def create_application():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "A valid JSON object is required."
        }), 400

    required_fields = ["job_title", "company", "status", "date_applied"]

    for field in required_fields:
        if not isinstance(data.get(field), str) or not data[field].strip():
            return jsonify({
                "code": "VALIDATION_ERROR",
                "message": f"{field} is required and must be a non-empty string."
            }), 400

    for field in ["job_url", "notes", "follow_up_date"]:
        if data.get(field) is not None and not isinstance(data[field], str):
            return jsonify({
                "code": "VALIDATION_ERROR",
                "message": f"{field} must be a string or null."
            }), 400

    try:
        date_applied = date.fromisoformat(data["date_applied"])

        follow_up_date = None
        if data.get("follow_up_date") is not None:
            follow_up_date = date.fromisoformat(data["follow_up_date"])

    except ValueError:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "Dates must use YYYY-MM-DD format."
        }), 400

    application = JobApplication(
        user_id=g.user_id,
        job_title=data["job_title"].strip(),
        company=data["company"].strip(),
        status=data["status"].strip(),
        date_applied=date_applied,
        follow_up_date=follow_up_date,
        job_url=data.get("job_url"),
        notes=data.get("notes")
    )

    db.session.add(application)
    db.session.commit()

    return jsonify({
        "id": application.id,
        "job_title": application.job_title,
        "company": application.company,
        "status": application.status,
        "date_applied": application.date_applied.isoformat(),
        "follow_up_date": application.follow_up_date.isoformat() if application.follow_up_date else None,
        "job_url": application.job_url,
        "notes": application.notes,
        "created_at": application.created_at.isoformat(),
        "updated_at": application.updated_at.isoformat()
    }), 201

@applications_bp.route("/applications", methods=["GET"])
@require_auth
def list_applications():
    applications = JobApplication.query.filter_by(
        user_id=g.user_id
    ).all()

    results = []

    for application in applications:
        results.append({
            "id": application.id,
            "job_title": application.job_title,
            "company": application.company,
            "status": application.status,
            "date_applied": application.date_applied.isoformat(),
            "follow_up_date": application.follow_up_date.isoformat() if application.follow_up_date else None,
            "job_url": application.job_url,
            "notes": application.notes,
            "created_at": application.created_at.isoformat(),
            "updated_at": application.updated_at.isoformat()
        })

    return jsonify(results), 200

@applications_bp.route("/applications/<int:id>", methods=["GET"])
@require_auth
def get_application(id):
    application = db.session.get(JobApplication, id)

    if application is None:
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Job application not found."
        }), 404

    return jsonify({
        "id": application.id,
        "job_title": application.job_title,
        "company": application.company,
        "status": application.status,
        "date_applied": application.date_applied.isoformat(),
        "follow_up_date": application.follow_up_date.isoformat() if application.follow_up_date else None,
        "job_url": application.job_url,
        "notes": application.notes,
        "created_at": application.created_at.isoformat(),
        "updated_at": application.updated_at.isoformat()
    }), 200