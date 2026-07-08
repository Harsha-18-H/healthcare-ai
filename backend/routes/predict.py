# from fastapi import APIRouter
# import joblib
# import numpy as np
# import pandas as pd
# import shap
# from groq import Groq
# from pydantic import BaseModel
# from typing import List
# import os

# router = APIRouter()

# # ── Load all models ──────────────────────────────────────
# BASE = os.path.join(os.path.dirname(__file__), '..', 'models')

# lr_model        = joblib.load(f'{BASE}/lr_model.pkl')
# xgb_model       = joblib.load(f'{BASE}/xgb_model.pkl')
# nb_model        = joblib.load(f'{BASE}/nb_model.pkl')
# scaler          = joblib.load(f'{BASE}/scaler.pkl')
# imputer         = joblib.load(f'{BASE}/imputer.pkl')
# le              = joblib.load(f'{BASE}/label_encoder.pkl')
# feature_columns = joblib.load(f'{BASE}/feature_columns.pkl')
# weights         = joblib.load(f'{BASE}/ensemble_weights.pkl')

# # SHAP explainer
# explainer = shap.LinearExplainer(lr_model,
#     np.zeros((1, len(feature_columns))))

# # Groq client
# client = Groq(xxxxxxxxxxxxxxxxxxx")

# # ── Request schema ────────────────────────────────────────
# class PredictRequest(BaseModel):
#     symptoms    : List[str]
#     age         : int
#     gender      : int
#     bmi         : float
#     smoker      : int
#     alcohol_use : int

# # ── Personalization logic ─────────────────────────────────
# def get_personalization(disease, age, gender, bmi, smoker, alcohol_use, confidence):

#     risks   = []
#     advice  = []
#     urgency = "routine"
#     disease = disease.lower()

#     # Age rules
#     if age <= 1:
#         risks.append("🚨 Infant — High risk of rapid dehydration and respiratory distress")
#         advice.append("Seek immediate pediatric review; home care is not recommended for infants with worsening symptoms")
#         urgency = "immediate"
#     elif age < 12:
#         risks.append("⚠️ Pediatric patient — specific dosing and specialized care required")
#         advice.append("Consult a pediatrician. Do not give adult medications (especially Aspirin) to children.")
#         urgency = "soon"
#     elif 12 <= age <= 18:
#         advice.append("Ensure the patient's weight is considered for medication dosing")
#     elif age >= 65:
#         risks.append("⚠️ Geriatric patient — high risk of atypical symptoms and drug interactions")
#         advice.append("Monitor for confusion or falls, which can be signs of infection in seniors")
#         advice.append("Review current chronic medications (polypharmacy) before starting new treatment")
#         urgency = "soon"

#     if age > 80:
#         risks.append("❗ Very elderly — extremely high risk of secondary complications like pneumonia")
#         urgency = "urgent"

#     # BMI rules
#     if bmi > 30:
#         risks.append("⚠️ High BMI — may slow recovery and affect immunity")
#         advice.append("Stay hydrated and maintain light activity if possible")
#     elif bmi < 18.5:
#         risks.append("⚠️ Low BMI — nutritional deficiency may affect recovery")
#         advice.append("Ensure adequate nutrition during recovery")

#     # Smoker rules
#     if smoker == 1:
#         risks.append("⚠️ Smoker — higher risk for respiratory complications")
#         advice.append("Avoid smoking completely during illness")
#         if any(word in disease for word in
#                ['lung', 'bronch', 'pneumo', 'respiratory', 'asthma', 'cough']):
#             advice.append("Pulmonologist consultation strongly recommended")
#             urgency = "urgent"

#     # Alcohol rules
#     if alcohol_use == 1:
#         risks.append("⚠️ Alcohol use — may interact with medications")
#         advice.append("Avoid alcohol completely during treatment")
#         if any(word in disease for word in
#                ['liver', 'hepat', 'gastro', 'stomach']):
#             advice.append("Gastroenterologist consultation recommended")
#             urgency = "soon"

#     # Gender rules
#     if gender == 1:
#         if any(word in disease for word in
#                ['uti', 'urinary', 'bladder', 'kidney']):
#             risks.append("⚠️ Female patients have higher UTI recurrence risk")
#             advice.append("Gynecologist consultation may be beneficial")

