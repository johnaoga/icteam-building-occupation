import click
from werkzeug.security import generate_password_hash
from . import db
from .models import User


def register_cli(app):
    @app.cli.command("create-user")
    @click.argument("email")
    @click.password_option(prompt=True, confirmation_prompt=True)
    def create_user(email, password):
        with app.app_context():
            if User.query.filter_by(email=email).first():
                click.echo("User already exists")
                return
            user = User(email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            click.echo(f"Created user {email}")

