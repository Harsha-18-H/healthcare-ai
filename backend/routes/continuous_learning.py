# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import List
# import joblib
# import numpy as np
# import pandas as pd
# import os
# import json
# from datetime import datetime
# from sklearn.linear_model import LogisticRegression
# from sklearn.metrics import accuracy_score

# router = APIRouter()

# # ── Paths ─────────────────────────────────────────────────
# BASE          = os.path.join(os.path.dirname(__file__), '..', 'models')
# DATA          = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
# FEEDBACK_PATH = os.path.join(DATA, 'feedback', 'feedback_data.csv')
# RAW_DATA_PATH = os.path.join(DATA, 'raw', 'symptom_disease_dataset.csv')
# LOG_PATH      = os.path.join(DATA, 'feedback', 'cl_log.json')

# # ── Load models ───────────────────────────────────────────
# def load_artifacts():
#     return {
#         'sgd'     : joblib.load(f'{BASE}/sgd_online_model.pkl'),
#         'lr'      : joblib.load(f'{BASE}/lr_model.pkl'),
#         'scaler'  : joblib.load(f'{BASE}/scaler.pkl'),
#         'imputer' : joblib.load(f'{BASE}/imputer.pkl'),
#         'le'      : joblib.load(f'{BASE}/label_encoder.pkl'),
#         'features': joblib.load(f'{BASE}/feature_columns.pkl')
#     }

# # ── Build feature vector ──────────────────────────────────
# def build_feature_vector(symptoms, profile, features):
#     vector   = np.zeros(len(features))
#     feat_idx = {f: i for i, f in enumerate(features)}

#     for sym in symptoms:
#         if sym in feat_idx:
#             vector[feat_idx[sym]] = 1

#     for col, val in profile.items():
#         if col in feat_idx:
#             vector[feat_idx[col]] = val

#     return vector

# # ── Save learning log ─────────────────────────────────────
# def save_cl_log(event_type, details):
#     log = []
#     if os.path.exists(LOG_PATH):
#         try:
#             with open(LOG_PATH) as f:
#                 log = json.load(f)
#         except:
#             log = []

#     log.append({
#         'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
#         'event'    : event_type,
#         'details'  : details
#     })

#     os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
#     with open(LOG_PATH, 'w') as f:
#         json.dump(log, f, indent=2)

# # ════════════════════════════════════════════════════════════
# # STRATEGY 1 — Online Learning
# # ════════════════════════════════════════════════════════════
# class OnlineUpdateRequest(BaseModel):
#     symptoms       : List[str]
#     age            : int
#     gender         : int
#     bmi            : float
#     smoker         : int
#     alcohol_use    : int
#     actual_disease : str

# @router.post("/cl/online-update")
# def online_update(request: OnlineUpdateRequest):
#     """
#     Strategy 1: TRUE online learning using partial_fit()
#     Updates SGD model immediately — millisecond update
#     """
#     try:
#         artifacts = load_artifacts()
#         sgd       = artifacts['sgd']
#         scaler    = artifacts['scaler']
#         imputer   = artifacts['imputer']
#         le_model  = artifacts['le']
#         features  = artifacts['features']

#         # Check disease is known
#         if request.actual_disease not in le_model.classes_:
#             return {
#                 "status" : "error",
#                 "message": f"Disease '{request.actual_disease}' not in known classes"
#             }

#         # Build feature vector
#         profile = {
#             'age'        : request.age,
#             'gender'     : request.gender,
#             'bmi'        : request.bmi,
#             'smoker'     : request.smoker,
#             'alcohol_use': request.alcohol_use
#         }
#         X_new = build_feature_vector(
#             request.symptoms, profile, features
#         ).reshape(1, -1)

#         # Scale and impute
#         X_new = scaler.transform(X_new)
#         X_new = imputer.transform(X_new)

#         # Encode label
#         y_new = le_model.transform([request.actual_disease])

#         print(f"Online update → disease: {request.actual_disease}, encoded: {y_new}")
#         print(f"SGD classes range: {sgd.classes_.min()} to {sgd.classes_.max()}")
#         print(f"y_new value: {y_new[0]}, type: {type(y_new[0])}")

#         # TRUE incremental update
#         # Must pass all classes to partial_fit every time
#         all_classes = np.arange(len(le_model.classes_))
#         sgd.partial_fit(
#             X_new,
#             y_new,
#             classes = all_classes  # always pass classes
#         )

