import os
from werkzeug.utils import secure_filename
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from app.models import db, User, Job, Resume, Application, saved_jobs, Message, Interview
from app.utils import extract_text_from_pdf, ai_match_score, recommend_jobs_for_resume, allowed_file

jobseeker_bp = Blueprint('jobseeker', __name__)


def seeker_only():
    return current_user.role == 'jobseeker'


@jobseeker_bp.route('/dashboard')
@login_required
def dashboard():
    if not seeker_only():
        flash('Jobseeker access only.', 'danger')
        return redirect(url_for('main.index'))

    resume_text = current_user.resume.extracted_text if current_user.resume else ''
    recommendations = recommend_jobs_for_resume(resume_text, Job.query.filter_by(is_active=True).all()) if resume_text else []
    applications = Application.query.filter_by(jobseeker_id=current_user.id).order_by(Application.created_at.desc()).all()
    interviews = Interview.query.join(Application).filter(Application.jobseeker_id == current_user.id).order_by(Interview.scheduled_at.desc()).all()
    return render_template('jobseeker/dashboard.html', recommendations=recommendations, applications=applications, interviews=interviews)


@jobseeker_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if not seeker_only():
        return redirect(url_for('main.index'))

    if request.method == 'POST':
        current_user.phone = request.form.get('phone', '').strip()
        current_user.location = request.form.get('location', '').strip()
        current_user.experience_level = request.form.get('experience_level', '').strip()
        current_user.skills = request.form.get('skills', '').strip()
        current_user.bio = request.form.get('bio', '').strip()
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('jobseeker.profile'))

    return render_template('jobseeker/profile.html')


@jobseeker_bp.route('/resume', methods=['GET', 'POST'])
@login_required
def resume():
    if not seeker_only():
        return redirect(url_for('main.index'))

    resume = current_user.resume or Resume(user_id=current_user.id)

    if request.method == 'POST':
        resume.summary = request.form.get('summary', '').strip()
        resume.education = request.form.get('education', '').strip()
        resume.experience = request.form.get('experience', '').strip()
        resume.skills = request.form.get('skills', '').strip()

        if 'resume_pdf' in request.files:
            file = request.files['resume_pdf']
            if file and file.filename:
                if not allowed_file(file.filename):
                    flash('Only PDF files are allowed.', 'danger')
                    return redirect(url_for('jobseeker.resume'))
                filename = secure_filename(file.filename)
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                resume.pdf_filename = filename
                resume.extracted_text = extract_text_from_pdf(filepath)

        if not resume.id:
            db.session.add(resume)
        db.session.commit()
        flash('Resume saved successfully.', 'success')
        return redirect(url_for('jobseeker.resume'))

    return render_template('jobseeker/resume.html', resume=resume)


@jobseeker_bp.route('/jobs/<int:job_id>/apply', methods=['GET', 'POST'])
@login_required
def apply(job_id):
    if not seeker_only():
        return redirect(url_for('main.index'))
    job = Job.query.get_or_404(job_id)

    if Application.query.filter_by(job_id=job.id, jobseeker_id=current_user.id).first():
        flash('You already applied for this job.', 'warning')
        return redirect(url_for('main.browse_jobs'))

    if request.method == 'POST':
        resume_text = ''
        if current_user.resume:
            resume_text = ' '.join(filter(None, [
                current_user.resume.summary,
                current_user.resume.education,
                current_user.resume.experience,
                current_user.resume.skills,
                current_user.resume.extracted_text,
            ]))
        job_text = ' '.join(filter(None, [job.title, job.description, job.requirements, job.category, job.experience_required]))
        score = ai_match_score(resume_text, job_text)

        app_obj = Application(
            job_id=job.id,
            jobseeker_id=current_user.id,
            cover_letter=request.form.get('cover_letter', '').strip(),
            ai_score=score,
        )
        db.session.add(app_obj)
        db.session.commit()
        flash(f'Application submitted successfully. Match score: {score}%', 'success')
        return redirect(url_for('jobseeker.dashboard'))

    return render_template('jobseeker/apply.html', job=job)


@jobseeker_bp.route('/jobs/<int:job_id>/save')
@login_required
def save_job(job_id):
    if not seeker_only():
        return redirect(url_for('main.index'))
    job = Job.query.get_or_404(job_id)
    if job not in current_user.saved_job_list:
        current_user.saved_job_list.append(job)
        db.session.commit()
        flash('Job saved.', 'success')
    return redirect(url_for('main.browse_jobs'))


@jobseeker_bp.route('/saved-jobs')
@login_required
def saved_jobs_view():
    if not seeker_only():
        return redirect(url_for('main.index'))
    return render_template('jobseeker/saved_jobs.html', jobs=current_user.saved_job_list)


@jobseeker_bp.route('/messages', methods=['GET', 'POST'])
@login_required
def messages():
    if not seeker_only():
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
        return redirect(url_for('jobseeker.messages'))

    inbox = Message.query.filter_by(receiver_id=current_user.id).order_by(Message.created_at.desc()).all()
    employers = User.query.filter_by(role='employer').all()
    return render_template('jobseeker/messages.html', inbox=inbox, employers=employers)
