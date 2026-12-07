from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Email, Length, EqualTo, Regexp, ValidationError
from models import User

_lower = lambda s: s.strip().lower() if isinstance(s, str) else s


class RegisterForm(FlaskForm):
    email = StringField("Email", filters=[_lower],
                        validators=[InputRequired(), Email(message="Enter a valid email address."), Length(max=150)])
    password = PasswordField("Password", validators=[
        InputRequired(), Length(min=8, max=128, message="Use at least 8 characters."),
        Regexp(r"^(?=.*[A-Za-z])(?=.*\d).+$", message="Include at least one letter and one number.")])
    confirm = PasswordField("Confirm password", validators=[
        InputRequired(), EqualTo("password", message="Passwords do not match.")])
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data).first():
            raise ValidationError("That email is already registered. Sign in instead.")


class LoginForm(FlaskForm):
    email = StringField("Email", filters=[_lower], validators=[InputRequired(), Email()])
    password = PasswordField("Password", validators=[InputRequired()])
    submit = SubmitField("Sign in")