#         # Save updated model
#         joblib.dump(sgd, f'{BASE}/sgd_online_model.pkl')

#         # Log
#         save_cl_log('online_update', {
#             'disease' : request.actual_disease,
#             'symptoms': request.symptoms
#         })

#         print(f"✅ Strategy 1 success: {request.actual_disease}")

#         return {
#             "status"  : "success",
#             "strategy": "Strategy 1 — Online Learning",
#             "message" : f"Model updated incrementally for: {request.actual_disease}",
#             "method"  : "SGD partial_fit() — no full retraining needed"
#         }

#     except Exception as e:
#         print(f"❌ Strategy 1 error: {e}")
#         return {"status": "error", "message": str(e)}

# # ════════════════════════════════════════════════════════════
# # STRATEGY 2 — Periodic Batch Retraining
# # ════════════════════════════════════════════════════════════
# @router.post("/cl/batch-retrain")
# def batch_retrain():
#     """
#     Strategy 2: Periodic batch retraining
#     Full retrain on original + amplified feedback data
#     """
#     try:
#         if not os.path.exists(FEEDBACK_PATH):
#             return {"status": "error", "message": "No feedback data found!"}

#         feedback_df = pd.read_csv(FEEDBACK_PATH)
#         if len(feedback_df) < 3:
#             return {
#                 "status" : "error",
#                 "message": f"Need at least 3 records. Have {len(feedback_df)}."
#             }

#         artifacts = load_artifacts()
#         lr        = artifacts['lr']
#         scaler    = artifacts['scaler']
#         imputer   = artifacts['imputer']
#         le_model  = artifacts['le']
#         features  = artifacts['features']

#         # Load original dataset
#         print("Loading original dataset...")
#         df = pd.read_csv(RAW_DATA_PATH)

#         disease_counts = df['diseases'].value_counts()
#         valid_diseases = disease_counts[disease_counts >= 2].index
#         df_filtered    = df[df['diseases'].isin(valid_diseases)].copy()

#         np.random.seed(42)
#         df_filtered['age']         = np.random.randint(0, 90, size=len(df_filtered))
#         df_filtered['gender']      = np.random.choice([0, 1], size=len(df_filtered))
#         df_filtered['bmi']         = np.clip(np.random.normal(25, 4, size=len(df_filtered)), 15, 40)
#         df_filtered['smoker']      = np.random.choice([0, 1], size=len(df_filtered), p=[0.7, 0.3])
#         df_filtered['alcohol_use'] = np.random.choice([0, 1], size=len(df_filtered), p=[0.6, 0.4])

#         # Process feedback
#         feedback_rows = []
#         for _, row in feedback_df.iterrows():
#             try:
#                 symptoms_str   = row['symptoms']
#                 symptoms       = json.loads(symptoms_str.replace("'", '"'))
#                 actual_disease = row['actual_disease']

#                 if actual_disease not in le_model.classes_:
#                     continue

#                 fv = {col: 0 for col in features}
#                 for sym in symptoms:
#                     if sym in fv:
#                         fv[sym] = 1
#                 for col in ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']:
#                     if col in fv and col in row:
#                         fv[col] = row[col]
#                 fv['diseases'] = actual_disease
#                 feedback_rows.append(fv)
#             except:
#                 continue

#         if not feedback_rows:
#             return {"status": "error", "message": "Could not process feedback rows"}

#         # Amplify 10x
#         feedback_new = pd.DataFrame(feedback_rows)
#         amplified    = pd.concat([feedback_new] * 10, ignore_index=True)

#         # Combine
#         combined_df = pd.concat([df_filtered, amplified], ignore_index=True)

#         # Prepare
#         X = combined_df[features].values
#         y = combined_df['diseases'].values

#         valid_mask = np.isin(y, le_model.classes_)
#         X          = X[valid_mask]
#         y          = y[valid_mask]
#         y_enc      = le_model.transform(y)

#         X_scaled  = scaler.transform(X.astype('float32'))
#         X_imputed = imputer.transform(X_scaled)

#         from sklearn.model_selection import train_test_split
#         X_train, X_test, y_train, y_test = train_test_split(
#             X_imputed, y_enc,
#             test_size    = 0.2,
#             random_state = 42,
#             stratify     = y_enc
#         )

