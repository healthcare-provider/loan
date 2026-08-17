import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
df = pd.read_csv("loan_data.csv")
print("\nDataset:")
print(df)
print("\nDataset shape:")
print(df.shape)
FEATURES = [
    "income",
    "loan_amount",
    "credit_history"
]
TARGET = "Loan_Status"
X = df[FEATURES]
y = df[TARGET]
X_train, X_test, y_train, y_test = train_test_split(

    X,
    y,

    test_size=0.20,

    random_state=42,

    stratify=y

)
model = RandomForestClassifier(

    n_estimators=200,

    max_depth=8,

    min_samples_split=2,

    random_state=42

)
model.fit(
    X_train,
    y_train
)
y_pred = model.predict(X_test)

accuracy = accuracy_score(
    y_test,
    y_pred
)

print("\nModel Accuracy:")
print(
    f"{accuracy * 100:.2f}%"
)

print("\nClassification Report:")
print(
    classification_report(
        y_test,
        y_pred,
        zero_division=0
    )
)
joblib.dump(
    model,
    "loan_model.pkl"
)

print(
    "\nModel saved as loan_model.pkl"
)