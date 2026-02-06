from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, BooleanField, PasswordField, IntegerField, SelectField, DateField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, NumberRange
import sqlalchemy as sa
from models import db, User

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")
    submit = SubmitField()

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    password2 = PasswordField(
        'Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

    def validate_username(self, username):
        user = db.session.scalar(sa.select(User).where(
            User.username == username.data))
        if user is not None:
            raise ValidationError('Please use a different username.')

    def validate_email(self, email):
        user = db.session.scalar(sa.select(User).where(
            User.email == email.data))
        if user is not None:
            raise ValidationError('Please use a different email address.')


# === Формы для учеников ===

class UpdateAllergensForm(FlaskForm):
    allergens = StringField('Аллергены (через запятую)', validators=[DataRequired()])
    submit = SubmitField('Сохранить')


class SinglePaymentForm(FlaskForm):
    amount = IntegerField('Сумма (руб)', validators=[DataRequired(), NumberRange(min=50, max=5000)])
    submit_single = SubmitField('Пополнить')


class SubscriptionPaymentForm(FlaskForm):
    meal_type = SelectField('Тип питания', choices=[
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед'),
        ('both', 'Завтрак и обед')
    ])
    duration = IntegerField('Количество дней', validators=[DataRequired(), NumberRange(min=1, max=30)])
    submit_sub = SubmitField('Оформить абонемент')


class CheckInForm(FlaskForm):
    meal_type = SelectField('Прием пищи', choices=[
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед')
    ])
    submit = SubmitField('Отметиться')


class ReviewForm(FlaskForm):
    rating = SelectField('Оценка', choices=[
        (5, '5 звезд'),
        (4, '4 звезды'),
        (3, '3 звезды'),
        (2, '2 звезды'),
        (1, '1 звезда')
    ], coerce=int)
    comment = TextAreaField('Комментарий')
    submit = SubmitField('Отправить отзыв')


# === Формы для поваров ===

class MarkServingForm(FlaskForm):
    student_username = StringField('Имя ученика', validators=[DataRequired()])
    meal_type = SelectField('Прием пищи', choices=[
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед')
    ])
    submit = SubmitField('Выдать')


class PurchaseRequestForm(FlaskForm):
    dish_id = SelectField('Блюдо', coerce=int, validators=[DataRequired()])
    quantity = IntegerField('Количество', validators=[DataRequired(), NumberRange(min=1, max=1000)])
    reason = TextAreaField('Причина', validators=[DataRequired()])
    submit = SubmitField('Создать заявку')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from models import Dish
        self.dish_id.choices = [(d.id, d.name) for d in Dish.query.all()]


# === Формы для администраторов ===

class ReportForm(FlaskForm):
    date_from = DateField('С даты', validators=[DataRequired()])
    date_to = DateField('По дату', validators=[DataRequired()])
    submit = SubmitField('Сформировать отчет')    