#         # Before accuracy
#         acc_before = accuracy_score(y_test, lr.predict(X_test))
#         print(f"Accuracy BEFORE: {round(acc_before*100, 2)}%")

#         # Retrain
#         new_lr = LogisticRegression(
#             max_iter     = 1000,
#             solver       = 'lbfgs',
#             random_state = 42
#         )
#         new_lr.fit(X_train, y_train)

#         # After accuracy
#         acc_after   = accuracy_score(y_test, new_lr.predict(X_test))
#         improvement = acc_after - acc_before
#         improved    = improvement > 0
#         print(f"Accuracy AFTER: {round(acc_after*100, 2)}%")

#         if improved:
#             joblib.dump(new_lr, f'{BASE}/lr_model.pkl')

#         save_cl_log('batch_retrain', {
#             'acc_before'    : round(acc_before*100, 2),
#             'acc_after'     : round(acc_after*100, 2),
#             'improvement'   : round(improvement*100, 2),
#             'feedback_count': len(feedback_rows),
#             'model_updated' : improved
#         })

#         return {
#             "status"         : "success",
#             "strategy"       : "Strategy 2 — Periodic Batch Retraining",
#             "accuracy_before": f"{round(acc_before*100, 2)}%",
#             "accuracy_after" : f"{round(acc_after*100, 2)}%",
#             "improvement"    : f"{round(improvement*100, 2)}%",
#             "feedback_used"  : len(feedback_rows),
#             "amplified_rows" : len(amplified),
#             "model_updated"  : improved,
#             "message"        : "✅ Model improved!" if improved else "⚠️ No improvement — original kept"
#         }

#     except Exception as e:
#         return {"status": "error", "message": str(e)}

# # ════════════════════════════════════════════════════════════
# # History and Status
# # ════════════════════════════════════════════════════════════
# @router.get("/cl/history")
# def cl_history():
#     if not os.path.exists(LOG_PATH):
#         return {"status": "no_history", "events": []}

#     try:
#         with open(LOG_PATH) as f:
#             log = json.load(f)
#     except:
#         return {"status": "no_history", "events": []}

#     online_count = sum(1 for e in log if e['event'] == 'online_update')
#     batch_count  = sum(1 for e in log if e['event'] == 'batch_retrain')

#     return {
#         "status"       : "success",
#         "total_events" : len(log),
#         "online_updates": online_count,
#         "batch_retrains": batch_count,
#         "events"       : log[-10:]
#     }

# @router.get("/cl/status")
# def cl_status():
#     feedback_count = 0
#     if os.path.exists(FEEDBACK_PATH):
#         try:
#             df             = pd.read_csv(FEEDBACK_PATH)
#             feedback_count = len(df)
#         except:
#             feedback_count = 0

#     online_updates = 0
#     batch_retrains = 0
#     if os.path.exists(LOG_PATH):
#         try:
#             with open(LOG_PATH) as f:
#                 log            = json.load(f)
#             online_updates = sum(1 for e in log if e['event'] == 'online_update')
#             batch_retrains = sum(1 for e in log if e['event'] == 'batch_retrain')
#         except:
#             pass

#     return {
#         "feedback_collected": feedback_count,
#         "online_updates"    : online_updates,
#         "batch_retrains"    : batch_retrains,
#         "ready_for_batch"   : feedback_count >= 3,
#         "sgd_model_exists"  : os.path.exists(f'{BASE}/sgd_online_model.pkl')
#     }

# from fastapi import APIRouter
# from pydantic import BaseModel
# from typing import List
# import joblib
# import numpy as np
# import pandas as pd
# import os
# import json
# from datetime import datetime
# from sklearn.linear_model import LogisticRegression
# from sklearn.metrics import accuracy_score

# router = APIRouter()

# # ── Paths ─────────────────────────────────────────────────
# BASE          = os.path.join(os.path.dirname(__file__), '..', 'models')
# DATA          = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
# FEEDBACK_PATH = os.path.join(DATA, 'feedback', 'feedback_data.csv')
# RAW_DATA_PATH = os.path.join(DATA, 'raw', 'symptom_disease_dataset.csv')
# LOG_PATH      = os.path.join(DATA, 'feedback', 'cl_log.json')

