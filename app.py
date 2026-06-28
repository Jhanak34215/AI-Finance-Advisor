from flask import request
import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('finance.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=? AND password=?",
            (email, password)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            return redirect('/dashboard')
        else:
            return "Invalid Email or Password"

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('finance.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users(name,email,password) VALUES(?,?,?)",
            (name, email, password)
        )

        conn.commit()
        conn.close()

        return "User Registered Successfully!"

    return render_template('register.html')

@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    # Total Expense
    cursor.execute("SELECT SUM(amount) FROM expenses")
    total_expense = cursor.fetchone()[0]

    if total_expense is None:
        total_expense = 0
        total_savings = total_income - total_expense

    # Total Transactions
    cursor.execute("SELECT COUNT(*) FROM expenses")
    total_transactions = cursor.fetchone()[0]

    conn.close()

    return render_template(
    "dashboard.html",
    total_income=total_income,
    total_expense=total_expense,
    total_transactions=total_transactions,
    total_savings=total_savings
)
    
@app.route('/expenses', methods=['GET', 'POST'])
def expenses():

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        expense_name = request.form['expense_name']
        amount = request.form['amount']
        category = request.form['category']

        cursor.execute(
    "INSERT INTO expenses(expense_name, amount, category) VALUES(?,?,?)",
    (expense_name, amount, category)
       
    )
        conn.commit()

    cursor.execute("SELECT * FROM expenses")
    expenses_list = cursor.fetchall()

    conn.close()

    return render_template(
        'expenses.html',
        expenses=expenses_list
    )
@app.route('/income', methods=['GET', 'POST'])
def income():

    if request.method == 'POST':

        amount = request.form['income']

        conn = sqlite3.connect('finance.db')
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO income(amount) VALUES(?)",
            (amount,)
        )

        conn.commit()
        conn.close()

        return "Income Saved Successfully!"

    return render_template('income.html')

@app.route('/delete/<int:id>')
def delete(id):

    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/expenses')
def init_db():
    conn = sqlite3.connect('finance.db')
    cursor = conn.cursor()

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS expenses(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        expense_name TEXT,
        amount REAL
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS income(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        amount REAL
    )
    ''')

    conn.commit()
    conn.close()

init_db()

@app.route('/budget', methods=['GET', 'POST'])
def budget():

    if request.method == 'POST':

        income = float(request.form['income'])

        food = income * 0.30
        travel = income * 0.10
        savings = income * 0.20
        education = income * 0.15
        entertainment = income * 0.10

        return render_template(
            'budget.html',
            income=income,
            food=food,
            travel=travel,
            savings=savings,
            education=education,
            entertainment=entertainment
        )

    return render_template('budget.html')

if __name__ == "__main__":
    app.run(debug=True)