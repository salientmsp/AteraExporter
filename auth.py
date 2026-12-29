"""Signs people in and out with Flask's signed session cookie."""
from functools import wraps

from flask import current_app, flash, g, redirect, request, session, url_for
from werkzeug.local import LocalProxy

# Kept from Flask-Login, so that people who are signed in stay signed in.
SESSION_KEY = '_user_id'


class Anonymous:
    is_authenticated = False


class UserMixin:
    is_authenticated = True


def init_app(app, load_user):
    """`load_user` takes a user id and returns that user, or None."""
    def find_user():
        if 'user' not in g:
            user_id = session.get(SESSION_KEY)
            g.user = (load_user(user_id) if user_id is not None else None) or Anonymous()
        return g.user

    app.extensions['find_user'] = find_user
    app.context_processor(lambda: {'current_user': current_user})


def _find_user():
    return current_app.extensions['find_user']()


current_user = LocalProxy(_find_user)


def login_user(user):
    session[SESSION_KEY] = str(user.id)
    g.user = user


def logout_user():
    session.pop(SESSION_KEY, None)
    g.user = Anonymous()


def login_required(view):
    @wraps(view)
    def checked(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Please log in to access this page.')
            return redirect(url_for('login', next=request.full_path.rstrip('?')))
        return view(*args, **kwargs)
    return checked