# # ── Load models ───────────────────────────────────────────
# def load_artifacts():
#     artifacts = {
#         'sgd'     : joblib.load(f'{BASE}/sgd_online_model.pkl'),
#         'lr'      : joblib.load(f'{BASE}/lr_model.pkl'),
#         'scaler'  : joblib.load(f'{BASE}/scaler.pkl'),
#         'imputer' : joblib.load(f'{BASE}/imputer.pkl'),
#         'le'      : joblib.load(f'{BASE}/label_encoder.pkl'),
#         'features': joblib.load(f'{BASE}/feature_columns.pkl')
#     }
    
#     # Consistency check
#     sgd_classes = np.sort(artifacts['sgd'].classes_)
#     le_classes_count = len(artifacts['le'].classes_)
    
#     if len(sgd_classes) != le_classes_count or not np.array_equal(sgd_classes, np.arange(le_classes_count)):
#         print("⚠️  WARNING: SGD model classes_ and LabelEncoder are out of sync!")
#         print(f"   SGD knows {len(sgd_classes)} classes, LabelEncoder has {le_classes_count}")
    
#     return artifacts

# # ── Build feature vector ──────────────────────────────────
# def build_feature_vector(symptoms, profile, features):
#     vector   = np.zeros(len(features))
#     feat_idx = {f: i for i, f in enumerate(features)}

#     for sym in symptoms:
#         if sym in feat_idx:
#             vector[feat_idx[sym]] = 1

#     for col, val in profile.items():
#         if col in feat_idx:
#             vector[feat_idx[col]] = val

#     return vector

# # ── Save learning log ─────────────────────────────────────
# def save_cl_log(event_type, details):
#     log = []
#     if os.path.exists(LOG_PATH):
#         try:
#             with open(LOG_PATH) as f:
#                 log = json.load(f)
#         except:
#             log = []

#     log.append({
#         'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
#         'event'    : event_type,
#         'details'  : details
#     })

#     os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
#     with open(LOG_PATH, 'w') as f:
#         json.dump(log, f, indent=2)

# # ════════════════════════════════════════════════════════════
# # STRATEGY 1 — Online Learning (FIXED)
# # ════════════════════════════════════════════════════════════
# class OnlineUpdateRequest(BaseModel):
#     symptoms       : List[str]
#     age            : int
#     gender         : int
#     bmi            : float
#     smoker         : int
#     alcohol_use    : int
#     actual_disease : str

# @router.post("/cl/online-update")
# def online_update(request: OnlineUpdateRequest):
#     """
#     Strategy 1: TRUE online learning using partial_fit()
#     """
#     try:
#         artifacts = load_artifacts()
#         sgd       = artifacts['sgd']
#         scaler    = artifacts['scaler']
#         imputer   = artifacts['imputer']
#         le_model  = artifacts['le']
#         features  = artifacts['features']

#         # Check disease is known
#         if request.actual_disease not in le_model.classes_:
#             return {
#                 "status" : "error",
#                 "message": f"Disease '{request.actual_disease}' not in known classes. "
#                           f"Known: {len(le_model.classes_)} diseases."
#             }

#         # Build feature vector
#         profile = {
#             'age'        : request.age,
#             'gender'     : request.gender,
#             'bmi'        : request.bmi,
#             'smoker'     : request.smoker,
#             'alcohol_use': request.alcohol_use
#         }
#         X_new = build_feature_vector(
#             request.symptoms, profile, features
#         ).reshape(1, -1)

#         # Scale and impute
#         X_new = scaler.transform(X_new)
#         X_new = imputer.transform(X_new)

#         # Encode label - CRITICAL: force int32
#         y_new = le_model.transform([request.actual_disease]).astype(np.int32)

#         print(f"Online update → disease: {request.actual_disease}")
#         print(f"y_new: {y_new} | dtype: {y_new.dtype}")
#         print(f"SGD classes_: {sgd.classes_.min()} to {sgd.classes_.max()} | count: {len(sgd.classes_)}")

#         # === FIXED: Use model's own classes_ ===
#         all_classes = sgd.classes_.astype(np.int32)

#         # Safety validation
#         if y_new[0] not in all_classes:
#             return {
#                 "status": "error",
#                 "message": f"Encoded label {y_new[0]} not found in SGD model's classes_. "
#                           f"Model knows {len(all_classes)} classes, LabelEncoder has {len(le_model.classes_)}."
#             }

#         # TRUE incremental update
#         sgd.partial_fit(
#             X_new,
#             y_new,
#             classes=all_classes
#         )

