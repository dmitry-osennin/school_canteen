from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, TextAreaField, BooleanField, PasswordField, IntegerField, SelectField, DateField
from wtforms.validators import ValidationError, DataRequired, Email, EqualTo, NumberRange
import sqlalchemy as sa
from models import db, User

class LoginForm(FlaskForm):
    username = StringField("Имя пользователя", validators=[DataRequired(message='Введите имя пользователя')])
    password = PasswordField("Пароль", validators=[DataRequired(message='Введите пароль')])
    remember = BooleanField("Запомнить меня")
    submit = SubmitField('Войти')

class RegistrationForm(FlaskForm):
    username = StringField('Имя пользователя', validators=[DataRequired(message='Введите имя пользователя')])
    email = StringField('Email', validators=[DataRequired(message='Введите email'), Email(message='Некорректный email адрес')])
    password = PasswordField('Пароль', validators=[DataRequired(message='Введите пароль')])
    password2 = PasswordField(
        'Повторите пароль', validators=[DataRequired(message='Повторите пароль'), EqualTo('password', message='Пароли не совпадают')])
    submit = SubmitField('Зарегистрироваться')

    def validate_username(self, username):
        user = db.session.scalar(sa.select(User).where(
            User.username == username.data))
        if user is not None:
            raise ValidationError('Это имя пользователя уже занято.')

    def validate_email(self, email):
        user = db.session.scalar(sa.select(User).where(
            User.email == email.data))
        if user is not None:
            raise ValidationError('Этот email уже используется.')


# === Формы для учеников ===

class UpdateAllergensForm(FlaskForm):
    allergens = StringField('Аллергены (через запятую)', validators=[DataRequired(message='Введите аллергены')])
    submit = SubmitField('Сохранить')


class SinglePaymentForm(FlaskForm):
    amount = IntegerField('Сумма (руб)', validators=[
        DataRequired(message='Введите сумму'),
        NumberRange(min=50, max=5000, message='Сумма должна быть от 50 до 5000 руб.')
    ])
    submit_single = SubmitField('Пополнить')


class SubscriptionPaymentForm(FlaskForm):
    meal_type = SelectField('Тип питания', choices=[
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед'),
        ('both', 'Завтрак и обед')
    ])
    duration = IntegerField('Количество дней', validators=[
        DataRequired(message='Введите количество дней'),
        NumberRange(min=1, max=30, message='Количество дней должно быть от 1 до 30')
    ])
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
    student_username = StringField('Имя ученика', validators=[DataRequired(message='Введите имя ученика')])
    meal_type = SelectField('Прием пищи', choices=[
        ('breakfast', 'Завтрак'),
        ('lunch', 'Обед')
    ])
    submit = SubmitField('Выдать')


class PurchaseRequestForm(FlaskForm):
    dish_id = SelectField('Блюдо', coerce=int, validators=[DataRequired(message='Выберите блюдо')])
    quantity = IntegerField('Количество', validators=[
        DataRequired(message='Введите количество'),
        NumberRange(min=1, max=1000, message='Количество должно быть от 1 до 1000')
    ])
    reason = TextAreaField('Причина', validators=[DataRequired(message='Укажите причину')])
    submit = SubmitField('Создать заявку')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        from models import Dish
        self.dish_id.choices = [(d.id, d.name) for d in Dish.query.all()]


# === Формы для администраторов ===

class ReportForm(FlaskForm):
    date_from = DateField('С даты', validators=[DataRequired(message='Выберите начальную дату')])
    date_to = DateField('По дату', validators=[DataRequired(message='Выберите конечную дату')])
    submit = SubmitField('Сформировать отчет')
