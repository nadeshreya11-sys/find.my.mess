from functools import wraps
from flask import flash, redirect, url_for
from flask_login import current_user

def admin_required(f):
    """
    Decorator to restrict access to administrator-only views.
    Redirection is based on user role.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if current_user.role != 'admin':
            flash("Access denied. Admin privileges required.", "danger")
            if current_user.role == 'owner':
                return redirect(url_for('owner_dashboard'))
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

def owner_required(f):
    """
    Decorator to restrict access to mess owner-only views.
    Redirection is based on user role.
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('login'))
        if current_user.role != 'owner':
            flash("Access denied. Mess Owner privileges required.", "danger")
            if current_user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))
        return f(*args, **kwargs)
    return decorated_function
