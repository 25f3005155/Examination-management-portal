from flask import Flask , render_template

app = Flask(__name__)

@app.route("/admin")
def admin():
    return render_template("admin/dashboard.html")

if __name__ == "__main__":
    app.run(debug=True)