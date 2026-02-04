from logging import Manager
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_required, login_user, current_user, logout_user

# from sqlalchemy import select, create_engine
# from sqlalchemy.orm import Session
from forms import LoginForm
from models import db, User, Dish

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
app.debug = True
app.config['SECRET_KEY'] = 'a really really really really long secret key xyz'
db.init_app(app)
manager = Manager(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.query(User).get(user_id)

@app.route('/login/', methods=['post',  'get'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = db.session.query(User).filter(User.username == form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            return redirect(url_for('profile'))

        flash("Invalid username/password", 'error')
        return redirect(url_for('login'))
    
    return render_template('login.html', form=form)

@app.route('/logout/')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('login'))

@app.route("/")
def hello_world():
    print("hello_world")
    return "<p>Hello, World!</p>"

# @app.route('/hello/')
@app.route('/hello/<name>')
@login_required
def hello(name=None):
    print("hello/<name>")
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('hello.html', user=user)

@app.route('/user/')
@login_required
def user_list():
    stmt = db.select(User)
    users = db.session.execute(stmt).scalars().all()
    print("users:", users)
    return render_template('user-list.html', users=users)

@app.route('/dishes/')
@login_required
def dishes_list():
    stmt = db.select(Dish)
    dishes = db.session.execute(stmt).scalars().all()
    # print("users:", dishes)
    return render_template('dishes-list.html', dishes=dishes)

@app.route('/profile/')
@login_required
def profile():
    user = current_user
    print("user:", user)
    return render_template('user-profile.html', user=user)

@app.route('/user/<name>')
@login_required
def user_profile(name=None):
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('user-profile.html', user=user)