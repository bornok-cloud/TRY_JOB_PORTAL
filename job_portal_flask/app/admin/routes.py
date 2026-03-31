from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from app.models import User, Job, Application

admin_bp = Blueprint('admin', __name__)


def admin_only():
    if current_user.role != 'admin':
        flash('Admin access only.', 'danger')
        return False
    return True


@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if not admin_only():
        return redirect(url_for('main.index'))
    return render_template(
        'admin/dashboard.html',
        jobseekers=User.query.filter_by(role='jobseeker').count(),
        employers=User.query.filter_by(role='employer').count(),
        jobs=Job.query.count(),
        applications=Application.query.count(),
        recent_jobs=Job.query.order_by(Job.created_at.desc()).limit(5).all(),
    )


@admin_bp.route('/jobseekers')
@login_required
def manage_jobseekers():
    if not admin_only():
        return redirect(url_for('main.index'))
    users = User.query.filter_by(role='jobseeker').order_by(User.created_at.desc()).all()
    return render_template('admin/jobseekers.html', users=users)


@admin_bp.route('/employers')
@login_required
def manage_employers():
    if not admin_only():
        return redirect(url_for('main.index'))
    users = User.query.filter_by(role='employer').order_by(User.created_at.desc()).all()
    return render_template('admin/employers.html', users=users)


@admin_bp.route('/jobs')
@login_required
def manage_jobs():
    if not admin_only():
        return redirect(url_for('main.index'))
    jobs = Job.query.order_by(Job.created_at.desc()).all()
    return render_template('admin/jobs.html', jobs=jobs)
