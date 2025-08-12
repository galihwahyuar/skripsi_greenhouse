# train_model.py
from database import load_sensor_data
from preprocessing import handle_missing_values, remove_outliers
from model import build_model, split_data
from evaluation import evaluate_model
from visualization import plot_interval_summary
import pandas as pd

df = load_sensor_data(sensor_id=2)
df.dropna(subset=['created_at'], inplace=True)
df = handle_missing_values(df)
df = remove_outliers(df, ['soil_temperature', 'soil_humidity', 'soil_conductivity'])

X = df[['soil_temperature', 'soil_humidity']]
y = df['watering_label']

X_train, X_test, y_train, y_test = split_data(X, y)
model = build_model()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

evaluate_model(model, X_test, y_test, X, y, y_pred)

df['predicted'] = model.predict(X)

plot_interval_summary(interval_summary)

def train_model(df, plant_name):
    df['label'] = df['conductivity'].apply(lambda x: 1 if x < 400 else 0)

    X = df[['temperature', 'humidity', 'conductivity']]
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    pipe = Pipeline([
        ('imputer', SimpleImputer(strategy='mean')),
        ('scaler', StandardScaler()),
        ('clf', RandomForestClassifier(n_estimators=100, max_depth=10, class_weight='balanced'))
    ])

    pipe.fit(X_train, y_train)
    print(f"[{plant_name}] Accuracy: ", pipe.score(X_test, y_test))
    print(classification_report(y_test, pipe.predict(X_test)))

    joblib.dump(pipe, f"model_{plant_name}.pkl")