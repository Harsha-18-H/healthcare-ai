from fastapi import APIRouter
from pydantic import BaseModel
from typing import List
import pandas as pd
import os

router = APIRouter()

FEEDBACK_PATH = os.path.join(
    os.path.dirname(__file__), '..', '..',
    'data', 'feedback', 'feedback_data.csv'
)

class FeedbackRequest(BaseModel):
    symptoms       : List[str]
    age            : int
    gender         : int
    bmi            : float
    smoker         : int
    alcohol_use    : int
    predicted      : str
    actual_disease : str
    was_correct    : bool

@router.post("/feedback")
def save_feedback(request: FeedbackRequest):

    feedback = {
        'symptoms'      : str(request.symptoms),
        'age'           : request.age,
        'gender'        : request.gender,
        'bmi'           : request.bmi,
        'smoker'        : request.smoker,
        'alcohol_use'   : request.alcohol_use,
        'predicted'     : request.predicted,
        'actual_disease': request.actual_disease,
        'was_correct'   : request.was_correct
    }

    df_new = pd.DataFrame([feedback])

    if os.path.exists(FEEDBACK_PATH):
        try:
            df_existing = pd.read_csv(FEEDBACK_PATH)
            df_combined = pd.concat([df_existing, df_new], ignore_index=True)
        except:
            df_combined = df_new
    else:
        df_combined = df_new

    os.makedirs(os.path.dirname(FEEDBACK_PATH), exist_ok=True)
    df_combined.to_csv(FEEDBACK_PATH, index=False)

    # ── Strategy 1: Direct online learning trigger ────────
    online_status  = "skipped"
    online_message = "Prediction was correct — no update needed"

    if not request.was_correct and request.actual_disease:
        try:
            from routes.continuous_learning import online_update
            from routes.continuous_learning import OnlineUpdateRequest

            ol_request = OnlineUpdateRequest(
                symptoms       = request.symptoms,
                age            = request.age,
                gender         = request.gender,
                bmi            = request.bmi,
                smoker         = request.smoker,
                alcohol_use    = request.alcohol_use,
                actual_disease = request.actual_disease
            )
            result         = online_update(ol_request)
            online_status  = result.get('status', 'error')
            online_message = result.get('message', '')
            print(f"✅ Strategy 1 triggered: {request.actual_disease}")

        except Exception as e:
            online_status  = "error"
            online_message = str(e)
            print(f"❌ Strategy 1 error: {e}")

    return {
        "message"          : "Feedback saved successfully!",
        "total_feedback"   : len(df_combined),
        "online_learning"  : online_status,
        "online_learning_msg": online_message
    }

@router.get("/feedback/count")
def get_feedback_count():
    if os.path.exists(FEEDBACK_PATH):
        try:
            df = pd.read_csv(FEEDBACK_PATH)
            return {"total_feedback": len(df)}
        except:
            return {"total_feedback": 0}
    return {"total_feedback": 0}