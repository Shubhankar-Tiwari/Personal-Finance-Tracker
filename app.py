from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.secret_key = "secret"  # required for session
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
db = SQLAlchemy(app)

# User Table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(50), nullable=False)
    balance = db.Column(db.Float, default=0)

# Transaction Table
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(10))  # income or expense
    amount = db.Column(db.Float)
    date = db.Column(db.String(50))

# Create DB
with app.app_context():
    db.create_all()

# Home Page
@app.route('/')
def index():
    return render_template("index.html")

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            return "Username already exists!"
        new_user = User(username=username, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect('/login')
    return render_template("register.html")

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, password=password).first()
        if user:
            session['user_id'] = user.id
            return redirect('/dashboard')
        else:
            return "Invalid credentials!"
    return render_template("login.html")

# Dashboard
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        type_ = request.form['type']
        amount = float(request.form['amount'])
        transaction = Transaction(
            user_id=user.id, 
            type=type_, 
            amount=amount, 
            date=datetime.now().strftime("%Y-%m-%d %H:%M")
        )
        db.session.add(transaction)
        if type_ == "income":
            user.balance += amount
        else:
            user.balance -= amount
        db.session.commit()
    transactions = Transaction.query.filter_by(user_id=user.id).all()
    return render_template("dashboard.html", user=user, transactions=transactions)

# Logout
@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect('/')

if __name__ == "__main__":
    app.run(debug=True)