#     # Disease specific rules
#     if any(word in disease for word in
#            ['cardiac', 'heart', 'coronary', 'angina']):
#         urgency = "urgent"
#         advice.append("🚨 Seek emergency care immediately if chest pain worsens")

#     if any(word in disease for word in
#            ['meningit', 'stroke', 'seizure']):
#         urgency = "urgent"
#         advice.append("🚨 This condition requires immediate emergency care")

#     # Confidence rules
#     if confidence < 60:
#         advice.append("📋 Low confidence prediction — in-person diagnosis strongly recommended")
#         if urgency == "routine":
#             urgency = "soon"

#     # Recovery estimate
#     recovery = (
#         "Recovery time varies depending on individual health and treatment. "
#         "While mild cases may improve within a few days to two weeks, "
#         "recovery may take longer in high-risk individuals such as "
#         "older adults or those with underlying conditions."
#     )

#     # Urgency label
#     urgency_map = {
#         "routine"  : "🟢 Routine — Schedule a doctor visit within a few days",
#         "soon"     : "🟡 Recommended — Consult a doctor within 24–48 hours",
#         "urgent"   : "🔴 Urgent — Seek immediate medical attention!",
#         "immediate": "🚨 Emergency — Take the patient to emergency care NOW!"
#     }

#     return {
#         "risk_factors"        : risks if risks else ["✅ No major risk factors identified"],
#         "personalized_advice" : advice if advice else ["Follow standard treatment guidelines"],
#         "estimated_recovery"  : recovery,
#         "urgency"             : urgency_map[urgency]
#     }

# # ── Prediction endpoint ───────────────────────────────────
# @router.post("/predict")
# def predict(request: PredictRequest):

#     # Build feature vector
#     feature_vector = [0] * len(feature_columns)

#     for symptom in request.symptoms:
#         if symptom in feature_columns:
#             idx = feature_columns.index(symptom)
#             feature_vector[idx] = 1

#     # Add health profile
#     for col, val in [('age', request.age), ('gender', request.gender),
#                      ('bmi', request.bmi), ('smoker', request.smoker),
#                      ('alcohol_use', request.alcohol_use)]:
#         if col in feature_columns:
#             idx = feature_columns.index(col)
#             feature_vector[idx] = val

#     # Scale and impute
#     X = np.array(feature_vector).reshape(1, -1)
#     X = scaler.transform(X)
#     X = imputer.transform(X)

#     # Ensemble prediction
#     lr_proba  = lr_model.predict_proba(X)
#     xgb_proba = xgb_model.predict_proba(X)
#     nb_proba  = nb_model.predict_proba(X)

#     avg_proba = (weights['lr']  * lr_proba +
#                  weights['xgb'] * xgb_proba +
#                  weights['nb']  * nb_proba)

#     # ── squeeze() fix — cleaner and more robust ───────────
#     prob         = avg_proba.squeeze()
#     top3_indices = np.argsort(prob)[::-1][:3]
#     top3 = [
#         {
#             "disease"   : le.inverse_transform([idx])[0],
#             "confidence": round(float(prob[idx]) * 100, 2)
#         }
#         for idx in top3_indices
#     ]

#     # SHAP explanation
#     shap_values = explainer.shap_values(X)
#     pred_index  = top3_indices[0]
#     shap_vals   = shap_values[0, :, pred_index]
#     shap_df     = pd.DataFrame({
#         'feature'   : feature_columns,
#         'shap_value': shap_vals
#     })
#     shap_df['abs'] = shap_df['shap_value'].abs()
#     shap_df        = shap_df.sort_values('abs', ascending=False).head(5)
#     shap_top5      = dict(zip(shap_df['feature'], shap_df['shap_value']))

#     # GenAI recommendation
#     prompt = f"""
# You are an expert clinical decision support AI assistant.
# Patient Profile:
# - Age: {request.age}
# - Gender: {'Female' if request.gender == 1 else 'Male'}
# - BMI: {request.bmi}
# - Smoker: {'Yes' if request.smoker == 1 else 'No'}
# - Alcohol Use: {'Yes' if request.alcohol_use == 1 else 'No'}

# Symptoms Reported: {', '.join(request.symptoms)}

# AI Ensemble Prediction (Top 3):
# 1. {top3[0]['disease']} — {top3[0]['confidence']}%
# 2. {top3[1]['disease']} — {top3[1]['confidence']}%
# 3. {top3[2]['disease']} — {top3[2]['confidence']}%

