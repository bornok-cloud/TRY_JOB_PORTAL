from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import db, Job, Application, Interview, Message, User

employer_bp = Blueprint('employer', __name__)


def employer_only():
    return current_user.role == 'employer'


@employer_bp.route('/dashboard')
@login_required
def dashboard():
    if not employer_only():
        flash('Employer access only.', 'danger')
        return redirect(url_for('main.index'))
    jobs = Job.query.filter_by(employer_id=current_user.id).order_by(Job.created_at.desc()).all()
    total_applications = sum(len(job.applications) for job in jobs)
    return render_template('employer/dashboard.html', jobs=jobs, total_applications=total_applications)


@employer_bp.route('/jobs/create', methods=['GET', 'POST'])
@login_required
def create_job():
    if not employer_only():
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        job = Job(
            employer_id=current_user.id,
            title=request.form.get('title', '').strip(),
            category=request.form.get('category', '').strip(),
            description=request.form.get('description', '').strip(),
            requirements=request.form.get('requirements', '').strip(),
            salary_min=request.form.get('salary_min', type=float) or 0,
            salary_max=request.form.get('salary_max', type=float) or 0,
            location=request.form.get('location', '').strip(),
            experience_required=request.form.get('experience_required', '').strip(),
            is_active=True if request.form.get('is_active') == 'on' else False,
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully.', 'success')
        return redirect(url_for('employer.dashboard'))

    return render_template('employer/create_job.html')


@employer_bp.route('/jobs/<int:job_id>/applications')
@login_required
def applications(job_id):
    if not employer_only():
        return redirect(url_for('main.index'))
    job = Job.query.filter_by(id=job_id, employer_id=current_user.id).first_or_404()
    applications = Application.query.filter_by(job_id=job.id).order_by(Application.ai_score.desc(), Application.created_at.desc()).all()
    return render_template('employer/applications.html', job=job, applications=applications)


@employer_bp.route('/applications/<int:application_id>/status/<string:new_status>')
@login_required
def update_application_status(application_id, new_status):
    if not employer_only():
        return redirect(url_for('main.index'))
    app_obj = Application.query.get_or_404(application_id)
    if app_obj.job.employer_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('main.index'))
    app_obj.status = new_status
    db.session.commit()
    flash('Application status updated.', 'success')
    return redirect(url_for('employer.applications', job_id=app_obj.job_id))


@employer_bp.route('/applications/<int:application_id>/schedule', methods=['POST'])
@login_required
def schedule_interview(application_id):
    if not employer_only():
        return redirect(url_for('main.index'))
    app_obj = Application.query.get_or_404(application_id)
    if app_obj.job.employer_id != current_user.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('main.index'))

    dt_str = request.form.get('scheduled_at', '')
    interview = Interview(
        application_id=application_id,
        scheduled_at=datetime.fromisoformat(dt_str),
        location=request.form.get('location', '').strip(),
        meeting_link=request.form.get('meeting_link', '').strip(),
        notes=request.form.get('notes', '').strip(),
        created_by_id=current_user.id,
        status='Scheduled',
    )
    app_obj.status = 'Interview Scheduled'
    db.session.add(interview)
    db.session.commit()
    flash('Interview scheduled successfully.', 'success')
    return redirect(url_for('employer.applications', job_id=app_obj.job_id))


@employer_bp.route('/messages', methods=['GET', 'POST'])
@login_required
def messages():
    if not employer_only():
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        receiver_id = request.form.get('receiver_id', type=int)
        msg = Message(
            sender_id=current_user.id,
            receiver_id=receiver_id,
            subject=request.form.get('subject', '').strip(),
            body=request.form.get('body', '').strip(),
        )
        db.session.add(msg)
        db.session.commit()
        flash('Message sent successfully.', 'success')
        return redirect(url_for('employer.messages'))

    inbox = Message.query.filter_by(receiver_id=current_user.id).order_by(Message.created_at.desc()).all()
    candidates = User.query.filter_by(role='jobseeker').all()
    return render_template('employer/messages.html', inbox=inbox, candidates=candidates)
