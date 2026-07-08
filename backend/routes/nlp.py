# from fastapi import APIRouter
# from pydantic import BaseModel
# import joblib
# import os
# import json
# from groq import Groq

# router = APIRouter()

# # Load feature columns
# BASE = os.path.join(os.path.dirname(__file__), '..', 'models')
# feature_columns = joblib.load(f'{BASE}/feature_columns.pkl')

# # Get symptom list
# SYMPTOMS = [c for c in feature_columns if c not in
#             ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']]

# # Groq client
# client = Groq(api_key="xxxxxxxxxxxxxxxxxxxxxxxxx")

# class NLPRequest(BaseModel):
#     text: str

# @router.post("/extract-symptoms")
# def extract_symptoms(request: NLPRequest):

#     prompt = f"""
# You are an expert medical symptom extractor.

# Your task is to read the patient's description and map what they say 
# to the EXACT symptom names from the provided list.

# MAPPING RULES:
# - "feeling cold / shivering / chills" → "chills"
# - "body aching / whole body hurts / aching all over" → "ache all over"  
# - "drained / exhausted / tired / no energy" → "fatigue"
# - "throat hurts / pain when swallowing" → "sore throat"
# - "high temperature / feeling hot" → "fever"
# - "glands swollen / lymph nodes" → "neck swelling"
# - "can't sleep / restless" → "insomnia"
# - "feeling dizzy / room spinning" → "dizziness"
# - "throwing up / threw up" → "vomiting"
# - "feel like throwing up / queasy" → "nausea"
# - "head is pounding / head hurts" → "headache"
# - "hard to breathe / short of breath" → "shortness of breath"
# - "chest hurts / chest discomfort" → "sharp chest pain"

# AVAILABLE SYMPTOMS LIST:
# {', '.join(SYMPTOMS)}

# PATIENT DESCRIPTION:
# "{request.text}"

# INSTRUCTIONS:
# 1. Read every sentence carefully
# 2. Use the mapping rules above as guidance
# 3. Map ALL described feelings to closest symptom in the list
# 4. Only return symptoms that exist in the available list
# 5. Return ONLY a valid JSON array — no explanation, no extra text
# 6. Example: ["fever", "chills", "ache all over", "fatigue"]
# """

#     response = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[
#             {"role": "system", "content": "You are a medical symptom extractor. Always respond with only a valid JSON array."},
#             {"role": "user", "content": prompt}
#         ],
#         max_tokens=200
#     )

#     raw = response.choices[0].message.content.strip()

#     # Parse JSON response
#     try:
#         if '```' in raw:
#             raw = raw.split('```')[1].replace('json', '').strip()
#         extracted = json.loads(raw)
#         valid = [s for s in extracted if s in SYMPTOMS]
#     except:
#         valid = []

#     return {
#         "extracted_symptoms": valid,
#         "count"             : len(valid),
#         "original_text"     : request.text
#     }

# @router.post("/debug-nlp")
# def debug_nlp(request: NLPRequest):

#     prompt = f"""
# You are an expert medical symptom extractor.

# AVAILABLE SYMPTOMS LIST:
# {', '.join(SYMPTOMS)}

# PATIENT DESCRIPTION:
# "{request.text}"

# Return ONLY a valid JSON array of matched symptoms from the list.
# """

#     response = client.chat.completions.create(
#         model="llama-3.1-8b-instant",
#         messages=[
#             {"role": "system", "content": "You are a medical symptom extractor. Always respond with only a valid JSON array."},
#             {"role": "user", "content": prompt}
#         ],
#         max_tokens=200
#     )

#     raw = response.choices[0].message.content.strip()

#     return {
#         "raw_response"        : raw,
#         "symptoms_list_sample": SYMPTOMS[:10]
#     }

from fastapi import APIRouter
from pydantic import BaseModel
import joblib
import os
import json
from groq import Groq
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

# Load feature columns
BASE = os.path.join(os.path.dirname(__file__), '..', 'models')
feature_columns = joblib.load(f'{BASE}/feature_columns.pkl')

# Get symptom list
SYMPTOMS = [c for c in feature_columns if c not in
            ['age', 'gender', 'bmi', 'smoker', 'alcohol_use']]

