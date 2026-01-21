from flask import Blueprint, jsonify, request, g

from .. import db
from ..auth import jwt_required
from ..models import Application, Job, User

applications_bp = Blueprint("applications", __name__)


@applications_bp.route("/", methods=["POST"])
@jwt_required(roles=["applicant"])
def apply_to_job():
    user: User = g.current_user
    data = request.get_json(silent=True) or {}

    job_id = data.get("job_id")
    if not isinstance(job_id, int):
        return (
            jsonify(
                {
                    "error": "Bad Request",
                    "message": "job_id (integer) is required",
                }
            ),
            400,
        )

    job = Job.query.get(job_id)
    if not job:
        return jsonify({"error": "Not Found", "message": "Job not found"}), 404

    resume_text = (data.get("resume_text") or "").strip()
    cover_letter = (data.get("cover_letter") or "").strip()

    application = Application(
        job_id=job.id,
        applicant_id=user.id,
        resume_text=resume_text or None,
        cover_letter=cover_letter or None,
    )
    db.session.add(application)
    db.session.commit()

    return jsonify({"application": application.to_dict()}), 201


@applications_bp.route("/my", methods=["GET"])
@jwt_required(roles=["applicant"])
def my_applications():
    user: User = g.current_user
    applications = (
        Application.query.filter_by(applicant_id=user.id)
        .order_by(Application.created_at.desc())
        .all()
    )
    return (
        jsonify({"applications": [application.to_dict() for application in applications]}),
        200,
    )