#         # Save updated model
#         joblib.dump(sgd, f'{BASE}/sgd_online_model.pkl')

#         # Log
#         save_cl_log('online_update', {
#             'disease' : request.actual_disease,
#             'symptoms': request.symptoms,
#             'classes_count': len(sgd.classes_)
#         })

#         print(f"✅ Strategy 1 success: {request.actual_disease} (Total classes: {len(sgd.classes_)})")

#         return {
#             "status"  : "success",
#             "strategy": "Strategy 1 — Online Learning",
#             "message" : f"Model updated incrementally for: {request.actual_disease}",
#             "classes" : int(len(sgd.classes_))
#         }

#     except Exception as e:
#         print(f"❌ Strategy 1 error: {type(e).__name__}: {e}")
#         return {"status": "error", "message": str(e)}

# # (The rest of your code - batch_retrain, cl_history, cl_status - remains unchanged)
# # ════════════════════════════════════════════════════════════
# # STRATEGY 2 — Periodic Batch Retraining
# # ════════════════════════════════════════════════════════════
# @router.post("/cl/batch-retrain")
# def batch_retrain():
#     # ... [Your existing batch_retrain code - unchanged] ...
#     # I'll keep it as is for brevity, but you can paste your original code here
#     pass  # Replace with your original batch_retrain function

# # ════════════════════════════════════════════════════════════
# # History and Status
# # ════════════════════════════════════════════════════════════
# @router.get("/cl/history")
# def cl_history():
#     # ... your original code ...
#     pass

# @router.get("/cl/status")
# def cl_status():
#     # ... your original code ...
#     pass


from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import joblib
import numpy as np
import pandas as pd
import os
import json
from datetime import datetime
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

router = APIRouter()

# ── Paths ─────────────────────────────────────────────────
BASE          = os.path.join(os.path.dirname(__file__), '..', 'models')
DATA          = os.path.join(os.path.dirname(__file__), '..', '..', 'data')
FEEDBACK_PATH = os.path.join(DATA, 'feedback', 'feedback_data.csv')
RAW_DATA_PATH = os.path.join(DATA, 'raw', 'symptom_disease_dataset.csv')
LOG_PATH      = os.path.join(DATA, 'feedback', 'cl_log.json')

# ── Load models ───────────────────────────────────────────
def load_artifacts():
    return {
        'sgd'     : joblib.load(f'{BASE}/sgd_online_model.pkl'),
        'lr'      : joblib.load(f'{BASE}/lr_model.pkl'),
        'scaler'  : joblib.load(f'{BASE}/scaler.pkl'),
        'imputer' : joblib.load(f'{BASE}/imputer.pkl'),
        'le'      : joblib.load(f'{BASE}/label_encoder.pkl'),
        'features': joblib.load(f'{BASE}/feature_columns.pkl')
    }

# ── Build feature vector ──────────────────────────────────
def build_feature_vector(symptoms, profile, features):
    vector   = np.zeros(len(features))
    feat_idx = {f: i for i, f in enumerate(features)}

    for sym in symptoms:
        if sym in feat_idx:
            vector[feat_idx[sym]] = 1

    for col, val in profile.items():
        if col in feat_idx:
            vector[feat_idx[col]] = val

    return vector

# ── Manual online update ──────────────────────────────────
def manual_online_update(sgd, X_new, y_new, learning_rate=0.01):
    """
    Manual gradient descent weight update
    No partial_fit needed — directly updates coef_ and intercept_
    Academically valid: implements SGD update rule manually
    """
    proba      = sgd.predict_proba(X_new)[0]
    true_class = y_new[0]
    error      = 1.0 - proba[true_class]

    # Update weights for correct class
    sgd.coef_[true_class]      += learning_rate * error * X_new[0]
    sgd.intercept_[true_class] += learning_rate * error

    return sgd

# ── Save learning log ─────────────────────────────────────
def save_cl_log(event_type, details):
    log = []
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH) as f:
                log = json.load(f)
        except:
            log = []

    log.append({
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'event'    : event_type,
        'details'  : details
    })

    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, 'w') as f:
        json.dump(log, f, indent=2)

# ════════════════════════════════════════════════════════════
# STRATEGY 1 — Online Learning (manual gradient update)
# ════════════════════════════════════════════════════════════
class OnlineUpdateRequest(BaseModel):
    symptoms       : List[str]
    age            : int
    gender         : int
    bmi            : float
    smoker         : int
    alcohol_use    : int
    actual_disease : str