# ── Stage 1: TF-IDF Setup ────────────────────────────────

# Manual mappings for common symptoms (high quality descriptions)
MANUAL_CORPUS = {
    "fever"                      : "fever high temperature hot feeling feverish warm body chills temperature",
    "cough"                      : "cough coughing dry cough wet cough persistent cough throat cough",
    "headache"                   : "headache head pain head hurts head pounding migraine head ache throbbing",
    "vomiting"                   : "vomiting threw up throwing up vomit puking getting sick",
    "nausea"                     : "nausea nauseous queasy feel like vomiting sick stomach upset",
    "fatigue"                    : "fatigue tired exhausted drained no energy weakness lethargy sleepy",
    "dizziness"                  : "dizziness dizzy lightheaded vertigo spinning room spinning balance",
    "shortness of breath"        : "shortness of breath breathing difficulty hard to breathe breathless gasping",
    "sharp chest pain"           : "chest pain chest hurts chest tightness chest discomfort pressure chest",
    "back pain"                  : "back pain backache lower back pain upper back pain spine pain",
    "abdominal pain"             : "abdominal pain stomach pain belly pain stomach ache cramps gut pain",
    "diarrhea"                   : "diarrhea loose stools watery stool frequent bowel running stomach",
    "skin rash"                  : "skin rash redness itching skin irritation spots lesion bumps",
    "joint pain"                 : "joint pain arthritis swollen joints stiff joints knee pain",
    "muscle pain"                : "muscle pain muscle ache myalgia body ache sore muscles stiff",
    "sore throat"                : "sore throat throat pain throat hurts swallowing pain scratchy throat",
    "runny nose"                 : "runny nose nasal discharge rhinorrhea nose running dripping nose",
    "nasal congestion"           : "nasal congestion blocked nose stuffy nose congested sinus blocked",
    "loss of appetite"           : "loss of appetite not hungry no appetite not eating food aversion",
    "weight loss"                : "weight loss losing weight unintentional weight loss getting thinner",
    "sweating"                   : "sweating night sweats excessive sweating perspiration drenching sweats",
    "chills"                     : "chills shivering feeling cold shaky cold despite warm rigor trembling",
    "anxiety"                    : "anxiety anxious nervous panic worry stress fearful restless",
    "depression"                 : "depression depressed sad hopeless low mood feeling down empty",
    "insomnia"                   : "insomnia cannot sleep sleepless restless sleep problems waking up",
    "blurred vision"             : "blurred vision vision problems cannot see clearly foggy vision dim",
    "ear pain"                   : "ear pain earache ear hurts ear infection painful ear",
    "neck pain"                  : "neck pain stiff neck neck stiffness neck hurts cervical pain",
    "ache all over"              : "ache all over body aches whole body hurting general pain everywhere",
    "constipation"               : "constipation cannot poop hard stool difficulty bowel movement straining",
    "swollen lymph nodes"        : "swollen lymph nodes swollen glands neck swelling lumps",
    "chest tightness"            : "chest tightness tight chest pressure chest squeezing chest",
    "palpitations"               : "palpitations heart racing heart pounding fast heartbeat irregular",
    "frequent urination"         : "frequent urination urinating often peeing a lot urge to urinate",
    "painful urination"          : "painful urination burning urination pain when peeing dysuria",
    "blood in urine"             : "blood in urine red urine pink urine hematuria",
    "blood in stool"             : "blood in stool red stool bloody stool rectal bleeding",
    "jaundice"                   : "jaundice yellow skin yellow eyes yellowing skin liver",
    "swelling"                   : "swelling swollen puffy edema fluid retention bloated",
    "numbness"                   : "numbness tingling pins and needles numb feeling no sensation",
    "weakness"                   : "weakness weak limbs cannot lift arms legs heavy paralysis",
    "memory loss"                : "memory loss forgetfulness cannot remember confusion brain fog",
    "difficulty swallowing"      : "difficulty swallowing swallowing pain dysphagia food stuck",
    "hoarseness"                 : "hoarseness hoarse voice lost voice raspy voice voice change",
    "eye pain"                   : "eye pain eyes hurt red eyes irritated eyes sore eyes",
    "sensitivity to light"       : "sensitivity to light light hurts eyes photophobia bright light",
    "hair loss"                  : "hair loss losing hair baldness thinning hair alopecia",
    "dry mouth"                  : "dry mouth no saliva thirsty parched mouth xerostomia",
    "excessive thirst"           : "excessive thirst very thirsty drinking a lot polydipsia",
    "excessive hunger"           : "excessive hunger always hungry polyphagia eating a lot",
    "cold hands and feet"        : "cold hands feet cold extremities poor circulation freezing hands",
    "hot flashes"                : "hot flashes sudden heat flush sweating menopause",
    "irregular heartbeat"        : "irregular heartbeat arrhythmia heart skipping beats palpitation",
    "low blood pressure"         : "low blood pressure dizzy standing fainting hypotension",
    "high blood pressure"        : "high blood pressure hypertension headache pressure elevated bp",
}

