from functools import wraps
from flask import (
    session, redirect, url_for, request,
    current_app, render_template
)


def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_group' not in session:  # Дополнительная функциональность
            return redirect(url_for('auth_bp.auth_index'))

        return func(*args, **kwargs)

    return wrapper


def group_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if 'user_group' not in session:
            return redirect(url_for('auth_bp.auth_index'))

        user_group = session['user_group']
        permissions = current_app.config['group_permissions']
        allowed_endpoints = permissions.get(user_group, [])

        if request.endpoint not in allowed_endpoints:
            return render_template('access_denied.html'), 403

        return func(*args, **kwargs)

    return wrapper
