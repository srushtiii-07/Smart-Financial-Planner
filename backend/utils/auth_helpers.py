"""Password hashing and session-based authentication decorators."""

from functools import wraps
from flask import jsonify, redirect, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


def hash_password(plain_password):
    """Hash a plaintext password using Werkzeug's PBKDF2/scrypt hashing."""
    return generate_password_hash(plain_password)


def verify_password(password_hash, plain_password):
    """Verify a plaintext password against a stored password hash."""
    if not password_hash or not plain_password:
        return False
    return check_password_hash(password_hash, plain_password)


def current_user_id():
    """Return the authenticated user's ID from the Flask session, or None."""
    return session.get("user_id")


def login_required_api(view_fn):
    """Protect REST API routes; returns HTTP 401 JSON when unauthenticated."""
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not current_user_id():
            return jsonify({"error": "Authentication required. Please log in."}), 401
        return view_fn(*args, **kwargs)
    return wrapped


def login_required_page(view_fn):
    """Protect HTML page routes; redirects unauthenticated users to /login."""
    @wraps(view_fn)
    def wrapped(*args, **kwargs):
        if not current_user_id():
            return redirect(url_for("pages.login_page", next=request.path))
        return view_fn(*args, **kwargs)
    return wrapped
