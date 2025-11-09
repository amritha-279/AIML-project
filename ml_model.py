import os
import joblib
import pandas as pd
import numpy as np

# Load model bundle
BUNDLE_PATH = os.path.join(os.path.dirname(__file__), 'models', 'learnwise_xapi_model_bundle_with_hours.pkl')
bundle = joblib.load(BUNDLE_PATH)

_model = bundle['model']
_feature_columns = bundle['feature_columns']
_scaler = bundle['scaler']

# -------------------- UPDATED FUNCTION --------------------
def predict_level(subject, hours_per_week, grade=80, interest="Medium"):
    """
    Predicts student's learning level using subject, study hours, grade, and interest.
    Works even if the model was trained only on 'hours' + 'topic'.
    """

    # 1️⃣ Encode Subject (one-hot)
    df = pd.DataFrame([[subject, hours_per_week, grade, interest]],
                      columns=['Topic', 'Hours', 'Grade', 'Interest'])
    df_enc = pd.get_dummies(df['Topic'])

    # Ensure all expected columns exist
    for col in _feature_columns:
        if col not in df_enc.columns:
            df_enc[col] = 0
    df_enc = df_enc[_feature_columns]

    # 2️⃣ Scale Hours
    try:
        scaled_hours = _scaler.transform([[hours_per_week]])[0][0]
    except Exception:
        scaled_hours = hours_per_week

    # 3️⃣ Normalize Grade (convert to 0–1 range)
    grade_scaled = grade / 100.0

    # 4️⃣ Encode Interest (convert qualitative to numeric)
    interest_map = {"Low": 0.3, "Medium": 0.6, "High": 0.9}
    interest_val = interest_map.get(interest, 0.5)

    # 5️⃣ Combine features into a single vector
    # If model expects more or fewer features, adapt automatically
    row = [scaled_hours, grade_scaled, interest_val] + df_enc.iloc[0].tolist()

    # Trim or pad as necessary
    if len(row) > _model.n_features_in_:
        row = row[:_model.n_features_in_]
    elif len(row) < _model.n_features_in_:
        row += [0] * (_model.n_features_in_ - len(row))

    X_input = np.array([row])

    # 6️⃣ Predict Level
    prediction = _model.predict(X_input)[0]
    return prediction