# SHAP Feature Contributions for Primary Prediction ({top3[0]['disease']}):
# {chr(10).join([f"- {s}: {'positively supports' if v > 0 else 'works against'} this diagnosis (score: {round(v,2)})" for s,v in shap_top5.items()])}

# Note on negative contributions: If a symptom shows a negative SHAP
# contribution, it does NOT mean that symptom is unrelated to the disease.
# It means that compared to other stronger symptoms present, this symptom
# has a relatively lower influence on this specific prediction. For example,
# if fatigue shows negative contribution for flu, it means other symptoms
# like chills and sore throat dominated the prediction — not that fatigue
# is irrelevant to flu. Always interpret contributions relatively, not
# in isolation.

# Please provide a structured clinical response with these exact sections:

# 1. PRIMARY ASSESSMENT
# Explain {top3[0]['disease']} briefly and why the reported symptoms suggest
# this condition. Reference specific symptoms from the SHAP analysis.
# Use this exact opening style: "The patient may be consistent with
# {top3[0]['disease']} based on the observed symptom pattern."
# Never say "possibly consistent" — always say "may be consistent with
# X based on the observed symptom pattern."
# Interpret confidence score: if below 60%, explicitly state moderate
# uncertainty exists. Never overclaim — never use "likely experiencing".
# Always end PRIMARY ASSESSMENT with this exact line:
# "This interpretation is based on model-driven symptom analysis and
# should be validated through clinical evaluation."

# 2. DIFFERENTIAL DIAGNOSIS INSIGHT
# Compare ALL 3 predicted conditions using this format:
# - {top3[0]['disease']} is more associated with [specific symptoms from list]
# - {top3[1]['disease']} typically presents with [different symptom pattern]
# - {top3[2]['disease']} is characterized by [distinguishing features]
# Explain why {top3[0]['disease']} is the primary prediction despite similarities.
# Use the reported symptoms as evidence — not generic descriptions.

# 3. RECOMMENDED NEXT STEPS
# Give specific actionable steps based on the patient's symptoms and profile.
# Reference actual reported symptoms — not generic advice.

# 4. PERSONALIZED HOME CARE
# Give home care tips directly linked to reported symptoms.
# Format: "Given your [specific symptom], [specific action] will help [specific reason]"
# Never mention specific temperature values like 103.5°F — instead say
# "high fever" or "elevated temperature".

# 5. WARNING SIGNS
# List specific warning signs for this condition.
# Include profile-specific warnings based on age, BMI, smoking status.

# IMPORTANT RULES:
# - Never say "the patient is likely experiencing X" with confidence below 60%
#   Instead say: "The patient may be experiencing symptoms consistent with X,
#   which appears as the most probable condition among the predicted options."
# - Never say "doesn't exclude X" — instead say
#   "does not strongly contradict the X diagnosis"
# - ONLY mention pneumonia if it appears in the top 3 predictions above.
#   Do NOT mention pneumonia if it is not in the top 3 predictions.
#   If pneumonia IS in top 3: "While some overlapping symptoms may exist,
#   pneumonia typically presents with more severe respiratory involvement
#   and should be clinically evaluated if suspected."
# - Never say pneumonia "may also be present in flu" — they are
#   separate conditions with overlapping symptoms only
# - Always end response with these two lines:
#   Line 1: "Given the moderate confidence level and overlapping symptoms
#   across conditions, clinical confirmation through a healthcare
#   professional is strongly recommended."
#   Line 2: "This is AI assistance only — consult a qualified medical
#   professional for accurate diagnosis and treatment."
# - Never suggest antibiotics or any specific medication directly —
#   instead say "if the diagnosis is confirmed, a healthcare professional
#   may consider appropriate treatment options based on clinical evaluation"
# - Never say "flu presents without sore throat" — instead say "flu often
#   presents with systemic symptoms such as chills, fever, and body aches,
#   and may also include sore throat, although throat symptoms are usually
#   less dominant compared to strep throat"
# - Never claim "absence of lymphadenopathy" — instead say "lymphadenitis
#   typically involves swelling of lymph nodes, and while some symptoms
#   overlap, additional clinical examination would be required to confirm
#   its presence"
# - Never mention specific temperature numbers — use "persistent high fever
#   or worsening symptoms should be evaluated by a healthcare professional"
# - If confidence < 60%, add inside PRIMARY ASSESSMENT:
#   "The confidence level of {top3[0]['confidence']}% indicates moderate
#   uncertainty — other conditions such as {top3[1]['disease']} and
#   {top3[2]['disease']} should also be carefully considered by a
#   qualified physician."
# - If confidence >= 60%, add: "The confidence level of
#   {top3[0]['confidence']}% indicates reasonable certainty, though
#   professional confirmation is advised."
# - Never mention specific recovery days or numbers
# - Recovery should always be: "Recovery time varies depending on individual
#   health and treatment. While mild cases may improve within a few days
#   to two weeks, recovery may take longer in high-risk individuals."
# - Keep response under 350 words
# - Never say "including high fever" unless user explicitly mentioned
#   "high fever" — instead always say "including fever and systemic symptoms"
# - Be clinical but friendly in tone
# """