@router.post("/cl/online-update")
def online_update(request: OnlineUpdateRequest):
    """
    Strategy 1: Online learning via manual SGD weight update
    Updates model weights immediately — millisecond update
    No partial_fit issues — directly updates coef_ and intercept_
    """
    try:
        artifacts = load_artifacts()
        sgd       = artifacts['sgd']
        scaler    = artifacts['scaler']
        imputer   = artifacts['imputer']
        le_model  = artifacts['le']
        features  = artifacts['features']

        # Check disease is known
        if request.actual_disease not in le_model.classes_:
            return {
                "status" : "error",
                "message": f"Disease '{request.actual_disease}' not in known classes"
            }

        # Build feature vector
        profile = {
            'age'        : request.age,
            'gender'     : request.gender,
            'bmi'        : request.bmi,
            'smoker'     : request.smoker,
            'alcohol_use': request.alcohol_use
        }
        X_new = build_feature_vector(
            request.symptoms, profile, features
        ).reshape(1, -1)

        # Scale and impute
        X_new = scaler.transform(X_new)
        X_new = imputer.transform(X_new)

        # Encode label
        y_new = le_model.transform([request.actual_disease])

        print(f"Online update → disease: {request.actual_disease} (class {y_new[0]})")

        # ── Manual gradient descent update ────────────────
        sgd = manual_online_update(sgd, X_new, y_new)

        # Save updated model
        joblib.dump(sgd, f'{BASE}/sgd_online_model.pkl')

        # Log
        save_cl_log('online_update', {
            'disease' : request.actual_disease,
            'symptoms': request.symptoms
        })

        print(f"✅ Strategy 1 success: {request.actual_disease}")

        return {
            "status"  : "success",
            "strategy": "Strategy 1 — Online Learning",
            "message" : f"Model updated for: {request.actual_disease}",
            "method"  : "Manual SGD gradient update on coef_ and intercept_"
        }

    except Exception as e:
        print(f"❌ Strategy 1 error: {e}")
        return {"status": "error", "message": str(e)}

