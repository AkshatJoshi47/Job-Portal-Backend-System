from flask import Blueprint, jsonify, request, g

from .. import db
from ..auth import jwt_required
from ..models import Job, User

jobs_bp = Blueprint("jobs", __name__)


@jobs_bp.route("/", methods=["GET"])
def list_jobs():
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return jsonify({"jobs": [job.to_dict() for job in jobs]}), 200


@jobs_bp.route("/<int:job_id>", methods=["GET"])
def get_job(job_id: int):
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Not Found", "message": "Job not found"}), 404
    return jsonify({"job": job.to_dict()}), 200


@jobs_bp.route("/", methods=["POST"])
@jwt_required(roles=["recruiter", "admin"])
def create_job():
    user: User = g.current_user
    data = request.get_json(silent=True) or {}

    title = (data.get("title") or "").strip()
    description = (data.get("description") or "").strip()
    company = (data.get("company") or "").strip()
    location = (data.get("location") or "").strip()
    salary = (data.get("salary") or "").strip()

    if not title or not description or not company:
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "title, description and company are required",
                }
            ),
            400,
        )

    job = Job(
        title=title,
        description=description,
        company=company,
        location=location or None,
        salary=salary or None,
        created_by=user.id,
    )
    db.session.add(job)
    db.session.commit()

    return jsonify({"job": job.to_dict()}), 201


@jobs_bp.route("/<int:job_id>", methods=["PUT"])
@jwt_required(roles=["recruiter", "admin"])
def update_job(job_id: int):
    user: User = g.current_user
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Not Found", "message": "Job not found"}), 404

    # Recruiters can only update their own jobs; admins can update all
    if user.role != "admin" and job.created_by != user.id:
        return jsonify({"error": "Forbidden", "message": "Cannot modify this job"}), 403

    data = request.get_json(silent=True) or {}

    if "title" in data:
        job.title = (data.get("title") or "").strip() or job.title
    if "description" in data:
        job.description = (data.get("description") or "").strip() or job.description
    if "company" in data:
        job.company = (data.get("company") or "").strip() or job.company
    if "location" in data:
        job.location = (data.get("location") or "").strip() or None
    if "salary" in data:
        job.salary = (data.get("salary") or "").strip() or None

    db.session.commit()

    return jsonify({"job": job.to_dict()}), 200


@jobs_bp.route("/<int:job_id>", methods=["DELETE"])
@jwt_required(roles=["recruiter", "admin"])
def delete_job(job_id: int):
    user: User = g.current_user
    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Not Found", "message": "Job not found"}), 404

    if user.role != "admin" and job.created_by != user.id:
        return jsonify({"error": "Forbidden", "message": "Cannot delete this job"}), 403

    db.session.delete(job)
    db.session.commit()

    return jsonify({"message": "Job deleted"}), 200