#     response = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[
#             {"role": "system", "content": "You are an expert clinical decision support AI assistant."},
#             {"role": "user",   "content": prompt}
#         ],
#         max_tokens=600
#     )
#     recommendation = response.choices[0].message.content

#     # Personalization
#     personalization = get_personalization(
#         disease     = top3[0]['disease'],
#         age         = request.age,
#         gender      = request.gender,
#         bmi         = request.bmi,
#         smoker      = request.smoker,
#         alcohol_use = request.alcohol_use,
#         confidence  = top3[0]['confidence']
#     )

#     return {
#         "top3_predictions" : top3,
#         "shap_explanation" : shap_top5,
#         "recommendation"   : recommendation,
#         "active_symptoms"  : request.symptoms,
#         "personalization"  : personalization
#     }

# @router.get("/symptoms")
# def get_symptoms():
#     symptom_cols = [c for c in feature_columns if c not in
#                     ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']]
#     return {"symptoms": sorted(symptom_cols)}

from fastapi import APIRouter
import joblib
import numpy as np
import pandas as pd
import shap
from groq import Groq
from pydantic import BaseModel
from typing import List
import os
from dotenv import load_dotenv

load_dotenv()

router = APIRouter()

# ── Load all models ──────────────────────────────────────
BASE = os.path.join(os.path.dirname(__file__), '..', 'models')

lr_model        = joblib.load(f'{BASE}/lr_model.pkl')
xgb_model       = joblib.load(f'{BASE}/xgb_model.pkl')
nb_model        = joblib.load(f'{BASE}/nb_model.pkl')
scaler          = joblib.load(f'{BASE}/scaler.pkl')
imputer         = joblib.load(f'{BASE}/imputer.pkl')
le              = joblib.load(f'{BASE}/label_encoder.pkl')
feature_columns = joblib.load(f'{BASE}/feature_columns.pkl')
weights         = joblib.load(f'{BASE}/ensemble_weights.pkl')

# SHAP explainer
explainer = shap.LinearExplainer(lr_model,
    np.zeros((1, len(feature_columns))))

# Groq client
# Groq client
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found. Please set it in your .env file.")

client = Groq(api_key=GROQ_API_KEY)
# ── Request schema ────────────────────────────────────────
class PredictRequest(BaseModel):
    symptoms    : List[str]
    age         : int
    gender      : int
    bmi         : float
    smoker      : int
    alcohol_use : int