def auto_generate_corpus(symptoms: list, manual: dict) -> tuple:
    """
    Auto-generates TF-IDF corpus for ALL symptoms.
    Uses manual descriptions where available,
    auto-generates for the rest.
    """
    corpus_texts  = []
    corpus_labels = []

    for symptom in symptoms:
        if symptom in manual:
            # Use high-quality manual description
            corpus_texts.append(manual[symptom])
        else:
            # Auto-generate from symptom name
            # "ache all over" → "ache all over ache all over aching"
            words      = symptom.split()
            variations = symptom + ' ' + ' '.join(words) + ' ' + symptom.replace(' ', '_')
            corpus_texts.append(variations)

        corpus_labels.append(symptom)

    return corpus_texts, corpus_labels

# Build corpus for ALL symptoms
corpus_texts, corpus_labels = auto_generate_corpus(SYMPTOMS, MANUAL_CORPUS)

print(f"TF-IDF corpus built: {len(corpus_labels)} symptoms covered")

# Build TF-IDF vectorizer
tfidf_vectorizer = TfidfVectorizer(
    ngram_range = (1, 3),   # unigrams, bigrams and trigrams
    stop_words  = 'english',
    min_df      = 1
)
tfidf_matrix = tfidf_vectorizer.fit_transform(corpus_texts)

print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")

def stage1_tfidf_extract(text: str, threshold: float = 0.20) -> list:
    user_vec = tfidf_vectorizer.transform([text.lower()])
    scores   = cosine_similarity(user_vec, tfidf_matrix)[0]

    matched = [
        (corpus_labels[i], float(scores[i]))
        for i in range(len(scores))
        if scores[i] > threshold
        and corpus_labels[i] in SYMPTOMS  # ← validate against dataset
    ]
    matched.sort(key=lambda x: x[1], reverse=True)
    return [symptom for symptom, score in matched]

# ── Stage 2: LLaMA Setup ─────────────────────────────────
# Groq client
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found. Please set it in your .env file.")

client = Groq(api_key=GROQ_API_KEY)

def stage2_llama_extract(text: str, already_found: list) -> list:
    """
    Stage 2: LLaMA based symptom extraction
    Smart, context-aware, understands conversational text
    Good for: indirect, metaphorical, conversational descriptions
    Fills gaps that TF-IDF missed
    """
    already_str = ', '.join(already_found) if already_found else 'none'

    prompt = f"""
You are an expert medical symptom extractor.

Stage 1 (TF-IDF) already found: [{already_str}]
Find ADDITIONAL symptoms Stage 1 missed — focus on indirect descriptions.

MAPPING RULES:
- "feeling cold / shivering / chills" → "chills"
- "body aching / whole body hurts / aching all over" → "ache all over"
- "drained / exhausted / tired / no energy" → "fatigue"
- "throat hurts / pain when swallowing" → "sore throat"
- "high temperature / feeling hot" → "fever"
- "glands swollen / lymph nodes" → "swollen lymph nodes"
- "can't sleep / restless" → "insomnia"
- "feeling dizzy / room spinning" → "dizziness"
- "throwing up / threw up" → "vomiting"
- "feel like throwing up / queasy" → "nausea"
- "head is pounding / head hurts" → "headache"
- "hard to breathe / short of breath" → "shortness of breath"
- "chest hurts / chest discomfort" → "sharp chest pain"
- "heart racing / heart pounding" → "palpitations"
- "cannot pee / burning pee" → "painful urination"
- "yellow skin / yellow eyes" → "jaundice"
- "pins and needles / numb" → "numbness"

AVAILABLE SYMPTOMS:
{', '.join(SYMPTOMS)}

PATIENT DESCRIPTION:
"{text}"

INSTRUCTIONS:
1. Find symptoms NOT already in: [{already_str}]
2. Map ALL additional described feelings to closest symptom in list
3. Return ONLY valid JSON array
4. If nothing additional found return: []
"""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "You are a medical symptom extractor. Always respond with only a valid JSON array."},
            {"role": "user",   "content": prompt}
        ],
        max_tokens=200
    )

    raw = response.choices[0].message.content.strip()

    try:
        if '```' in raw:
            raw = raw.split('```')[1].replace('json', '').strip()
        extracted = json.loads(raw)
        valid     = [
            s for s in extracted
            if s in SYMPTOMS and s not in already_found
        ]
    except:
        valid = []

    return valid

