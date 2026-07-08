from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class PersonalizeRequest(BaseModel):
    disease     : str
    age         : int
    gender      : int
    bmi         : float
    smoker      : int
    alcohol_use : int
    confidence  : float

@router.post("/personalize")
def personalize(request: PersonalizeRequest):

    risks      = []
    advice     = []
    urgency    = "routine"  # routine, soon, urgent

    disease = request.disease.lower()

    # ── Age based rules ──────────────────────────────────
    if request.age < 12:
        risks.append("⚠️ Child patient — pediatric consultation recommended")
        advice.append("Consult a pediatrician rather than a general physician")
        urgency = "soon"

    elif request.age > 60:
        risks.append("⚠️ Senior patient — higher risk of complications")
        advice.append("Monitor symptoms closely — seniors may deteriorate faster")
        advice.append("Ensure someone is available to assist at home")
        urgency = "soon"

    # ── BMI based rules ───────────────────────────────────
    if request.bmi > 30:
        risks.append("⚠️ High BMI — may slow recovery and affect immunity")
        advice.append("Stay hydrated and maintain light activity if possible")

    elif request.bmi < 18.5:
        risks.append("⚠️ Low BMI — nutritional deficiency may affect recovery")
        advice.append("Ensure adequate nutrition during recovery")

    # ── Smoker based rules ────────────────────────────────
    if request.smoker == 1:
        risks.append("⚠️ Smoker — higher risk for respiratory complications")
        advice.append("Avoid smoking completely during illness")
        if any(word in disease for word in
               ['lung', 'bronch', 'pneumo', 'respiratory', 'asthma', 'cough']):
            advice.append("Pulmonologist consultation strongly recommended")
            urgency = "urgent"

    # ── Alcohol based rules ───────────────────────────────
    if request.alcohol_use == 1:
        risks.append("⚠️ Alcohol use — may interact with medications")
        advice.append("Avoid alcohol completely during treatment")
        if any(word in disease for word in
               ['liver', 'hepat', 'gastro', 'stomach']):
            advice.append("Gastroenterologist consultation recommended")
            urgency = "soon"

    # ── Gender based rules ────────────────────────────────
    if request.gender == 1:  # female
        if any(word in disease for word in
               ['uti', 'urinary', 'bladder', 'kidney']):
            risks.append("⚠️ Female patients have higher UTI recurrence risk")
            advice.append("Gynecologist consultation may be beneficial")

    # ── Disease specific rules ────────────────────────────
    if any(word in disease for word in
           ['cardiac', 'heart', 'coronary', 'angina']):
        urgency = "urgent"
        advice.append("🚨 Seek emergency care immediately if chest pain worsens")

    if any(word in disease for word in
           ['meningit', 'stroke', 'seizure']):
        urgency = "urgent"
        advice.append("🚨 This condition requires immediate emergency care")

    # ── Confidence based rules ────────────────────────────
    if request.confidence < 60:
        advice.append("📋 Low confidence prediction — "
                      "in-person diagnosis strongly recommended")

    # ── Recovery estimate ─────────────────────────────────
    base_days = 7
    if request.age > 60    : base_days += 5
    if request.bmi > 30    : base_days += 3
    if request.smoker == 1 : base_days += 4
    recovery = f"{base_days}–{base_days + 5} days (estimated)"

    # ── Urgency label ─────────────────────────────────────
    urgency_map = {
        "routine": "🟢 Routine — Schedule a doctor visit within a few days",
        "soon"   : "🟡 Soon — Visit a doctor within 24 hours",
        "urgent" : "🔴 Urgent — Seek immediate medical attention!"
    }

    return {
        "risk_factors"    : risks if risks else ["✅ No major risk factors identified"],
        "personalized_advice" : advice if advice else ["Follow standard treatment guidelines"],
        "estimated_recovery"  : recovery,
        "urgency"             : urgency_map[urgency]
    }