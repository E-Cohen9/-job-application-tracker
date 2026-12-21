from datetime import date
from flask import Blueprint, g, request, jsonify
from .security import require_auth
from .extensions import db
from .models import JobApplication
from .errors import error_response


applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/applications", methods=["POST"])
@require_auth
def create_application():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return error_response(
            "VALIDATION_ERROR",
            "A valid JSON object is required.",
            400
        )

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
    try:
        page = int(request.args.get("page", 1))
        per_page = int(request.args.get("per_page", 10))
    except ValueError:
        return error_response(
            "VALIDATION_ERROR",
            "page and per_page must be integers.",
            400
        )

    if page < 1 or per_page < 1:
        return error_response(
            "VALIDATION_ERROR",
            "page and per_page must be positive integers.",
            400
        )

    if per_page > 50:
        return error_response(
            "VALIDATION_ERROR",
            "per_page cannot exceed 50.",
            400
        )

    pagination = JobApplication.query.filter_by(
        user_id=g.user_id
    ).order_by(
        JobApplication.id
    ).paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    applications = pagination.items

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

    return jsonify({
        "items": results,
        "page": page,
        "per_page": per_page,
        "total": pagination.total,
        "pages": pagination.pages
    }), 200


@applications_bp.route("/applications/<int:id>", methods=["GET"])
@require_auth
def get_application(id):
    application = db.session.get(JobApplication, id)

    if application is None:
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Job application not found."
        }), 404

    if application.user_id != g.user_id:
        return jsonify({
            "code": "FORBIDDEN",
            "message": "You do not own this job application."
        }), 403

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


@applications_bp.route("/applications/<int:id>", methods=["PATCH"])
@require_auth
def update_application(id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({
            "code": "VALIDATION_ERROR",
            "message": "A non-empty JSON object is required."
        }), 400

    application = db.session.get(JobApplication, id)

    if application is None:
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Job application not found."
        }), 404

    if application.user_id != g.user_id:
        return jsonify({
            "code": "FORBIDDEN",
            "message": "You do not own this job application."
        }), 403

    allowed_fields = [
        "job_title",
        "company",
        "status",
        "date_applied",
        "follow_up_date",
        "job_url",
        "notes"
    ]

    updates = {}

    for field, value in data.items():
        if field not in allowed_fields:
            return jsonify({
                "code": "VALIDATION_ERROR",
                "message": f"{field} cannot be updated."
            }), 400

        if field in ["job_title", "company", "status"]:
            if not isinstance(value, str) or not value.strip():
                return jsonify({
                    "code": "VALIDATION_ERROR",
                    "message": f"{field} must be a non-empty string."
                }), 400

            updates[field] = value.strip()

        elif field in ["date_applied", "follow_up_date"]:
            if field == "follow_up_date" and value is None:
                updates[field] = None
            else:
                try:
                    updates[field] = date.fromisoformat(value)
                except (ValueError, TypeError):
                    return jsonify({
                        "code": "VALIDATION_ERROR",
                        "message": f"{field} must use YYYY-MM-DD format."
                    }), 400

        else:
            if value is not None and not isinstance(value, str):
                return jsonify({
                    "code": "VALIDATION_ERROR",
                    "message": f"{field} must be a string or null."
                }), 400

            updates[field] = value

    for field, value in updates.items():
        setattr(application, field, value)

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
    }), 200


@applications_bp.route("/applications/<int:id>", methods=["DELETE"])
@require_auth
def delete_application(id):
    application = db.session.get(JobApplication, id)

    if application is None:
        return jsonify({
            "code": "NOT_FOUND",
            "message": "Job application not found."
        }), 404

    if application.user_id != g.user_id:
        return error_response(
            "FORBIDDEN",
            "You do not own this job application.",
            403
        )

    db.session.delete(application)
    db.session.commit()

    return "", 204