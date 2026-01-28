from flask import Flask, render_template
# from sqlalchemy import select, create_engine
# from sqlalchemy.orm import Session
from models import db, User, Dish

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///canteen.db'
db.init_app(app)

@app.route("/")
def hello_world():
    print("ppppp")
    return "<p>Hello, World!</p>"

# @app.route('/hello/')
@app.route('/hello/<name>')
def hello(name=None):
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('hello.html', username=user.username, role=user.role)
    return render_template('hello.html', person=name)

@app.route('/user/')
def user_list():
    stmt = db.select(User)
    users = db.session.execute(stmt).scalars().all()
    print("users:", users)
    return render_template('user-list.html', users=users)

@app.route('/dishes/')
def dishes_list():
    stmt = db.select(Dish)
    dishes = db.session.execute(stmt).scalars().all()
    # print("users:", dishes)
    return render_template('dishes-list.html', dishes=dishes)

@app.route('/user/<name>')
def user_profile(name=None):
    stmt = db.select(User).filter_by(username=name)
    user = db.session.execute(stmt).scalar_one()
    print("user:", user)
    return render_template('user-profile.html', user=user)