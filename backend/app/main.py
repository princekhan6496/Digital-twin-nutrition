from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.api import auth, patients, recommendations, digital_twin, diet, logs, foods, predictions, simulations, analytics, admin

app = FastAPI(
    title="AI-Driven Digital Twin for Personalized Clinical Nutrition",
    description="Research and decision-support prototype. Diet plans are generated within doctor-defined "
                "constraints and are not a substitute for professional medical advice.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins.split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(recommendations.router)
app.include_router(digital_twin.router)
app.include_router(diet.router)
app.include_router(logs.router)
app.include_router(foods.router)
app.include_router(predictions.router)
app.include_router(simulations.router)
app.include_router(analytics.router)
app.include_router(admin.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}
