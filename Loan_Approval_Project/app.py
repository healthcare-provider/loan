import os
import csv
import io
import joblib
import numpy as np

from datetime import datetime

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response
)

from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config["SECRET_KEY"] = "loan-prediction-secret-key"

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

app.config["SQLALCHEMY_DATABASE_URI"] = (
    "sqlite:///" + os.path.join(BASE_DIR, "loan_history.db")
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

MODEL_PATH = os.path.join(BASE_DIR, "loan_model.pkl")

model = None

if os.path.exists(MODEL_PATH):
    try:
        model = joblib.load(MODEL_PATH)
        print("Loan model loaded successfully.")
    except Exception as e:
        print("Model loading error:", e)


class LoanApplication(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    applicant_name = db.Column(
        db.String(120),
        nullable=False,
        default="Applicant"
    )

    income = db.Column(
        db.Float,
        nullable=False
    )

    loan_amount = db.Column(
        db.Float,
        nullable=False
    )

    credit_history = db.Column(
        db.Integer,
        nullable=False
    )

    prediction = db.Column(
        db.String(30),
        nullable=False
    )

    confidence = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    risk_level = db.Column(
        db.String(30),
        nullable=False
    )

    loan_income_ratio = db.Column(
        db.Float,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )


with app.app_context():
    db.create_all()


def calculate_risk(income, loan_amount, credit_history):

    ratio = loan_amount / income if income > 0 else 999

    if credit_history == 0:
        if ratio > 0.50:
            risk = "High"
        else:
            risk = "Medium"
    else:
        if ratio <= 0.25:
            risk = "Low"
        elif ratio <= 0.50:
            risk = "Medium"
        else:
            risk = "High"

    return risk, ratio


def get_confidence():

    if model is None:
        return 0.0

    try:
        return 0.0
    except Exception:
        return 0.0


def make_prediction(income, loan_amount, credit_history):

    data = np.array([
        [income, loan_amount, credit_history]
    ])

    if model is None:
        raise RuntimeError(
            "loan_model.pkl was not found or could not be loaded."
        )

    prediction = model.predict(data)

    result = int(prediction[0])

    confidence = 0.0

    if hasattr(model, "predict_proba"):
        try:
            probabilities = model.predict_proba(data)

            confidence = float(
                np.max(probabilities[0]) * 100
            )

        except Exception:
            confidence = 0.0

    return result, confidence


@app.route("/")
def home():

    total = LoanApplication.query.count()

    approved = LoanApplication.query.filter_by(
        prediction="Loan Approved"
    ).count()

    rejected = LoanApplication.query.filter_by(
        prediction="Loan Rejected"
    ).count()

    if total > 0:
        approval_rate = round(
            (approved / total) * 100,
            1
        )
    else:
        approval_rate = 0

    return render_template(
        "index.html",
        total=total,
        approved=approved,
        rejected=rejected,
        approval_rate=approval_rate
    )


@app.route("/predict", methods=["POST"])
def predict():

    try:

        applicant_name = request.form.get(
            "applicant_name",
            "Applicant"
        ).strip()

        income = float(
            request.form.get("income", 0)
        )

        loan_amount = float(
            request.form.get("loan_amount", 0)
        )

        credit_history = int(
            request.form.get("credit_history", 0)
        )

        if not applicant_name:
            applicant_name = "Applicant"

        if income <= 0:
            flash(
                "Income must be greater than zero.",
                "danger"
            )
            return redirect(url_for("home"))

        if loan_amount <= 0:
            flash(
                "Loan amount must be greater than zero.",
                "danger"
            )
            return redirect(url_for("home"))

        if credit_history not in [0, 1]:
            flash(
                "Invalid credit history.",
                "danger"
            )
            return redirect(url_for("home"))

        result, confidence = make_prediction(
            income,
            loan_amount,
            credit_history
        )

        if result == 1:
            prediction_text = "Loan Approved"
        else:
            prediction_text = "Loan Rejected"

        risk_level, ratio = calculate_risk(
            income,
            loan_amount,
            credit_history
        )

        application = LoanApplication(
            applicant_name=applicant_name,
            income=income,
            loan_amount=loan_amount,
            credit_history=credit_history,
            prediction=prediction_text,
            confidence=confidence,
            risk_level=risk_level,
            loan_income_ratio=ratio
        )

        db.session.add(application)
        db.session.commit()

        return render_template(
            "result.html",
            application=application,
            prediction=prediction_text,
            confidence=confidence,
            risk_level=risk_level,
            ratio=ratio
        )

    except ValueError:

        flash(
            "Please enter valid numeric values.",
            "danger"
        )

        return redirect(url_for("home"))

    except Exception as e:

        print("Prediction error:", e)

        flash(
            "Unable to process prediction.",
            "danger"
        )

        return redirect(url_for("home"))


@app.route("/dashboard")
def dashboard():

    total = LoanApplication.query.count()

    approved = LoanApplication.query.filter_by(
        prediction="Loan Approved"
    ).count()

    rejected = LoanApplication.query.filter_by(
        prediction="Loan Rejected"
    ).count()

    high_risk = LoanApplication.query.filter_by(
        risk_level="High"
    ).count()

    medium_risk = LoanApplication.query.filter_by(
        risk_level="Medium"
    ).count()

    low_risk = LoanApplication.query.filter_by(
        risk_level="Low"
    ).count()

    if total:
        approval_rate = round(
            approved / total * 100,
            1
        )
    else:
        approval_rate = 0

    recent = LoanApplication.query.order_by(
        LoanApplication.created_at.desc()
    ).limit(10).all()

    return render_template(
        "dashboard.html",
        total=total,
        approved=approved,
        rejected=rejected,
        high_risk=high_risk,
        medium_risk=medium_risk,
        low_risk=low_risk,
        approval_rate=approval_rate,
        recent=recent
    )


@app.route("/history")
def history():

    search = request.args.get(
        "search",
        ""
    ).strip()

    status = request.args.get(
        "status",
        ""
    )

    query = LoanApplication.query

    if search:
        query = query.filter(
            LoanApplication.applicant_name.ilike(
                f"%{search}%"
            )
        )

    if status in [
        "Loan Approved",
        "Loan Rejected"
    ]:
        query = query.filter_by(
            prediction=status
        )

    applications = query.order_by(
        LoanApplication.created_at.desc()
    ).all()

    return render_template(
        "history.html",
        applications=applications,
        search=search,
        status=status
    )


@app.route(
    "/delete/<int:application_id>",
    methods=["POST"]
)
def delete_application(application_id):

    application = LoanApplication.query.get_or_404(
        application_id
    )

    db.session.delete(application)

    db.session.commit()

    flash(
        "Application deleted successfully.",
        "success"
    )

    return redirect(
        url_for("history")
    )


@app.route(
    "/clear-history",
    methods=["POST"]
)
def clear_history():

    LoanApplication.query.delete()

    db.session.commit()

    flash(
        "Prediction history cleared.",
        "success"
    )

    return redirect(
        url_for("history")
    )


@app.route("/export")
def export_csv():

    applications = LoanApplication.query.order_by(
        LoanApplication.created_at.desc()
    ).all()

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow([
        "ID",
        "Applicant Name",
        "Income",
        "Loan Amount",
        "Credit History",
        "Prediction",
        "Confidence",
        "Risk Level",
        "Loan Income Ratio",
        "Date"
    ])

    for item in applications:

        writer.writerow([
            item.id,
            item.applicant_name,
            item.income,
            item.loan_amount,
            "Good" if item.credit_history == 1 else "Bad",
            item.prediction,
            round(item.confidence, 2),
            item.risk_level,
            round(item.loan_income_ratio, 3),
            item.created_at.strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ])

    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=loan_history.csv"
        }
    )


@app.errorhandler(404)
def not_found(error):

    return render_template(
        "base.html"
    ), 404


@app.errorhandler(500)
def server_error(error):

    db.session.rollback()

    flash(
        "An internal server error occurred.",
        "danger"
    )

    return redirect(
        url_for("home")
    )


if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )