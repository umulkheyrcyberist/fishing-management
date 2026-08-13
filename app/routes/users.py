from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from models.user import User
from models.activity_log import ActivityLog

users_bp = Blueprint('users', __name__, url_prefix='/users')


@users_bp.route('/')
@login_required
def index():
    if not current_user.has_role('OWNER', 'MANAGER'):
        flash('Permission denied.', 'danger')
        return redirect(url_for('dashboard.index'))

    users = User.query.order_by(User.created_at.desc()).all()
    logs = ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(30).all()
    return render_template('users.html', users=users, logs=logs)


@users_bp.route('/<int:id>/toggle-status', methods=['POST'])
@login_required
def toggle_status(id):
    if not current_user.has_role('OWNER'):
        flash('Permission denied. Owner access required.', 'danger')
        return redirect(url_for('users.index'))

    user = User.query.get_or_404(id)
    if user.id == current_user.id:
        flash('Cannot deactivate your own account.', 'warning')
        return redirect(url_for('users.index'))

    user.is_active = not user.is_active
    db.session.commit()

    flash(f'User status updated for {user.username}.', 'success')
    return redirect(url_for('users.index'))