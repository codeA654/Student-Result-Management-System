from flask import Flask, render_template  # type: ignore[reportMissingImports]

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("login.html")

@app.route("/faculty-dashboard")
def faculty_dashboard():
    return render_template("faculty_dashboard.html")

if __name__ == "__main__":
    app.run(debug=True)