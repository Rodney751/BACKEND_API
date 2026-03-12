
from fileinput import *

from flask import *
import pymysql
import pymysql.cursors
import os


# CREATE A FLASK APP

app = Flask(__name__)

# CONFIGURE THE UPLOAD FOLDER
app.config["UPLOAD_FOLDER"] = "static/images"

# CREATE A ROUTE OF THE API / ENDPOINT
@app.route('/api/Signup/', methods=['POST'])

# CREATE A FUNCTION TO HANDLE THE REQUEST

def Signup():
    if request.method == 'POST':
        # GET THE DATA FROM THE REQUEST

        username = request.form['username']
        password = request.form['passwrd']
        email = request.form['email']
        phone = request.form['phone']

        # CONNECT TO THE DATABASE
        connection = pymysql.connect(host='localhost', user='root', password='', database='sokogarden')

        # CREATE A CURSOR TO EXECUTE THE QUERY

        cursor = connection.cursor()
        cursor.execute("INSERT INTO users (username, passwrd, email, phone) VALUES (%s, %s, %s, %s)", (username, password, email, phone))

        # COMMIT THE CHANGES TO THE DATABASE
        connection.commit()

        return jsonify({
            'message': 'User registered successfully'
        })
    
# CREATE A FUNCTION TO HANDLE LOGIN

# STEP1.. DEFINE THE ROUTE

@app.route("/api/signin" , methods = ["POST"])

# CREATE A FUNCTION

def signin():

    # EXTRACT POST DATA

    email = request.form["email"]
    passwrd = request.form["passwrd"]

    # CONNECT TO THE DB

    connection = pymysql.connect(host= "localhost", user="root", password="", database="sokogarden")

    # CREATE A CURSOR TO RETURN RESULTS A DICTIONARY
    # INITIALIZE A CONNECTION

    cursor = connection.cursor(pymysql.cursors.DictCursor)

    # SQL QUERRY TO SELECT FROM THE USERS TABLE, EMAIL, PASSWORD

    sql = "select * from users where email = %s and passwrd = %s"

    # PREPARE THE DATA TO REPLACE THE PLACEHOLDER %S
    data = (email, passwrd)

    # USE THE CURSOR TO EXWCUTE THE SQL PROVIDING DATA TO REPLACE PLACEHOOLDERS
    cursor.execute(sql, data)

    # CHECK HOW ROWS ARE FOUND
    count = cursor.rowcount

    # COUNT IF ROWS ARE 0, NO USER FOUND
    if count == 0:
        return jsonify({
            "LOG IN FAILED"
        })
    
    else:
        # IF THERE IS A USER, RETURN LOGIN SUCCESSFUL AND USERS FETCHNONE() TO GET ALL USER LOGIN DETAILS
        user = cursor.fetchone()

        # RETURN THE USER SUCCESS LOGIN AS A DICTIONARY
        return jsonify({
            "message" : "LOG IN SUCCESS",
            "user" : user 
        })

# ADD PRODUCTS FUNCTION
# 1. DEFINE THE ROUTE

@app.route("/api/addproduct", methods = ["POST"])

# 2. CREATE A FUNCTION TO ADD PRODUCTS
def addproduct():
    if request.method == "POST":

        # EXTRACT POST DATA
        product_name = request.form["product_name"]
        product_description = request.form["product_description"]
        product_cost = request.form["product_cost"]
        # product_photo = request.form["product_photo"]

        # EXTRACT THE FILE
        product_photo = request.files["product_photo"]

        # GET THE FILENAME OF THE IMAGE
        photo = request.files["product_photo"]

        # GET THE IMAGE FILENAME
        filename = photo.filename

        # SPECIFY WHERE THE IMAGE WILL BE
        photo_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)

        # SAVE THE IMAGE
        photo.save(photo_path)

        # CONNECT TO THE DB
        connection = pymysql.connect(host= "localhost", user="root", password="", database="sokogarden")

        # CREATE A CURSOR TO RETURN RESULTS A DICTIONARY
        # INITIALIZE A CONNECTION

        cursor = connection.cursor()

        # SQL QUERRY TO SELECT FROM THE USERS TABLE, EMAIL, PASSWORD

        sql = "INSERT INTO products_details (products_name, product_description, product_cost,  product_photo) VALUES (%s, %s, %s, %s)"

        # PREPARE THE DATA TO REPLACE THE PLACEHOLDER %S
        data = (product_name, product_description, product_cost,  filename)

        # USE THE CURSOR TO EXeCUTE THE SQL PROVIDING DATA TO REPLACE PLACEHOOLDERS
        cursor.execute(sql, data)

        # COMMIT THE CHANGES TO THE DATABASE
        connection.commit()

        # RETURN A SUCCESS MESSAGE
        return jsonify({
        "message" : "Product added successfully"
        })

# Mpesa Payment Route/Endpoint 
import requests
import datetime
import base64
from requests.auth import HTTPBasicAuth

@app.route('/api/mpesa_payment', methods=['POST'])
def mpesa_payment():
    if request.method == 'POST':
        amount = request.form['amount']
        phone = request.form['phone']
        # GENERATING THE ACCESS TOKEN
        # create an account on safaricom daraja
        consumer_key = "GTWADFxIpUfDoNikNGqq1C3023evM6UH"
        consumer_secret = "amFbAoUByPV2rM5A"

        api_URL = "https://sandbox.safaricom.co.ke/oauth/v1/generate?grant_type=client_credentials"  # AUTH URL
        r = requests.get(api_URL, auth=HTTPBasicAuth(consumer_key, consumer_secret))

        data = r.json()
        access_token = "Bearer" + ' ' + data['access_token']

        #  GETTING THE PASSWORD
        timestamp = datetime.datetime.today().strftime('%Y%m%d%H%M%S')
        passkey = 'bfb279f9aa9bdbcf158e97dd71a467cd2e0c893059b10f78e6b72ada1ed2c919'
        business_short_code = "174379"
        data = business_short_code + passkey + timestamp
        encoded = base64.b64encode(data.encode())
        password = encoded.decode('utf-8')

        # BODY OR PAYLOAD
        payload = {
            "BusinessShortCode": "174379",
            "Password": "{}".format(password),
            "Timestamp": "{}".format(timestamp),
            "TransactionType": "CustomerPayBillOnline",
            "amount": amount,  # use 1 when testing
            "PartyA": phone,  # change to your number
            "PartyB": "174379",
            "PhoneNumber": phone,
            "CallBackURL": "https://modcom.co.ke/api/confirmation.php",
            "AccountReference": "account",
            "TransactionDesc": "account"
        }

        # POPULAING THE HTTP HEADER
        headers = {
            "Authorization": access_token,
            "Content-Type": "application/json"
        }

        url = "https://sandbox.safaricom.co.ke/mpesa/stkpush/v1/processrequest"  # C2B URL

        response = requests.post(url, json=payload, headers=headers)
        print(response.text)
        return jsonify({"message": "Please Complete Payment in Your Phone and we will deliver in minutes"})
        

# RUN THE APP
if __name__ == '__main__':
    app.run(debug=True)
