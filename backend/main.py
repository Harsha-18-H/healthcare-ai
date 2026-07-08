# from fastapi import FastAPI
# from fastapi.middleware.cors import CORSMiddleware
# from routes.predict import router as predict_router
# from routes.feedback import router as feedback_router
# from routes.nlp import router as nlp_router
# from routes.personalize import router as personalize_router
# from dotenv import load_dotenv

# load_dotenv()

# app = FastAPI(
#     title="Healthcare AI API",
#     description="Explainable Multimodal Continuous Learning Healthcare System",
#     version="1.0.0"
# )

# # Allow React frontend to connect
# app.add_middleware(
#     CORSMiddleware,
#     allow_origins=["*"],
#     allow_methods=["*"],
#     allow_headers=["*"]
# )

# # Routes
# app.include_router(predict_router, prefix="/api")
# app.include_router(feedback_router, prefix="/api")
# app.include_router(nlp_router, prefix="/api")
# app.include_router(personalize_router, prefix="/api")
# @app.get("/")
# def home():
#     return {"message": "Healthcare AI API is running!"}


from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.predict import router as predict_router
from routes.feedback import router as feedback_router
from routes.nlp import router as nlp_router
from routes.report import router as report_router
from routes.continuous_learning import router as cl_router


app = FastAPI(
    title="Healthcare AI API",
    description="Explainable Multimodal Continuous Learning Healthcare System",
    version="1.0.0"
)

# Allow React frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)

# Routes
app.include_router(predict_router, prefix="/api")
app.include_router(feedback_router, prefix="/api")
app.include_router(nlp_router,      prefix="/api")
app.include_router(report_router,   prefix="/api")
app.include_router(cl_router, prefix="/api")

@app.get("/")
def home():
    return {"message": "Healthcare AI API is running!"}
