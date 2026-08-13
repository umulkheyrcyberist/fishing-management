import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from decimal import Decimal
from app import db
from models.business import Business
from models.activity_log import ActivityLog

settings_bp = Blueprint('settings', __name__, url_prefix='/settings')


@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if not current_user.has_role('OWNER', 'MANAGER'):
        flash('Permission denied.', 'danger')
        return redirect(url_for('dashboard.index'))

    biz = Business.query.first()
    if not biz:
        biz = Business()
        db.session.add(biz)
        db.session.commit()

    if request.method == 'POST':
        biz.name = request.form.get('name')
        biz.phone = request.form.get('phone')
        biz.email = request.form.get('email')
        biz.address = request.form.get('address')
        biz.currency = request.form.get('currency', 'USD')
        biz.exchange_rate = Decimal(request.form.get('exchange_rate', '1.0000'))

        if 'logo' in request.files:
            file = request.files['logo']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)
                biz.logo_path = f"uploads/{filename}"

        log = ActivityLog(
            user_id=current_user.id,
            action='UPDATE',
            module='SETTINGS',
            description='Updated business system settings',
            ip_address=request.remote_addr
        )
        db.session.add(log)
        db.session.commit()

        flash('Business settings updated successfully.', 'success')
        return redirect(url_for('settings.index'))

    return render_template('settings.html', business=biz)