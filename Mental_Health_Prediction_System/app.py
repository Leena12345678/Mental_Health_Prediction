from flask import Flask, render_template, request, jsonify,redirect, session, url_for
import pickle
import numpy as np
import pymysql
from datetime import date
# import mysql.connector

app = Flask(__name__)
app.secret_key = 'leena_123_secure_key'

# Load your model
model = pickle.load(open(r"C:\Users\leena\Desktop\Mental_Health_Prediction_System\MHP_model.sav", "rb"))

# Same mapping as your HTML
data_mapping = {
    'Rearely/Never': 0, 'Sometimes': 1, 'often': 2, 'Always': 3,
    'None': 4, 'Less than 2 hours': 5, '2-5 hours': 6, 'More than 5 hours': 7,
    'less than 30 minutes': 8, '30-60 minutes': 9, 'More than 1 hour': 10,
    'Never': 11, 'Rarely': 12, 'Regularly': 13,
    'Consistently high': 14, 'Mostly stable': 15, 'Frequently low': 16, 'Very low': 17
}

labels = [
    "ADHD", "Anxiety", "Bipolar Disorder", "Borderline Personality Disorder",
    "Depression", "Eating Disorder", "PTSD", "Schizophrenia", "Substance Use Disorders"
]

def connect_database():
    try:
        db=pymysql.connect(host="localhost", port=3306, user="root", password="leen@Amrutkar111", database="mental_health")
        return db
    except Exception as e:
        print("Database connection failed:", e)
        raise e
    


    # global mycursor,conn
    # try:
    #     conn=pymysql.connect(host="localhost",port=3306,user="root",password="kirti@23")
    #     mycursor=conn.cursor()
    #     #print(conn)
    # except Exception as e:
    #     print("Database connection failed:", e)
    #     return

    # mycursor.execute("USE mental_health")     
    # mycursor.execute("DESC users")
    # result=mycursor.fetchall()  
    # print(result)


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/detect')
def detect():
    return render_template('detect.html')

@app.route("/detect", methods=["POST"])
def predict():
    data = request.json
    try:
        values = []
        for i in range(1, 19):  # s1 to s18
            text_value = data.get(f"s{i}")
            values.append(data_mapping[text_value])
        
        input_array = np.array(values).reshape(1, -1)
        result_index = model.predict(input_array)[0]
        prediction = labels[result_index]

        return jsonify({"prediction": prediction})
    
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/register')
def register():
    return render_template('register.html')

@app.route("/register", methods=["POST"])
def create():
    data = request.json
    try:
        name = data.get("name")
        age = data.get("age")
        gender = data.get("gender")
        email = data.get("email")
        password = data.get("password")

        conn = connect_database()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, age, gender, email, password) VALUES (%s, %s, %s, %s, %s)", (name, age, gender, email, password))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({"message": "Registration successful"})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route('/login', methods=["POST"])
def login():
    data = request.json
    try:
        username = data.get("username")
        password = data.get("password")

        conn = connect_database()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM users WHERE email=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        conn.close()
        cursor.close()

        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            return jsonify({"message": "Login successful!","redirect": "/profile"})
        else:
            return jsonify({"error": "Invalid email or password"})
    except Exception as e:
        return jsonify({"error": str(e)})


@app.route('/contact')
def contact():
    return render_template('contact.html')


@app.route('/profile')
def profile():
    if "user_id" in session:
        conn = connect_database()
        cursor = conn.cursor()
        cursor.execute("SELECT name, age, gender FROM users WHERE id = %s", (session["user_id"],))
        row = cursor.fetchone()
        if row:
            user = {
                "name": row[0],
                "age": row[1],
                "gender": row[2]
            }
        else:
            user = None

        cursor.execute("SELECT id, report_date FROM reports WHERE user_id = %s", (session["user_id"],))
        rows = cursor.fetchall()

        reports = []
        for row in rows:
            reports.append({
                "id": row[0],
                "report_date": row[1]
            })
        
        return render_template('profile.html', user=user, reports=reports)
    else:
        return render_template('profile.html', user=None, reports=None)

@app.route("/save_report", methods=["POST"])
def save_report():
    if "user_id" not in session:
        return jsonify({"success": False, "message": "User not logged in"}), 401
    data = request.json
    try:
        prediction = data.get("prediction")
        risk_factors = data.get("risk_factors")
        suggestions = data.get("suggestions")
        report_date = date.today()

        conn = connect_database()
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO reports (user_id, prediction, risk_factors, suggestions, report_date)
            VALUES (%s, %s, %s, %s, %s)
        """, (session["user_id"], prediction, risk_factors, suggestions, report_date))

        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Report saved successfully!"})

    except Exception as e:
        print("Error saving report:", e)
        return jsonify({"success": False, "message": "Failed to save report."}), 500



@app.route('/view_reports')
def view_reports():
    # user_id = session.get('user_id')
    if "user_id" not in session:
        return "Please login first"
    
    conn = connect_database()
    cursor = conn.cursor()
    cursor.execute("SELECT id, report_date FROM reports WHERE user_id = %s", (session["user_id"],))
    reports = cursor.fetchall()
    conn.close()

    return render_template('profile.html', reports=reports)


@app.route('/get_report/<int:report_id>', methods=['GET'])
def get_report(report_id):
    # user_id = session.get('user_id')
    if "user_id" not in session:
        return jsonify({'error': 'User not logged in'}), 400

    conn = connect_database()
    cursor = conn.cursor()
    # print(f"report_id: {report_id}, user_id: {user_id}")
    cursor.execute("""
        SELECT prediction, risk_factors, suggestions
        FROM reports
        WHERE id = %s AND user_id = %s
    """, (report_id, session["user_id"]))
    row = cursor.fetchone()
    conn.close()
    cursor.close()

    if row:
        return jsonify({
            'prediction': row[0],
            'risk_factors': row[1],
            'suggestions': row[2],
        })
    else:
        return jsonify({'error': 'Report not found'}), 404  


    
@app.route('/logout', methods=['GET'])
def logout():
    session.clear()  # removes all session data
    return render_template('profile.html')  # or wherever you want to redirect

if __name__ == '__main__':
    app.run(debug=True)
