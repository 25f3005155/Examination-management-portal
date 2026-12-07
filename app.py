from flask import Flask, render_template

app = Flask("__name__")

@app.route("/admin")
def admin_dashboard():
    return render_template("/templates/admin/dashboard.html")

app.run(debug=True)