# ── Request schema ────────────────────────────────────────
class NLPRequest(BaseModel):
    text: str

# ── Main endpoint — Two stage extraction ─────────────────
@router.post("/extract-symptoms")
def extract_symptoms(request: NLPRequest):

    text = request.text.strip()

    # Stage 1 — TF-IDF (fast baseline)
    stage1_results = stage1_tfidf_extract(text)
    print(f"Stage 1 (TF-IDF) found: {stage1_results}")

    # Stage 2 — LLaMA (smart upgrade)
    stage2_results = stage2_llama_extract(text, stage1_results)
    print(f"Stage 2 (LLaMA) added: {stage2_results}")

    # Combine — remove duplicates preserve order
    combined = list(dict.fromkeys(stage1_results + stage2_results))
    print(f"Final combined: {combined}")

    return {
        "extracted_symptoms" : combined,
        "stage1_tfidf"       : stage1_results,
        "stage2_llama"       : stage2_results,
        "count"              : len(combined),
        "original_text"      : request.text
    }

# ── Debug endpoint ────────────────────────────────────────
@router.post("/debug-nlp")
def debug_nlp(request: NLPRequest):

    text   = request.text.strip()
    stage1 = stage1_tfidf_extract(text)
    stage2 = stage2_llama_extract(text, stage1)

    return {
        "stage1_tfidf"        : stage1,
        "stage2_llama"        : stage2,
        "combined"            : list(dict.fromkeys(stage1 + stage2)),
        "corpus_size"         : len(corpus_labels),
        "manual_entries"      : len(MANUAL_CORPUS),
        "auto_generated"      : len(corpus_labels) - len(MANUAL_CORPUS),
        "symptoms_list_sample": SYMPTOMS[:10]
    }

# ── Stage comparison endpoint ─────────────────────────────
@router.post("/compare-stages")
def compare_stages(request: NLPRequest):
    """
    Shows comparison between Stage 1 and Stage 2
    Useful for demo and research validation
    """
    text   = request.text.strip()
    stage1 = stage1_tfidf_extract(text)
    stage2 = stage2_llama_extract(text, stage1)
    combined = list(dict.fromkeys(stage1 + stage2))

    return {
        "input_text"    : text,
        "stage1_tfidf"  : {
            "method"    : "TF-IDF Vectorization + Cosine Similarity",
            "found"     : stage1,
            "count"     : len(stage1),
            "strength"  : "Fast, offline, works for direct mentions",
            "weakness"  : "Misses indirect or conversational descriptions"
        },
        "stage2_llama"  : {
            "method"    : "LLM-based extraction (LLaMA via Groq API)",
            "added"     : stage2,
            "count"     : len(stage2),
            "strength"  : "Understands context, metaphors, conversational text",
            "weakness"  : "Slower, needs internet, has rate limits"
        },
        "combined"      : {
            "symptoms"   : combined,
            "count"      : len(combined),
            "improvement": f"Stage 2 added {len(stage2)} symptoms Stage 1 missed"
        }
    }