from flask import Flask, render_template, request, redirect, session, send_file, url_for
import csv
from datetime import datetime

app = Flask(__name__)
app.secret_key = "mehendi_secret_key"

# Temporary storage
orders = []

ADMIN_PASSWORD = "admin123"


# =========================
# HOME
# =========================
@app.route('/')
def home():
    return render_template('index.html')


# =========================
# PRODUCTS PAGE
# =========================
@app.route('/products')
def products():
    return render_template('products.html')


# =========================
# PLACE ORDER
# =========================
@app.route('/place-order', methods=['GET', 'POST'])
def place_order():

    if request.method == 'POST':

        name = request.form.get('name')
        phone = request.form.get('phone')
        address = request.form.get('address')
        product = request.form.get('product')
        quantity = request.form.get('quantity')

        if not all([name, phone, address, product, quantity]):
            return render_template(
                "order.html",
                error="All fields are required!"
            )

        order = {
            "name": name,
            "phone": phone,
            "address": address,
            "product": product,
            "quantity": quantity,
            "date": datetime.now().strftime("%d-%m-%Y %I:%M %p")
        }

        orders.append(order)

        return render_template(
            "index.html",
            success="✅ Order Placed Successfully!"
        )

    return render_template("order.html")


# =========================
# OLD ORDER URL SUPPORT
# =========================
@app.route('/order')
def order():
    return redirect('/place-order')


# =========================
# ADMIN LOGIN
# =========================
@app.route('/admin', methods=['GET', 'POST'])
def admin():

    if request.method == 'POST':

        password = request.form.get('password')

        if password == ADMIN_PASSWORD:

            session['admin'] = True

            return redirect('/admin-dashboard')

        return render_template(
            'admin_login.html',
            error='Wrong Password!'
        )

    return render_template('admin_login.html')


# =========================
# ADMIN DASHBOARD
# =========================
@app.route('/admin-dashboard')
def admin_dashboard():

    if not session.get('admin'):
        return redirect('/admin')

    return render_template(
        'admin.html',
        orders=orders
    )


# =========================
# DOWNLOAD REPORT
# =========================
@app.route('/download-report')
def download_report():

    if not session.get('admin'):
        return redirect('/admin')

    file_path = "orders_report.csv"

    with open(file_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow([
            "Customer Name",
            "Phone Number",
            "Address",
            "Product",
            "Quantity",
            "Order Date"
        ])

        for order in orders:

            writer.writerow([
                order["name"],
                order["phone"],
                order["address"],
                order["product"],
                order["quantity"],
                order["date"]
            ])

    return send_file(
        file_path,
        as_attachment=True
    )


# =========================
# LOGOUT ADMIN
# =========================
@app.route('/logout-admin')
def logout_admin():

    session.pop('admin', None)

    return redirect('/admin')


# =========================
# SECURITY
# =========================
@app.before_request
def protect_admin():

    protected_routes = [
        '/admin-dashboard',
        '/download-report'
    ]

    if request.path in protected_routes:

        if not session.get('admin'):
            return redirect('/admin')


# =========================
# RUN
# =========================
if __name__ == '__main__':
    app.run(debug=True)