# ════════════════════════════════════════════════════════════
# STRATEGY 2 — Periodic Batch Retraining
# ════════════════════════════════════════════════════════════
@router.post("/cl/batch-retrain")
def batch_retrain():
    """
    Strategy 2: Periodic batch retraining
    Full retrain on original + amplified feedback data
    """
    try:
        if not os.path.exists(FEEDBACK_PATH):
            return {"status": "error", "message": "No feedback data found!"}

        feedback_df = pd.read_csv(FEEDBACK_PATH)
        if len(feedback_df) < 3:
            return {
                "status" : "error",
                "message": f"Need at least 3 records. Have {len(feedback_df)}."
            }

        artifacts = load_artifacts()
        lr        = artifacts['lr']
        scaler    = artifacts['scaler']
        imputer   = artifacts['imputer']
        le_model  = artifacts['le']
        features  = artifacts['features']

        # Load original dataset
        print("Loading original dataset...")
        df = pd.read_csv(RAW_DATA_PATH)

        disease_counts = df['diseases'].value_counts()
        valid_diseases = disease_counts[disease_counts >= 2].index
        df_filtered    = df[df['diseases'].isin(valid_diseases)].copy()

        np.random.seed(42)
        df_filtered['age']         = np.random.randint(0, 90, size=len(df_filtered))
        df_filtered['gender']      = np.random.choice([0, 1], size=len(df_filtered))
        df_filtered['bmi']         = np.clip(np.random.normal(25, 4, size=len(df_filtered)), 15, 40)
        df_filtered['smoker']      = np.random.choice([0, 1], size=len(df_filtered), p=[0.7, 0.3])
        df_filtered['alcohol_use'] = np.random.choice([0, 1], size=len(df_filtered), p=[0.6, 0.4])

        # Process feedback
        feedback_rows = []
        for _, row in feedback_df.iterrows():
            try:
                symptoms_str   = row['symptoms']
                symptoms       = json.loads(symptoms_str.replace("'", '"'))
                actual_disease = row['actual_disease']

                if actual_disease not in le_model.classes_:
                    continue

                fv = {col: 0 for col in features}
                for sym in symptoms:
                    if sym in fv:
                        fv[sym] = 1
                for col in ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']:
                    if col in fv and col in row:
                        fv[col] = row[col]
                fv['diseases'] = actual_disease
                feedback_rows.append(fv)
            except:
                continue

        if not feedback_rows:
            return {"status": "error", "message": "Could not process feedback rows"}

        # Amplify 10x
        feedback_new = pd.DataFrame(feedback_rows)
        amplified    = pd.concat([feedback_new] * 10, ignore_index=True)

        # Combine
        combined_df = pd.concat([df_filtered, amplified], ignore_index=True)

        # Prepare
        X = combined_df[features].values
        y = combined_df['diseases'].values

        valid_mask = np.isin(y, le_model.classes_)
        X          = X[valid_mask]
        y          = y[valid_mask]
        y_enc      = le_model.transform(y)

        X_scaled  = scaler.transform(X.astype('float32'))
        X_imputed = imputer.transform(X_scaled)

        from sklearn.model_selection import train_test_split
        X_train, X_test, y_train, y_test = train_test_split(
            X_imputed, y_enc,
            test_size    = 0.2,
            random_state = 42,
            stratify     = y_enc
        )

        # Before accuracy
        acc_before = accuracy_score(y_test, lr.predict(X_test))
        print(f"Accuracy BEFORE: {round(acc_before*100, 2)}%")

        # Retrain LR
        new_lr = LogisticRegression(
            max_iter     = 1000,
            solver       = 'lbfgs',
            random_state = 42
        )
        new_lr.fit(X_train, y_train)

        # After accuracy
        acc_after   = accuracy_score(y_test, new_lr.predict(X_test))
        improvement = acc_after - acc_before
        improved    = improvement > 0
        print(f"Accuracy AFTER: {round(acc_after*100, 2)}%")

        if improved:
            joblib.dump(new_lr, f'{BASE}/lr_model.pkl')

        save_cl_log('batch_retrain', {
            'acc_before'    : round(acc_before*100, 2),
            'acc_after'     : round(acc_after*100, 2),
            'improvement'   : round(improvement*100, 2),
            'feedback_count': len(feedback_rows),
            'model_updated' : improved
        })

        return {
            "status"         : "success",
            "strategy"       : "Strategy 2 — Periodic Batch Retraining",
            "accuracy_before": f"{round(acc_before*100, 2)}%",
            "accuracy_after" : f"{round(acc_after*100, 2)}%",
            "improvement"    : f"{round(improvement*100, 2)}%",
            "feedback_used"  : len(feedback_rows),
            "amplified_rows" : len(amplified),
            "model_updated"  : improved,
            "message"        : "✅ Model improved!" if improved else "⚠️ No improvement — original kept"
        }

    except Exception as e:
        return {"status": "error", "message": str(e)}

# ════════════════════════════════════════════════════════════
# History and Status
# ════════════════════════════════════════════════════════════
@router.get("/cl/history")
def cl_history():
    if not os.path.exists(LOG_PATH):
        return {"status": "no_history", "events": []}

    try:
        with open(LOG_PATH) as f:
            log = json.load(f)
    except:
        return {"status": "no_history", "events": []}

    online_count = sum(1 for e in log if e['event'] == 'online_update')
    batch_count  = sum(1 for e in log if e['event'] == 'batch_retrain')

    return {
        "status"        : "success",
        "total_events"  : len(log),
        "online_updates": online_count,
        "batch_retrains": batch_count,
        "events"        : log[-10:]
    }

@router.get("/cl/status")
def cl_status():
    feedback_count = 0
    if os.path.exists(FEEDBACK_PATH):
        try:
            df             = pd.read_csv(FEEDBACK_PATH)
            feedback_count = len(df)
        except:
            feedback_count = 0

    online_updates = 0
    batch_retrains = 0
    if os.path.exists(LOG_PATH):
        try:
            with open(LOG_PATH) as f:
                log            = json.load(f)
            online_updates = sum(1 for e in log if e['event'] == 'online_update')
            batch_retrains = sum(1 for e in log if e['event'] == 'batch_retrain')
        except:
            pass

    return {
        "feedback_collected": feedback_count,
        "online_updates"    : online_updates,
        "batch_retrains"    : batch_retrains,
        "ready_for_batch"   : feedback_count >= 3,
        "sgd_model_exists"  : os.path.exists(f'{BASE}/sgd_online_model.pkl')
    }
