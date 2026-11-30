from __future__ import annotations

from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, FileRequired
from wtforms import PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Length, Regexp


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(3, 64)])
    password = PasswordField("Password", validators=[DataRequired(), Length(8, 128)])
    submit = SubmitField("Register")


class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class PredictForm(FlaskForm):
    domain = StringField(
        "Domain",
        validators=[
            DataRequired(),
            Length(1, 253),
            # Регулярка: должна быть хотя бы одна буква и хотя бы одна точка
            Regexp(
                r"^(?=.*[a-zA-Z])(?=.*\.).+$",
                message="Please enter a valid domain (e.g., example.com)",
            ),
        ],
    )
    submit = SubmitField("Check")


class BatchForm(FlaskForm):
    file = FileField(
        "TXT file with domains",
        validators=[FileRequired(), FileAllowed(["txt"], "Only .txt files are allowed!")],
    )
    submit = SubmitField("Upload & Check")
