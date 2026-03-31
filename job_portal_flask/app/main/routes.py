from flask import Blueprint, render_template, request
from app.models import Job

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    jobs = Job.query.filter_by(is_active=True).order_by(Job.created_at.desc()).limit(6).all()
    return render_template('main/index.html', jobs=jobs)


@main_bp.route('/jobs')
def browse_jobs():
    keyword = request.args.get('keyword', '').strip()
    location = request.args.get('location', '').strip()
    experience = request.args.get('experience', '').strip()
    salary = request.args.get('salary', type=float)

    query = Job.query.filter_by(is_active=True)

    if keyword:
        like = f"%{keyword}%"
        query = query.filter((Job.title.like(like)) | (Job.description.like(like)) | (Job.category.like(like)))
    if location:
        query = query.filter(Job.location.like(f"%{location}%"))
    if experience:
        query = query.filter(Job.experience_required.like(f"%{experience}%"))
    if salary is not None:
        query = query.filter(Job.salary_max >= salary)

    jobs = query.order_by(Job.created_at.desc()).all()
    return render_template('main/jobs.html', jobs=jobs)