# ── Personalization logic ─────────────────────────────────
def get_personalization(disease, age, gender, bmi, smoker, alcohol_use, confidence):

    risks   = []
    advice  = []
    urgency = "routine"
    disease = disease.lower()

    # Age rules
    if age <= 1:
        risks.append("🚨 Infant — High risk of rapid dehydration and respiratory distress")
        advice.append("Seek immediate pediatric review; home care is not recommended for infants with worsening symptoms")
        urgency = "immediate"
    elif age < 12:
        risks.append("⚠️ Pediatric patient — specific dosing and specialized care required")
        advice.append("Consult a pediatrician. Do not give adult medications (especially Aspirin) to children.")
        urgency = "soon"
    elif 12 <= age <= 18:
        advice.append("Ensure the patient's weight is considered for medication dosing")
    elif age >= 65:
        risks.append("⚠️ Geriatric patient — high risk of atypical symptoms and drug interactions")
        advice.append("Monitor for confusion or falls, which can be signs of infection in seniors")
        advice.append("Review current chronic medications (polypharmacy) before starting new treatment")
        urgency = "soon"

    if age > 80:
        risks.append("❗ Very elderly — extremely high risk of secondary complications like pneumonia")
        urgency = "urgent"

    # BMI rules
    if bmi > 30:
        risks.append("⚠️ High BMI — may slow recovery and affect immunity")
        advice.append("Stay hydrated and maintain light activity if possible")
    elif bmi < 18.5:
        risks.append("⚠️ Low BMI — nutritional deficiency may affect recovery")
        advice.append("Ensure adequate nutrition during recovery")

    # Smoker rules
    if smoker == 1:
        risks.append("⚠️ Smoker — higher risk for respiratory complications")
        advice.append("Avoid smoking completely during illness")
        if any(word in disease for word in
               ['lung', 'bronch', 'pneumo', 'respiratory', 'asthma', 'cough']):
            advice.append("Pulmonologist consultation strongly recommended")
            urgency = "urgent"

    # Alcohol rules
    if alcohol_use == 1:
        risks.append("⚠️ Alcohol use — may interact with medications")
        advice.append("Avoid alcohol completely during treatment")
        if any(word in disease for word in
               ['liver', 'hepat', 'gastro', 'stomach']):
            advice.append("Gastroenterologist consultation recommended")
            urgency = "soon"

    # Gender rules
    if gender == 1:
        if any(word in disease for word in
               ['uti', 'urinary', 'bladder', 'kidney']):
            risks.append("⚠️ Female patients have higher UTI recurrence risk")
            advice.append("Gynecologist consultation may be beneficial")

    # Disease specific rules
    if any(word in disease for word in
           ['cardiac', 'heart', 'coronary', 'angina']):
        urgency = "urgent"
        advice.append("🚨 Seek emergency care immediately if chest pain worsens")

    if any(word in disease for word in
           ['meningit', 'stroke', 'seizure']):
        urgency = "urgent"
        advice.append("🚨 This condition requires immediate emergency care")

    # Confidence rules
    if confidence < 60:
        advice.append("📋 Low confidence prediction — in-person diagnosis strongly recommended")
        if urgency == "routine":
            urgency = "soon"

    # Recovery estimate
    recovery = (
        "Recovery time varies depending on individual health and treatment. "
        "While mild cases may improve within a few days to two weeks, "
        "recovery may take longer in high-risk individuals such as "
        "older adults or those with underlying conditions."
    )

    # Urgency label
    urgency_map = {
        "routine"  : "🟢 Routine — Schedule a doctor visit within a few days",
        "soon"     : "🟡 Recommended — Consult a doctor within 24–48 hours",
        "urgent"   : "🔴 Urgent — Seek immediate medical attention!",
        "immediate": "🚨 Emergency — Take the patient to emergency care NOW!"
    }

    return {
        "risk_factors"        : risks if risks else ["✅ No major risk factors identified"],
        "personalized_advice" : advice if advice else ["Follow standard treatment guidelines"],
        "estimated_recovery"  : recovery,
        "urgency"             : urgency_map[urgency]
    }

# ── Prediction endpoint ───────────────────────────────────
@router.post("/predict")
def predict(request: PredictRequest):

    # Build feature vector
    feature_vector = [0] * len(feature_columns)

    for symptom in request.symptoms:
        if symptom in feature_columns:
            idx = feature_columns.index(symptom)
            feature_vector[idx] = 1

    # Add health profile
    for col, val in [('age', request.age), ('gender', request.gender),
                     ('bmi', request.bmi), ('smoker', request.smoker),
                     ('alcohol_use', request.alcohol_use)]:
        if col in feature_columns:
            idx = feature_columns.index(col)
            feature_vector[idx] = val

    # Scale and impute
    X = np.array(feature_vector).reshape(1, -1)
    X = scaler.transform(X)
    X = imputer.transform(X)

    # Ensemble prediction
    lr_proba  = lr_model.predict_proba(X)
    xgb_proba = xgb_model.predict_proba(X)
    nb_proba  = nb_model.predict_proba(X)

    avg_proba = (weights['lr']  * lr_proba +
                 weights['xgb'] * xgb_proba +
                 weights['nb']  * nb_proba)

    # squeeze() fix
    prob         = avg_proba.squeeze()
    top3_indices = np.argsort(prob)[::-1][:3]
    top3 = [
        {
            "disease"   : le.inverse_transform([idx])[0],
            "confidence": round(float(prob[idx]) * 100, 2)
        }
        for idx in top3_indices
    ]

    # SHAP explanation
    shap_values = explainer.shap_values(X)
    pred_index  = top3_indices[0]
    shap_vals   = shap_values[0, :, pred_index]
    shap_df     = pd.DataFrame({
        'feature'   : feature_columns,
        'shap_value': shap_vals
    })
    shap_df['abs'] = shap_df['shap_value'].abs()
    shap_df        = shap_df.sort_values('abs', ascending=False).head(5)
    shap_top5      = dict(zip(shap_df['feature'], shap_df['shap_value']))

    # ── Retrieve medical report context directly from ChromaDB ──
    report_context = ""
    try:
        from routes.report import collection, embedder
        if collection.count() > 0:
            query           = f"{top3[0]['disease']} symptoms blood pressure lab values treatment"
            query_embedding = embedder.encode([query]).tolist()
            results         = collection.query(
                query_embeddings = query_embedding,
                n_results        = min(3, collection.count())
            )
            if results['documents'] and results['documents'][0]:
                report_context = '\n'.join(results['documents'][0])
                print(f"RAG context retrieved: {len(report_context)} chars")
    except Exception as e:
        print(f"RAG error: {e}")
