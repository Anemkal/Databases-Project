from flask import Flask, render_template, request, redirect, url_for, session
import pymysql
import hashlib

app = Flask(__name__)
app.secret_key = 'airlinekey123'

def get_db():
    return pymysql.connect(
        host='localhost',
        user='root',
        password='',
        database='airline_db',
        port=3306
    )

@app.route('/')
def home():
    flights = []
    if request.args.get('departure') or request.args.get('arrival'):
        db = get_db()
        cursor = db.cursor()
        departure = request.args.get('departure', '')
        arrival = request.args.get('arrival', '')
        date = request.args.get('date', '')
        query = '''SELECT f.flight_number, f.airline_name, f.departure_dt, f.arrival_dt,
                   f.base_price, f.status, ap1.city as dep_city, ap2.city as arr_city
                   FROM Flight f
                   JOIN Airport ap1 ON f.departure_airport = ap1.airport_code
                   JOIN Airport ap2 ON f.arrival_airport = ap2.airport_code
                   WHERE f.departure_dt > NOW()
                   AND (ap1.city LIKE %s OR f.departure_airport LIKE %s)
                   AND (ap2.city LIKE %s OR f.arrival_airport LIKE %s)'''
        params = ['%'+departure+'%', '%'+departure+'%', '%'+arrival+'%', '%'+arrival+'%']
        if date:
            query += ' AND DATE(f.departure_dt) = %s'
            params.append(date)
        cursor.execute(query, params)
        flights = cursor.fetchall()
        db.close()
    return render_template('home.html', flights=flights)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        hashed = hashlib.md5(password.encode()).hexdigest()
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM Customer WHERE email=%s AND password=%s', (username, hashed))
        customer = cursor.fetchone()
        if customer:
            session['user'] = username
            session['role'] = 'customer'
            db.close()
            return redirect(url_for('customer_home'))
        cursor.execute('SELECT * FROM Airline_Staff WHERE username=%s AND password=%s', (username, hashed))
        staff = cursor.fetchone()
        if staff:
            session['user'] = username
            session['role'] = 'staff'
            db.close()
            return redirect(url_for('staff_home'))
        error = 'Invalid credentials'
        db.close()
    return render_template('login.html', error=error)

@app.route('/register_customer', methods=['GET', 'POST'])
def register_customer():
    error = None
    if request.method == 'POST':
        email = request.form['email']
        password = hashlib.md5(request.form['password'].encode()).hexdigest()
        name = request.form['name']
        building = request.form['building']
        street = request.form['street']
        city = request.form['city']
        state = request.form['state']
        phone = request.form['phone']
        passport_num = request.form['passport_num']
        passport_expiry = request.form['passport_expiry']
        passport_country = request.form['passport_country']
        dob = request.form['dob']
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM Customer WHERE email=%s', (email,))
        if cursor.fetchone():
            error = 'Email already registered'
        else:
            cursor.execute('''INSERT INTO Customer VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)''',
                (email, name, password, building, street, city, state, phone, passport_num, passport_expiry, passport_country, dob))
            db.commit()
            db.close()
            return redirect(url_for('login'))
        db.close()
    return render_template('register_customer.html', error=error)

@app.route('/register_staff', methods=['GET', 'POST'])
def register_staff():
    error = None
    if request.method == 'POST':
        username = request.form['username']
        password = hashlib.md5(request.form['password'].encode()).hexdigest()
        airline = request.form['airline']
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        dob = request.form['dob']
        email = request.form['email']
        db = get_db()
        cursor = db.cursor()
        cursor.execute('SELECT * FROM Airline_Staff WHERE username=%s', (username,))
        if cursor.fetchone():
            error = 'Username already taken'
        else:
            cursor.execute('''INSERT INTO Airline_Staff VALUES (%s,%s,%s,%s,%s,%s,%s)''',
                (username, airline, password, first_name, last_name, dob, email))
            db.commit()
            db.close()
            return redirect(url_for('login'))
        db.close()
    return render_template('register_staff.html', error=error)

@app.route('/search_flights')
def search_flights():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))
    flights = []
    if request.args.get('departure') or request.args.get('arrival'):
        db = get_db()
        cursor = db.cursor()
        departure = request.args.get('departure', '')
        arrival = request.args.get('arrival', '')
        date = request.args.get('date', '')
        query = '''SELECT f.flight_number, f.airline_name, f.departure_dt, f.arrival_dt,
                   f.base_price, f.status, ap1.city as dep_city, ap2.city as arr_city
                   FROM Flight f
                   JOIN Airport ap1 ON f.departure_airport = ap1.airport_code
                   JOIN Airport ap2 ON f.arrival_airport = ap2.airport_code
                   WHERE f.departure_dt > NOW()
                   AND (ap1.city LIKE %s OR f.departure_airport LIKE %s)
                   AND (ap2.city LIKE %s OR f.arrival_airport LIKE %s)'''
        params = ['%'+departure+'%', '%'+departure+'%', '%'+arrival+'%', '%'+arrival+'%']
        if date:
            query += ' AND DATE(f.departure_dt) = %s'
            params.append(date)
        cursor.execute(query, params)
        flights = cursor.fetchall()
        db.close()
    return render_template('customer_home.html', flights=flights, user=session['user'])

@app.route('/customer_home')
def customer_home():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))
    return render_template('customer_home.html', user=session['user'], flights=[])

@app.route('/my_flights')
def my_flights():
    if session.get('role') != 'customer':
        return redirect(url_for('login'))
    db = get_db()
    cursor = db.cursor()
    cursor.execute('''SELECT f.flight_number, f.airline_name, f.departure_dt, f.arrival_dt,
                      f.status, ap1.city as dep_city, ap2.city as arr_city
                      FROM Flight f
                      JOIN Ticket t ON f.flight_number = t.flight_number AND f.airline_name = t.airline_name AND f.departure_dt = t.departure_dt
                      JOIN Airport ap1 ON f.departure_airport = ap1.airport_code
                      JOIN Airport ap2 ON f.arrival_airport = ap2.airport_code
                      WHERE t.customer_email = %s AND f.departure_dt > NOW()
                      ORDER BY f.departure_dt''', (session['user'],))
    flights = cursor.fetchall()
    db.close()
    return render_template('my_flights.html', flights=flights)

@app.route('/staff_home')
def staff_home():
    if session.get('role') != 'staff':
        return redirect(url_for('login'))
    return render_template('staff_home.html', user=session['user'])

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
