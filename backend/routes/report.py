from fastapi import APIRouter, UploadFile, File
from pydantic import BaseModel
import fitz  # pymupdf
import chromadb
import os
import re
from sentence_transformers import SentenceTransformer
import joblib

router  = APIRouter()

# ── Initialize ChromaDB (local vector store) ──────────────
chroma_client = chromadb.Client()
collection    = chroma_client.get_or_create_collection(
    name="medical_reports"
)

# ── Load embedding model ──────────────────────────────────
embedder = SentenceTransformer('all-MiniLM-L6-v2')

# ── Extract text from PDF ─────────────────────────────────
def extract_pdf_text(pdf_bytes: bytes) -> str:
    doc  = fitz.open(stream=pdf_bytes, filetype="pdf")
    text = ""
    for page in doc:
        text += page.get_text()
    return text.strip()

# ── Extract key medical values from text ──────────────────
def extract_medical_values(text: str) -> dict:
    values = {}

    patterns = {
        'blood_sugar'  : r'(?:blood sugar|glucose|fasting glucose)[:\s]+(\d+\.?\d*)',
        'hemoglobin'   : r'(?:hemoglobin|hb|hgb)[:\s]+(\d+\.?\d*)',
        'wbc'          : r'(?:wbc|white blood cell|white blood count)[:\s]+(\d+\.?\d*)',
        'rbc'          : r'(?:rbc|red blood cell)[:\s]+(\d+\.?\d*)',
        'bp_systolic'  : r'(?:bp|blood pressure)[:\s]+(\d+)/\d+',
        'bp_diastolic' : r'(?:bp|blood pressure)[:\s]+\d+/(\d+)',
        'cholesterol'  : r'(?:cholesterol|total cholesterol)[:\s]+(\d+\.?\d*)',
        'creatinine'   : r'(?:creatinine)[:\s]+(\d+\.?\d*)',
        'platelets'    : r'(?:platelets|platelet count)[:\s]+(\d+\.?\d*)',
        'crp'          : r'(?:crp|c-reactive protein)[:\s]+(\d+\.?\d*)',
    }

    text_lower = text.lower()
    for key, pattern in patterns.items():
        match = re.search(pattern, text_lower)
        if match:
            values[key] = float(match.group(1))

    return values

# ── Flag abnormal values ──────────────────────────────────
def flag_abnormal_values(values: dict) -> list:
    flags = []

    normal_ranges = {
        'blood_sugar' : (70,  100,  'mg/dL', 'Blood Sugar'),
        'hemoglobin'  : (12,  17,   'g/dL',  'Hemoglobin'),
        'wbc'         : (4000,11000,'cells/μL','WBC Count'),
        'bp_systolic' : (90,  120,  'mmHg',  'Systolic BP'),
        'bp_diastolic': (60,  80,   'mmHg',  'Diastolic BP'),
        'cholesterol' : (0,   200,  'mg/dL', 'Cholesterol'),
        'creatinine'  : (0.6, 1.2,  'mg/dL', 'Creatinine'),
        'platelets'   : (150000,400000,'cells/μL','Platelets'),
        'crp'         : (0,   10,   'mg/L',  'CRP'),
    }

    for key, value in values.items():
        if key in normal_ranges:
            low, high, unit, name = normal_ranges[key]
            if value < low:
                flags.append(f"⚠️ {name}: {value} {unit} — BELOW normal range ({low}-{high})")
            elif value > high:
                flags.append(f"⚠️ {name}: {value} {unit} — ABOVE normal range ({low}-{high})")
            else:
                flags.append(f"✅ {name}: {value} {unit} — within normal range")

    return flags

# ── Store report in ChromaDB ──────────────────────────────
def store_report(text: str, report_id: str):
    # Split text into chunks
    chunks = [text[i:i+500] for i in range(0, len(text), 500)]
    
    embeddings = embedder.encode(chunks).tolist()
    
    collection.add(
        documents  = chunks,
        embeddings = embeddings,
        ids        = [f"{report_id}_chunk_{i}" for i in range(len(chunks))]
    )

# ── Retrieve relevant context ─────────────────────────────
def retrieve_context(query: str, n_results: int = 3) -> str:
    query_embedding = embedder.encode([query]).tolist()
    
    results = collection.query(
        query_embeddings = query_embedding,
        n_results        = min(n_results, collection.count())
    )
    
    if results['documents']:
        return '\n'.join(results['documents'][0])
    return ""

# ── Upload endpoint ───────────────────────────────────────
@router.post("/upload-report")
async def upload_report(file: UploadFile = File(...)):

    # Read PDF bytes
    pdf_bytes = await file.read()

    # Extract text
    text = extract_pdf_text(pdf_bytes)

    if not text.strip():
        return {
            "status" : "error",
            "message": "Could not extract text from PDF. Please ensure it is not a scanned image."
        }

    # Extract medical values
    values = extract_medical_values(text)

    # Flag abnormal values
    flags = flag_abnormal_values(values)

    # Store in ChromaDB
    report_id = f"report_{file.filename}"
    store_report(text, report_id)

    return {
        "status"          : "success",
        "filename"        : file.filename,
        "extracted_values": values,
        "abnormal_flags"  : flags,
        "text_preview"    : text[:300] + "..." if len(text) > 300 else text,
        "report_id"       : report_id
    }

# ── Retrieve context for prediction ──────────────────────
class RetrieveRequest(BaseModel):
    query     : str
    n_results : int = 3

@router.post("/retrieve-report-context")
def retrieve_report_context(request: RetrieveRequest):
    if collection.count() == 0:
        return {"context": "", "has_report": False}

    context = retrieve_context(request.query, request.n_results)
    return {
        "context"   : context,
        "has_report": True
    }

@router.get("/report-status")
def report_status():
    count = collection.count()
    return {
        "has_report"  : count > 0,
        "chunk_count" : count
    }

@router.delete("/clear-report")
def clear_report():
    global collection
    chroma_client.delete_collection("medical_reports")
    collection = chroma_client.get_or_create_collection("medical_reports")
    return {"status": "cleared"}