# added chunk retrival debug logs to show exactly what was retrieved from ChromaDB for the RAG context. This will help identify if the correct information is being pulled in for the GenAI recommendation.
    try:
            from routes.report import collection, embedder
            if collection.count() > 0:
                query           = f"{top3[0]['disease']} symptoms blood pressure lab values treatment"
                query_embedding = embedder.encode([query]).tolist()
                results         = collection.query(
                    query_embeddings = query_embedding,
                    n_results        = min(3, collection.count())
                )
                if results['documents'] and results['documents'][0]:
                    report_context = '\n'.join(results['documents'][0])

                    # ── Debug: show exactly what was retrieved ──
                    print("\n" + "="*60)
                    print("RAG RETRIEVAL DEBUG")
                    print("="*60)
                    print(f"Query: {query}")
                    print(f"Total chunks in ChromaDB: {collection.count()}")
                    print(f"Retrieved {len(results['documents'][0])} chunks:")
                    for i, chunk in enumerate(results['documents'][0]):
                        print(f"\nChunk {i+1}:")
                        print(chunk[:200])
                    print("="*60 + "\n")

    except Exception as e:
        print(f"RAG error: {e}")

    # GenAI recommendation
    prompt = f"""
You are an expert clinical decision support AI assistant.

Patient Profile:
- Age: {request.age}
- Gender: {'Female' if request.gender == 1 else 'Male'}
- BMI: {request.bmi}
- Smoker: {'Yes' if request.smoker == 1 else 'No'}
- Alcohol Use: {'Yes' if request.alcohol_use == 1 else 'No'}

{f'''PATIENT MEDICAL REPORT CONTEXT (retrieved from uploaded report):
---
{report_context[:800]}
---
IMPORTANT: You MUST reference the above medical report values in your
recommendation. For example:
- If BP values are elevated (like 168/98), explicitly mention this
- If lab values are abnormal, incorporate them into your assessment
- Connect report findings to the predicted condition
- Never recommend ICU admission, hospital admission, or specific 
  medical procedures directly. Instead say: "Given the findings in 
  the medical report, urgent clinical evaluation is strongly recommended."
- Never suggest specific medications like diuretics directly — 
  instead say "a healthcare professional may consider appropriate 
  interventions based on the report findings"
''' if report_context else '(No medical report uploaded — base recommendation only)'}

Symptoms Reported: {', '.join(request.symptoms)}

AI Ensemble Prediction (Top 3):
1. {top3[0]['disease']} — {top3[0]['confidence']}%
2. {top3[1]['disease']} — {top3[1]['confidence']}%
3. {top3[2]['disease']} — {top3[2]['confidence']}%

SHAP Feature Contributions for Primary Prediction ({top3[0]['disease']}):
{chr(10).join([f"- {s}: {'positively supports' if v > 0 else 'works against'} this diagnosis (score: {round(v,2)})" for s,v in shap_top5.items()])}

Note on negative contributions: If a symptom shows a negative SHAP
contribution, it does NOT mean that symptom is unrelated to the disease.
It means that compared to other stronger symptoms present, this symptom
has a relatively lower influence on this specific prediction. Always
interpret contributions relatively, not in isolation.

Please provide a structured clinical response with these exact sections:

1. PRIMARY ASSESSMENT
Explain {top3[0]['disease']} briefly and why the reported symptoms suggest
this condition. Reference specific symptoms from the SHAP analysis.
If medical report context is available, reference specific values from it.
Use this exact opening style: "The patient may be consistent with
{top3[0]['disease']} based on the observed symptom pattern."
Interpret confidence score: if below 60%, explicitly state moderate
uncertainty exists. Never overclaim — never use "likely experiencing".
Always end PRIMARY ASSESSMENT with this exact line:
"This interpretation is based on model-driven symptom analysis and
should be validated through clinical evaluation."

2. DIFFERENTIAL DIAGNOSIS INSIGHT
Compare ALL 3 predicted conditions using this format:
- {top3[0]['disease']} is more associated with [specific symptoms from list]
- {top3[1]['disease']} typically presents with [different symptom pattern]
- {top3[2]['disease']} is characterized by [distinguishing features]
Explain why {top3[0]['disease']} is the primary prediction despite similarities.
Use the reported symptoms as evidence — not generic descriptions.

3. RECOMMENDED NEXT STEPS
Give specific actionable steps based on the patient's symptoms and profile.
If medical report shows abnormal values, include specific follow-up for those.
Reference actual reported symptoms — not generic advice.

4. PERSONALIZED HOME CARE
Give home care tips directly linked to reported symptoms.
Format: "Given your [specific symptom], [specific action] will help [specific reason]"
Never mention specific temperature values — instead say "high fever" or "elevated temperature".

5. WARNING SIGNS
List specific warning signs for this condition.
Include profile-specific warnings based on age, BMI, smoking status.
If medical report shows abnormal values, include relevant warnings.

IMPORTANT RULES:
- Never say "the patient is likely experiencing X" with confidence below 60%
  Instead say: "The patient may be experiencing symptoms consistent with X,
  which appears as the most probable condition among the predicted options."
- Never say "doesn't exclude X" — instead say
  "does not strongly contradict the X diagnosis"
- ONLY mention pneumonia if it appears in the top 3 predictions above.
  Do NOT mention pneumonia if it is not in the top 3 predictions.
  If pneumonia IS in top 3: "While some overlapping symptoms may exist,
  pneumonia typically presents with more severe respiratory involvement
  and should be clinically evaluated if suspected."
- Always end response with these two lines:
  Line 1: "Given the moderate confidence level and overlapping symptoms
  across conditions, clinical confirmation through a healthcare
  professional is strongly recommended."
  Line 2: "This is AI assistance only — consult a qualified medical
  professional for accurate diagnosis and treatment."
- Never suggest antibiotics or any specific medication directly —
  instead say "if the diagnosis is confirmed, a healthcare professional
  may consider appropriate treatment options based on clinical evaluation"
- Never mention specific temperature numbers
- If confidence < 60%, add inside PRIMARY ASSESSMENT:
  "The confidence level of {top3[0]['confidence']}% indicates moderate
  uncertainty — other conditions such as {top3[1]['disease']} and
  {top3[2]['disease']} should also be carefully considered by a
  qualified physician."
- If confidence >= 60%, add: "The confidence level of
  {top3[0]['confidence']}% indicates reasonable certainty, though
  professional confirmation is advised."
- Never mention specific recovery days or numbers
- Keep response under 400 words
- Be clinical but friendly in tone
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are an expert clinical decision support AI assistant. When medical report context is provided, you MUST reference specific values from it in your response."},
            {"role": "user",   "content": prompt}
        ],
        max_tokens=600
    )
    recommendation = response.choices[0].message.content

    # Personalization
    personalization = get_personalization(
        disease     = top3[0]['disease'],
        age         = request.age,
        gender      = request.gender,
        bmi         = request.bmi,
        smoker      = request.smoker,
        alcohol_use = request.alcohol_use,
        confidence  = top3[0]['confidence']
    )

    return {
        "top3_predictions" : top3,
        "shap_explanation" : shap_top5,
        "recommendation"   : recommendation,
        "active_symptoms"  : request.symptoms,
        "personalization"  : personalization,
        "rag_used"         : bool(report_context)
    }

@router.get("/symptoms")
def get_symptoms():
    symptom_cols = [c for c in feature_columns if c not in
                    ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']]
    return {"symptoms": sorted(symptom_cols)}