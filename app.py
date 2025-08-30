from flask import Flask, request, jsonify, render_template
from flask_mysqldb import MySQL
from flask_socketio import SocketIO
from db_config import db_config
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

# MySQL Config
app.config['MYSQL_HOST'] = db_config['host']
app.config['MYSQL_USER'] = db_config['user']
app.config['MYSQL_PASSWORD'] = db_config['password']
app.config['MYSQL_DB'] = db_config['database']

mysql = MySQL(app)

# Scheduler for real-time notifications
scheduler = BackgroundScheduler()
scheduler.start()

def normalize_time(dt):
    return dt.strftime('%Y-%m-%d %I:%M %p')

def check_due_appointments():
    with app.app_context():
        cur = mysql.connection.cursor()
        now = normalize_time(datetime.now())
        cur.execute("SELECT id, name FROM appointments WHERE CONCAT(date, ' ', time) = %s", (now,))
        due = cur.fetchall()
        for appt in due:
            socketio.emit('notification', {'message': f'Appointment for {appt[1]} is due now!'}, broadcast=True)
            cur.execute("DELETE FROM appointments WHERE id = %s", (appt[0],))
            mysql.connection.commit()
        cur.close()

scheduler.add_job(check_due_appointments, 'interval', minutes=1)

@app.route('/')
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM appointments ORDER BY id DESC")
    rows = cur.fetchall()
    cur.close()

    appointments = [{
        'id': r[0],
        'name': r[1],
        'date': r[2].strftime('%Y-%m-%d'),
        'time': r[3],
        'purpose': r[4]
    } for r in rows]

    return render_template('index.html', appointments=appointments)

@app.route('/book', methods=['POST'])
def book():
    data = request.get_json()
    name = data.get('name')
    date = data.get('date')
    time = data.get('time')
    purpose = data.get('purpose')

    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM appointments WHERE date=%s AND time=%s", (date, time))
        if cur.fetchone():
            return jsonify({'success': False, 'message': 'Appointment already exists at this time.'}), 400
        cur.execute("INSERT INTO appointments (name, date, time, purpose) VALUES (%s,%s,%s,%s)",
                    (name, date, time, purpose))
        mysql.connection.commit()
        cur.execute("SELECT LAST_INSERT_ID()")
        new_id = cur.fetchone()[0]
        cur.close()
        return jsonify({'success': True, 'message': 'Appointment booked successfully', 'id': new_id}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/delete', methods=['POST'])
def delete():
    data = request.get_json()
    appt_id = data.get('id')
    try:
        cur = mysql.connection.cursor()
        cur.execute("DELETE FROM appointments WHERE id=%s", (appt_id,))
        mysql.connection.commit()
        cur.close()
        return jsonify({'success': True, 'message': 'Appointment deleted successfully'}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    socketio.run(app, debug=True)
