from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import json

app = Flask(__name__)

# DATABASE CONNECTION
def get_db_connection():
    conn = sqlite3.connect('sqlite.db')
    conn.row_factory = sqlite3.Row
    return conn


# CREATE TABLE
def init_db():
    conn = get_db_connection()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            amount INTEGER NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

init_db()


# HOME PAGE
@app.route('/', methods=['GET', 'POST'])
def index():

    if request.method == 'POST':

        name = request.form['name']
        amount = request.form['amount']

        conn = get_db_connection()

        conn.execute(
            'INSERT INTO transactions (name, amount) VALUES (?, ?)',
            (name, amount)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('history'))

    return render_template('index.html')


# HISTORY PAGE
@app.route('/history')
def history():

    conn = get_db_connection()

    data = conn.execute(
        'SELECT * FROM transactions'
    ).fetchall()

    conn.close()

    return render_template('history.html', data=data)


# EDIT PAGE
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    conn = get_db_connection()

    transaction = conn.execute(
        'SELECT * FROM transactions WHERE id = ?',
        (id,)
    ).fetchone()

    if request.method == 'POST':

        name = request.form['name']
        amount = request.form['amount']

        conn.execute(
            'UPDATE transactions SET name = ?, amount = ? WHERE id = ?',
            (name, amount, id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('history'))

    conn.close()

    return render_template('edit.html', transaction=transaction)


# DELETE PAGE
@app.route('/delete/<int:id>', methods=['GET', 'POST'])
def delete(id):

    conn = get_db_connection()

    transaction = conn.execute(
        'SELECT * FROM transactions WHERE id = ?',
        (id,)
    ).fetchone()

    if request.method == 'POST':

        conn.execute(
            'DELETE FROM transactions WHERE id = ?',
            (id,)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('history'))

    conn.close()

    return render_template('delete.html', transaction=transaction)


# CHART PAGE
@app.route('/chart')
def chart():

    conn = get_db_connection()

    data = conn.execute(
        'SELECT * FROM transactions'
    ).fetchall()

    conn.close()

    labels = [row['name'] for row in data]
    amounts = [row['amount'] for row in data]

    return render_template(
        'chart.html',
        labels=json.dumps(labels),
        amounts=json.dumps(amounts)
    )


if __name__ == '__main__':
    app.run(debug=True)