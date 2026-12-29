"""Connects SQLAlchemy to the Flask app."""
import os

import sqlalchemy as sa
from flask import abort
from flask.globals import app_ctx
from sqlalchemy import orm


class Query(orm.Query):
    def get_or_404(self, ident):
        found = self.session.get(self.column_descriptions[0]['entity'], ident)
        if found is None:
            abort(404)
        return found


make_session = orm.sessionmaker(query_cls=Query)

# One session per app context, so that code in a nested `with app.app_context()`
# commits on its own and never touches the session of the request around it.
session = orm.scoped_session(
    make_session,
    scopefunc=lambda: id(app_ctx._get_current_object()),
)


class Model(orm.DeclarativeBase):
    query = session.query_property()

    def __repr__(self):
        return f'<{type(self).__name__} {self.id}>'


def init_app(app, filename):
    """Store the data in `filename`, inside the app's instance folder."""
    os.makedirs(app.instance_path, exist_ok=True)
    path = os.path.join(app.instance_path, filename)
    make_session.configure(bind=sa.create_engine(sa.URL.create('sqlite', database=path)))

    @app.teardown_appcontext
    def close_session(_error):
        session.remove()


def create_all():
    Model.metadata.create_all(session.get_bind())
