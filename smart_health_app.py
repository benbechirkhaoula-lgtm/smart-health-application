
"""
╔══════════════════════════════════════════════════════════════════════════════╗
║           SMART HEALTH SYMPTOMS ASSISTANT - AI Healthcare App                ║
║                        Built with Python & Streamlit                         ║
╚══════════════════════════════════════════════════════════════════════════════╝

A professional AI-powered healthcare web application that:
  • Analyzes user symptoms using intelligent matching algorithms
  • Provides basic health recommendations and self-care advice
  • Suggests appropriate medical specialties for consultation
  • Displays emergency warnings for critical symptoms
  • Maintains symptom history for tracking
  • Includes full medical disclaimers

Author: Smart Health Assistant
Version: 2.0
"""

import streamlit as st
import json
import hashlib
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import List, Dict, Tuple, Optional
from collections import defaultdict
import re
import random

# ═══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION & PAGE SETUP
# ═══════════════════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Smart Health Symptoms Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for modern medical-themed interface
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    * { font-family: 'Inter', sans-serif; }
    .main { background: linear-gradient(135deg, #f0f7ff 0%, #e8f4f8 100%); }
    .app-header {
        background: linear-gradient(135deg, #0d7377 0%, #14a085 100%);
        padding: 2rem 2rem 1.5rem 2rem;
        border-radius: 0 0 30px 30px;
        margin: -6rem -4rem 2rem -4rem;
        box-shadow: 0 10px 40px rgba(13, 115, 119, 0.3);
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .app-header::before {
        content: "";
        position: absolute;
        top: -50%; right: -10%;
        width: 300px; height: 300px;
        background: rgba(255,255,255,0.05);
        border-radius: 50%;
    }
    .app-header h1 {
        color: white !important;
        font-size: 2.5rem !important;
        font-weight: 700 !important;
        margin-bottom: 0.5rem !important;
        text-shadow: 0 2px 10px rgba(0,0,0,0.1);
    }
    .app-header p {
        color: rgba(255,255,255,0.9) !important;
        font-size: 1.1rem !important;
        font-weight: 300;
    }
    .medical-card {
        background: white;
        border-radius: 20px;
        padding: 1.5rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.06);
        border: 1px solid rgba(13, 115, 119, 0.1);
        margin-bottom: 1.5rem;
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .medical-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(13, 115, 119, 0.12);
    }
    .emergency-banner {
        background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%);
        color: white;
        padding: 1.2rem 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(220, 38, 38, 0.3);
        animation: pulse-emergency 2s infinite;
        border-left: 5px solid #991b1b;
    }
    @keyframes pulse-emergency {
        0%, 100% { box-shadow: 0 4px 15px rgba(220, 38, 38, 0.3); }
        50% { box-shadow: 0 4px 25px rgba(220, 38, 38, 0.5); }
    }
    .emergency-banner h3 {
        color: white !important;
        margin: 0 0 0.5rem 0 !important;
        font-size: 1.3rem;
    }
    .urgent-banner {
        background: linear-gradient(135deg, #ea580c 0%, #f97316 100%);
        color: white;
        padding: 1rem 1.5rem;
        border-radius: 16px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(234, 88, 12, 0.25);
        border-left: 5px solid #9a3412;
    }
    .urgent-banner h3 {
        color: white !important;
        margin: 0 0 0.5rem 0 !important;
    }
    .recommendation-box {
        background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
        border: 1px solid #10b981;
        border-radius: 16px;
        padding: 1.2rem;
        margin: 0.8rem 0;
    }
    .recommendation-box h4 {
        color: #065f46 !important;
        margin: 0 0 0.5rem 0 !important;
        font-size: 1.1rem;
    }
    .recommendation-box p {
        color: #047857 !important;
        margin: 0;
        font-size: 0.95rem;
    }
    .specialty-badge {
        display: inline-block;
        background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
        color: #1e40af;
        padding: 0.5rem 1rem;
        border-radius: 50px;
        font-weight: 600;
        font-size: 0.9rem;
        margin: 0.3rem;
        border: 1px solid #93c5fd;
    }
    .disclaimer-box {
        background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
        border: 2px solid #f59e0b;
        border-radius: 16px;
        padding: 1.2rem;
        margin: 1.5rem 0;
    }
    .disclaimer-box h4 {
        color: #92400e !important;
        margin: 0 0 0.5rem 0 !important;
    }
    .disclaimer-box p {
        color: #78350f !important;
        font-size: 0.9rem;
        margin: 0;
    }
    .history-item {
        background: white;
        border-radius: 12px;
        padding: 1rem;
        margin: 0.5rem 0;
        border-left: 4px solid #0d7377;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    .history-item .date {
        color: #6b7280;
        font-size: 0.8rem;
        font-weight: 500;
    }
    .history-item .symptoms {
        color: #1f2937;
        font-weight: 600;
        margin: 0.3rem 0;
    }
    .history-item .result {
        color: #0d7377;
        font-size: 0.9rem;
    }
    .severity-low {
        background: #d1fae5;
        color: #065f46;
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .severity-moderate {
        background: #fef3c7;
        color: #92400e;
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .severity-high {
        background: #fee2e2;
        color: #991b1b;
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .severity-critical {
        background: #fecaca;
        color: #7f1d1d;
        padding: 0.3rem 0.8rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
        animation: blink 1.5s infinite;
    }
    @keyframes blink {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.7; }
    }
    .stButton > button {
        background: linear-gradient(135deg, #0d7377 0%, #14a085 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.7rem 2rem !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(13, 115, 119, 0.3) !important;
    }
    .stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(13, 115, 119, 0.4) !important;
    }
    .stButton > button:active {
        transform: translateY(0) !important;
    }
    .stTextArea > div > div > textarea {
        border-radius: 12px !important;
        border: 2px solid #e5e7eb !important;
        font-size: 1rem !important;
        padding: 1rem !important;
    }
    .stTextArea > div > div > textarea:focus {
        border-color: #0d7377 !important;
        box-shadow: 0 0 0 3px rgba(13, 115, 119, 0.1) !important;
    }
    .css-1d391kg {
        background: linear-gradient(180deg, #f0f9ff 0%, #e0f2fe 100%) !important;
    }
    .stProgress > div > div > div {
        background: linear-gradient(90deg, #0d7377, #14a085) !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700 !important;
        color: #0d7377 !important;
    }
    [data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
        color: #6b7280 !important;
    }
    .footer {
        text-align: center;
        padding: 2rem;
        color: #6b7280;
        font-size: 0.85rem;
        border-top: 1px solid #e5e7eb;
        margin-top: 3rem;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    @media (max-width: 768px) {
        .app-header {
            margin: -6rem -1rem 2rem -1rem;
            padding: 1.5rem 1rem;
        }
        .app-header h1 {
            font-size: 1.8rem !important;
        }
    }
</style>
""", unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class AnalysisResult:
    """Represents the complete analysis result."""
    timestamp: str
    input_symptoms: str
    matched_conditions: List[Dict]
    recommendations: List[Dict]
    suggested_specialties: List[str]
    emergency_level: str
    emergency_message: Optional[str]
    general_advice: str
    confidence_score: float


# ═══════════════════════════════════════════════════════════════════════════════
# MEDICAL KNOWLEDGE BASE
# ═══════════════════════════════════════════════════════════════════════════════

class MedicalKnowledgeBase:
    """Comprehensive medical knowledge base for symptom analysis."""

    def __init__(self):
        self.conditions = self._load_conditions()
        self.emergency_keywords = self._load_emergency_keywords()
        self.specialty_map = self._load_specialty_map()
        self.self_care_db = self._load_self_care_database()

    def _load_conditions(self) -> List[Dict]:
        return [
            {
                "name": "Acute Myocardial Infarction (Heart Attack)",
                "keywords": ["chest pain", "chest pressure", "chest tightness", "heart pain", "left arm pain", "jaw pain", "shortness of breath", "sweating", "nausea", "vomiting", "cold sweat", "heart attack"],
                "body_system": "Cardiovascular",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Cardiology"],
                "description": "A blockage of blood flow to the heart muscle, requiring immediate emergency care.",
                "self_care": "CALL EMERGENCY SERVICES IMMEDIATELY. Do not drive yourself. Chew aspirin if available while waiting.",
                "red_flags": ["crushing chest pain", "radiating pain to arm/jaw", "severe shortness of breath", "loss of consciousness"]
            },
            {
                "name": "Stroke / Cerebrovascular Accident",
                "keywords": ["sudden weakness", "numbness", "face drooping", "arm weakness", "speech difficulty", "slurred speech", "vision loss", "severe headache", "dizziness", "balance problems", "confusion", "stroke"],
                "body_system": "Neurological",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Neurology"],
                "description": "Interruption of blood supply to the brain, causing brain cell death. Time-critical emergency.",
                "self_care": "CALL EMERGENCY SERVICES IMMEDIATELY. Note the time symptoms started. Do not give food or water.",
                "red_flags": ["FAST symptoms (Face, Arm, Speech, Time)", "sudden severe headache", "loss of consciousness"]
            },
            {
                "name": "Hypertensive Crisis",
                "keywords": ["severe headache", "nosebleed", "chest pain", "blurred vision", "anxiety", "shortness of breath", "very high blood pressure", "bp over 180"],
                "body_system": "Cardiovascular",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Cardiology"],
                "description": "Severely elevated blood pressure that can cause organ damage.",
                "self_care": "Seek emergency care immediately. Sit quietly and avoid stress.",
                "red_flags": ["blood pressure >180/120", "chest pain", "neurological symptoms"]
            },
            {
                "name": "Severe Asthma Attack",
                "keywords": ["wheezing", "severe shortness of breath", "chest tightness", "cannot speak", "blue lips", "asthma attack", "difficulty breathing", "breathlessness"],
                "body_system": "Respiratory",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Pulmonology"],
                "description": "Severe bronchospasm causing life-threatening breathing difficulty.",
                "self_care": "Use rescue inhaler immediately. If no improvement in 15 minutes, call emergency services.",
                "red_flags": ["blue lips or fingernails", "inability to speak", "confusion from lack of oxygen"]
            },
            {
                "name": "Pneumonia",
                "keywords": ["cough", "fever", "chills", "shortness of breath", "chest pain when breathing", "fatigue", "phlegm", "mucus", "rapid breathing", "confusion"],
                "body_system": "Respiratory",
                "severity": "high",
                "specialty": ["Pulmonology", "Internal Medicine"],
                "description": "Infection causing inflammation in the air sacs of the lungs.",
                "self_care": "Rest, stay hydrated, use humidifier. Seek medical care for proper diagnosis and antibiotics if bacterial.",
                "red_flags": ["high fever >103F", "difficulty breathing", "chest pain", "confusion in elderly"]
            },
            {
                "name": "Common Cold",
                "keywords": ["runny nose", "sneezing", "mild cough", "sore throat", "congestion", "mild fever", "watery eyes", "stuffy nose"],
                "body_system": "Respiratory",
                "severity": "low",
                "specialty": ["General Practice", "Family Medicine"],
                "description": "Viral infection of the upper respiratory tract, usually self-limiting.",
                "self_care": "Rest, fluids, over-the-counter cold medications, saline nasal spray, honey for cough.",
                "red_flags": ["fever >101F lasting >3 days", "severe sinus pain", "ear pain", "symptoms >10 days"]
            },
            {
                "name": "Influenza (Flu)",
                "keywords": ["fever", "body aches", "chills", "fatigue", "headache", "dry cough", "sore throat", "weakness", "muscle pain", "flu"],
                "body_system": "Respiratory",
                "severity": "moderate",
                "specialty": ["General Practice", "Internal Medicine"],
                "description": "Viral infection more severe than common cold, can lead to complications.",
                "self_care": "Rest, fluids, antiviral medications if within 48 hours, acetaminophen/ibuprofen for fever.",
                "red_flags": ["difficulty breathing", "chest pain", "confusion", "persistent vomiting", "dehydration"]
            },
            {
                "name": "COVID-19",
                "keywords": ["fever", "dry cough", "loss of taste", "loss of smell", "fatigue", "shortness of breath", "body aches", "sore throat", "congestion", "nausea", "diarrhea", "covid"],
                "body_system": "Respiratory",
                "severity": "moderate",
                "specialty": ["Infectious Disease", "General Practice"],
                "description": "Viral respiratory illness caused by SARS-CoV-2 virus.",
                "self_care": "Isolate, rest, fluids, monitor oxygen levels if available. Seek care if breathing difficulty.",
                "red_flags": ["difficulty breathing", "persistent chest pain", "confusion", "bluish lips", "low oxygen"]
            },
            {
                "name": "Appendicitis",
                "keywords": ["abdominal pain", "right lower quadrant pain", "navel pain", "fever", "nausea", "vomiting", "loss of appetite", "abdominal swelling", "cannot pass gas"],
                "body_system": "Gastrointestinal",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "General Surgery"],
                "description": "Inflammation of the appendix, requires surgical removal.",
                "self_care": "DO NOT eat or drink. Go to emergency room immediately. Surgery is typically required.",
                "red_flags": ["severe worsening pain", "fever", "vomiting", "rigid abdomen"]
            },
            {
                "name": "Gastroenteritis (Stomach Flu)",
                "keywords": ["diarrhea", "vomiting", "nausea", "stomach cramps", "abdominal pain", "fever", "dehydration", "watery stool", "stomach bug"],
                "body_system": "Gastrointestinal",
                "severity": "moderate",
                "specialty": ["Gastroenterology", "General Practice"],
                "description": "Inflammation of the stomach and intestines, usually viral or bacterial.",
                "self_care": "Oral rehydration solutions, BRAT diet (bananas, rice, applesauce, toast), rest, avoid dairy.",
                "red_flags": ["blood in stool", "severe dehydration", "fever >102F", "symptoms >3 days"]
            },
            {
                "name": "Gastroesophageal Reflux Disease (GERD)",
                "keywords": ["heartburn", "acid reflux", "chest burning", "regurgitation", "sour taste", "difficulty swallowing", "chronic cough", "hoarseness"],
                "body_system": "Gastrointestinal",
                "severity": "low",
                "specialty": ["Gastroenterology"],
                "description": "Chronic digestive condition where stomach acid flows back into the esophagus.",
                "self_care": "Avoid trigger foods, eat smaller meals, do not lie down after eating, elevate head of bed, antacids.",
                "red_flags": ["difficulty swallowing", "unintentional weight loss", "vomiting blood", "black stools"]
            },
            {
                "name": "Gallbladder Attack (Biliary Colic)",
                "keywords": ["upper right abdominal pain", "pain after eating", "nausea", "vomiting", "back pain", "shoulder pain", "fatty food intolerance", "bloating"],
                "body_system": "Gastrointestinal",
                "severity": "high",
                "specialty": ["Gastroenterology", "General Surgery"],
                "description": "Gallstones blocking the bile duct, causing severe pain.",
                "self_care": "Low-fat diet, pain management, seek medical evaluation for possible gallbladder removal.",
                "red_flags": ["fever with abdominal pain", "jaundice", "severe unrelenting pain", "vomiting"]
            },
            {
                "name": "Migraine",
                "keywords": ["severe headache", "throbbing headache", "one-sided headache", "light sensitivity", "sound sensitivity", "nausea", "vomiting", "aura", "visual disturbances", "migraine"],
                "body_system": "Neurological",
                "severity": "moderate",
                "specialty": ["Neurology"],
                "description": "Recurrent severe headache disorder with neurological symptoms.",
                "self_care": "Rest in dark quiet room, cold compress, caffeine, prescription triptans if available, avoid triggers.",
                "red_flags": ["thunderclap headache", "worst headache of life", "fever with stiff neck", "neurological deficits"]
            },
            {
                "name": "Meningitis",
                "keywords": ["stiff neck", "severe headache", "fever", "confusion", "light sensitivity", "rash", "vomiting", "seizures", "sleepiness", "bulging fontanelle"],
                "body_system": "Neurological",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Neurology", "Infectious Disease"],
                "description": "Inflammation of the membranes surrounding the brain and spinal cord.",
                "self_care": "EMERGENCY - Seek immediate medical care. Do not delay. Can be life-threatening.",
                "red_flags": ["stiff neck with fever", "altered mental status", "seizures", "purple rash"]
            },
            {
                "name": "Tension Headache",
                "keywords": ["dull headache", "pressure headache", "band around head", "stress headache", "neck tension", "mild headache", "bilateral headache"],
                "body_system": "Neurological",
                "severity": "low",
                "specialty": ["General Practice", "Neurology"],
                "description": "Most common type of headache, often related to stress or muscle tension.",
                "self_care": "Rest, stress management, massage, over-the-counter pain relievers, hydration, regular sleep.",
                "red_flags": ["sudden severe onset", "worsening pattern", "associated with neurological symptoms"]
            },
            {
                "name": "Muscle Strain / Sprain",
                "keywords": ["muscle pain", "muscle strain", "sprain", "twisted ankle", "pulled muscle", "swelling", "bruising", "limited movement", "muscle stiffness"],
                "body_system": "Musculoskeletal",
                "severity": "low",
                "specialty": ["Orthopedics", "Sports Medicine", "Physical Therapy"],
                "description": "Injury to muscles or ligaments from overstretching or tearing.",
                "self_care": "RICE protocol (Rest, Ice, Compression, Elevation), over-the-counter pain relievers, gradual return to activity.",
                "red_flags": ["severe deformity", "inability to bear weight", "numbness", "cold/pale limb"]
            },
            {
                "name": "Lower Back Pain",
                "keywords": ["back pain", "lower back pain", "backache", "sciatica", "leg pain", "numbness in leg", "back stiffness", "muscle spasm"],
                "body_system": "Musculoskeletal",
                "severity": "moderate",
                "specialty": ["Orthopedics", "Physical Medicine", "Pain Management"],
                "description": "Common condition affecting the lower spine and surrounding muscles.",
                "self_care": "Gentle stretching, heat/ice therapy, over-the-counter pain relievers, maintain activity, good posture.",
                "red_flags": ["bowel/bladder dysfunction", "saddle anesthesia", "severe trauma", "fever with back pain"]
            },
            {
                "name": "Severe Allergic Reaction (Anaphylaxis)",
                "keywords": ["difficulty breathing", "swelling", "hives", "itching", "throat tightness", "dizziness", "fainting", "rapid heartbeat", "nausea", "anaphylaxis", "allergic reaction"],
                "body_system": "Immunological",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Allergy & Immunology"],
                "description": "Severe, potentially life-threatening allergic reaction.",
                "self_care": "USE EPINEPHRINE AUTO-INJECTOR IF AVAILABLE. Call emergency services immediately. Lie flat with legs elevated.",
                "red_flags": ["difficulty breathing", "throat swelling", "loss of consciousness", "low blood pressure"]
            },
            {
                "name": "Contact Dermatitis",
                "keywords": ["skin rash", "itching", "red skin", "blisters", "burning skin", "skin irritation", "allergic skin reaction", "poison ivy", "eczema"],
                "body_system": "Dermatological",
                "severity": "low",
                "specialty": ["Dermatology", "Allergy & Immunology"],
                "description": "Skin inflammation caused by contact with irritants or allergens.",
                "self_care": "Avoid trigger, cool compresses, calamine lotion, hydrocortisone cream, oral antihistamines.",
                "red_flags": ["widespread rash", "involvement of face/genitals", "signs of infection", "fever"]
            },
            {
                "name": "Diabetic Emergency (Hypoglycemia)",
                "keywords": ["shakiness", "sweating", "hunger", "confusion", "dizziness", "rapid heartbeat", "irritability", "weakness", "low blood sugar", "diabetic"],
                "body_system": "Endocrine",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Endocrinology"],
                "description": "Dangerously low blood sugar levels in diabetic patients.",
                "self_care": "Consume 15g fast-acting carbs (glucose tablets, juice). Recheck in 15 min. Call emergency if unconscious.",
                "red_flags": ["loss of consciousness", "seizures", "inability to swallow", "no improvement after treatment"]
            },
            {
                "name": "Diabetic Ketoacidosis (DKA)",
                "keywords": ["excessive thirst", "frequent urination", "nausea", "vomiting", "abdominal pain", "fruity breath", "confusion", "fatigue", "high blood sugar", "ketoacidosis"],
                "body_system": "Endocrine",
                "severity": "critical",
                "specialty": ["Emergency Medicine", "Endocrinology"],
                "description": "Serious complication of diabetes where the body produces excess blood acids.",
                "self_care": "EMERGENCY - Seek immediate medical care. Do not attempt self-treatment.",
                "red_flags": ["altered mental status", "severe dehydration", "rapid breathing", "fruity breath odor"]
            },
            {
                "name": "Urinary Tract Infection (UTI)",
                "keywords": ["burning urination", "frequent urination", "urgent urination", "cloudy urine", "blood in urine", "pelvic pain", "lower abdominal pain", "foul urine smell"],
                "body_system": "Urological",
                "severity": "moderate",
                "specialty": ["Urology", "Nephrology", "General Practice"],
                "description": "Infection in any part of the urinary system.",
                "self_care": "Drink plenty of water, cranberry juice, avoid irritants. Antibiotics typically required from doctor.",
                "red_flags": ["fever with back pain", "vomiting", "blood in urine", "symptoms >2 days", "pregnancy"]
            },
            {
                "name": "Kidney Stones",
                "keywords": ["severe flank pain", "back pain", "groin pain", "blood in urine", "frequent urination", "painful urination", "nausea", "vomiting", "cloudy urine"],
                "body_system": "Urological",
                "severity": "high",
                "specialty": ["Urology", "Nephrology"],
                "description": "Hard deposits of minerals and salts that form inside the kidneys.",
                "self_care": "Hydration, pain medication, strain urine to catch stone. Medical intervention may be needed for large stones.",
                "red_flags": ["fever with stone pain", "inability to urinate", "uncontrolled pain", "vomiting"]
            },
            {
                "name": "Sinusitis",
                "keywords": ["facial pain", "sinus pressure", "nasal congestion", "thick nasal discharge", "headache", "tooth pain", "reduced smell", "cough", "fatigue"],
                "body_system": "ENT",
                "severity": "low",
                "specialty": ["ENT (Otolaryngology)", "General Practice"],
                "description": "Inflammation of the sinus cavities, often following a cold.",
                "self_care": "Saline nasal irrigation, steam inhalation, decongestants, rest, warm compresses on face.",
                "red_flags": ["symptoms >10 days", "high fever", "severe headache", "swelling around eyes", "vision changes"]
            },
            {
                "name": "Strep Throat",
                "keywords": ["sore throat", "painful swallowing", "red tonsils", "white patches", "fever", "swollen lymph nodes", "headache", "rash", "strep"],
                "body_system": "ENT",
                "severity": "moderate",
                "specialty": ["ENT (Otolaryngology)", "General Practice", "Infectious Disease"],
                "description": "Bacterial infection causing sore throat, requires antibiotics.",
                "self_care": "Rest, fluids, salt water gargle, throat lozenges, acetaminophen. See doctor for strep test and antibiotics.",
                "red_flags": ["difficulty breathing", "drooling", "dehydration", "rash with fever", "symptoms >5 days"]
            },
            {
                "name": "Dehydration",
                "keywords": ["thirst", "dry mouth", "dark urine", "fatigue", "dizziness", "confusion", "decreased urination", "dry skin", "headache", "muscle cramps"],
                "body_system": "General",
                "severity": "moderate",
                "specialty": ["General Practice", "Emergency Medicine"],
                "description": "Excessive loss of body fluids, can become dangerous if severe.",
                "self_care": "Oral rehydration solutions, water, electrolyte drinks, rest in cool environment. Seek care if severe.",
                "red_flags": ["confusion", "rapid heartbeat", "sunken eyes", "no urination for 8+ hours", "fainting"]
            },
            {
                "name": "Heat Exhaustion / Heat Stroke",
                "keywords": ["heavy sweating", "cool skin", "dizziness", "nausea", "muscle cramps", "tiredness", "fainting", "high body temperature", "confusion", "hot weather"],
                "body_system": "General",
                "severity": "high",
                "specialty": ["Emergency Medicine"],
                "description": "Heat-related illness from excessive exposure to high temperatures.",
                "self_care": "Move to cool place, loosen clothing, cool compresses, sip water. Heat stroke requires emergency care.",
                "red_flags": ["body temp >104F", "altered mental state", "hot dry skin", "seizures", "loss of consciousness"]
            },
            {
                "name": "Food Poisoning",
                "keywords": ["nausea", "vomiting", "diarrhea", "stomach cramps", "fever", "weakness", "headache", "foodborne", "contaminated food", "after eating"],
                "body_system": "Gastrointestinal",
                "severity": "moderate",
                "specialty": ["Gastroenterology", "General Practice"],
                "description": "Illness caused by consuming contaminated food or water.",
                "self_care": "Hydration is critical, rest, BRAT diet when able to eat, avoid anti-diarrheal meds if bloody diarrhea.",
                "red_flags": ["bloody diarrhea", "high fever", "severe dehydration", "symptoms >3 days", "neurological symptoms"]
            },
            {
                "name": "Anemia",
                "keywords": ["fatigue", "weakness", "pale skin", "shortness of breath", "dizziness", "cold hands", "chest pain", "headache", "irregular heartbeat"],
                "body_system": "Hematological",
                "severity": "moderate",
                "specialty": ["Hematology", "Internal Medicine"],
                "description": "Condition with insufficient healthy red blood cells to carry oxygen.",
                "self_care": "Iron-rich diet, vitamin C with iron meals, rest. Medical evaluation needed for underlying cause.",
                "red_flags": ["chest pain", "rapid heartbeat", "severe shortness of breath", "fainting"]
            },
            {
                "name": "Thyroid Disorders",
                "keywords": ["fatigue", "weight changes", "temperature sensitivity", "hair loss", "dry skin", "irregular heartbeat", "anxiety", "tremor", "goiter", "thyroid"],
                "body_system": "Endocrine",
                "severity": "moderate",
                "specialty": ["Endocrinology"],
                "description": "Dysfunction of the thyroid gland affecting metabolism.",
                "self_care": "Medical evaluation and hormone testing required. Treatment depends on specific thyroid condition.",
                "red_flags": ["rapid heartbeat", "high fever", "confusion", "severe weakness", "neck swelling with breathing difficulty"]
            },
            {
                "name": "Anxiety / Panic Attack",
                "keywords": ["anxiety", "panic", "racing heart", "sweating", "trembling", "shortness of breath", "chest tightness", "fear", "dizziness", "nausea", "feeling of doom"],
                "body_system": "Psychological",
                "severity": "moderate",
                "specialty": ["Psychiatry", "Psychology", "General Practice"],
                "description": "Sudden episode of intense fear triggering severe physical reactions.",
                "self_care": "Deep breathing exercises (4-7-8 technique), grounding techniques, remove from stressful environment, therapy.",
                "red_flags": ["first-time chest pain", "suicidal thoughts", "inability to function", "substance use"]
            },
            {
                "name": "Insomnia / Sleep Disorder",
                "keywords": ["difficulty sleeping", "trouble falling asleep", "waking up frequently", "early morning awakening", "daytime fatigue", "irritability", "poor sleep quality"],
                "body_system": "Neurological",
                "severity": "low",
                "specialty": ["Sleep Medicine", "Psychiatry", "Neurology"],
                "description": "Persistent difficulty falling or staying asleep.",
                "self_care": "Sleep hygiene (consistent schedule, dark room, no screens), relaxation techniques, limit caffeine, exercise.",
                "red_flags": ["severe daytime sleepiness affecting safety", "sleep apnea symptoms", "depression with insomnia"]
            },
            {
                "name": "Conjunctivitis (Pink Eye)",
                "keywords": ["red eye", "itchy eyes", "watery eyes", "eye discharge", "gritty sensation", "swollen eyelids", "pink eye", "eye infection"],
                "body_system": "Ophthalmological",
                "severity": "low",
                "specialty": ["Ophthalmology", "General Practice"],
                "description": "Inflammation of the conjunctiva, can be viral, bacterial, or allergic.",
                "self_care": "Warm compresses, artificial tears, avoid touching eyes, wash hands frequently, avoid contact lenses.",
                "red_flags": ["eye pain", "vision changes", "severe light sensitivity", "contact lens wearer with pain"]
            },
            {
                "name": "Ear Infection (Otitis Media)",
                "keywords": ["ear pain", "earache", "fluid in ear", "hearing loss", "fever", "irritability", "difficulty sleeping", "ear pulling", "ear infection"],
                "body_system": "ENT",
                "severity": "moderate",
                "specialty": ["ENT (Otolaryngology)", "General Practice", "Pediatrics"],
                "description": "Infection of the middle ear, common in children but affects adults too.",
                "self_care": "Pain relievers, warm compress, rest. May require antibiotics if bacterial. See doctor for proper diagnosis.",
                "red_flags": ["severe pain", "swelling behind ear", "high fever", "severe headache", "stiff neck"]
            },
        ]

    def _load_emergency_keywords(self) -> Dict[str, Tuple[str, str]]:
        return {
            "heart attack": ("emergency", "CRITICAL: Possible heart attack detected. Call emergency services (911/999/112) IMMEDIATELY."),
            "chest pain crushing": ("emergency", "CRITICAL: Crushing chest pain may indicate a heart attack. Call emergency services NOW."),
            "cannot breathe": ("emergency", "CRITICAL: Severe breathing difficulty. Call emergency services IMMEDIATELY."),
            "not breathing": ("emergency", "CRITICAL: Not breathing is a life-threatening emergency. Call emergency services and begin CPR if trained."),
            "unconscious": ("emergency", "CRITICAL: Unconsciousness requires immediate emergency medical attention. Call emergency services NOW."),
            "no pulse": ("emergency", "CRITICAL: No pulse detected. Begin CPR immediately and call emergency services."),
            "stroke": ("emergency", "CRITICAL: Possible stroke. Remember FAST: Face drooping, Arm weakness, Speech difficulty, Time to call emergency services."),
            "seizure": ("emergency", "CRITICAL: Active seizure or recent seizure with ongoing symptoms requires emergency evaluation."),
            "anaphylaxis": ("emergency", "CRITICAL: Severe allergic reaction. Use epinephrine if available and call emergency services immediately."),
            "severe bleeding": ("emergency", "CRITICAL: Severe bleeding that will not stop. Apply direct pressure and call emergency services."),
            "poisoning": ("emergency", "CRITICAL: Suspected poisoning. Contact Poison Control immediately and seek emergency care."),
            "suicide": ("emergency", "CRITICAL: Suicidal ideation is a medical emergency. Call emergency services or suicide hotline immediately."),
            "overdose": ("emergency", "CRITICAL: Suspected drug overdose. Call emergency services immediately."),
            "severe dehydration": ("urgent", "URGENT: Severe dehydration can be dangerous. Seek immediate medical care for IV fluids."),
            "high fever": ("urgent", "URGENT: Very high fever (>103F/39.4C) requires prompt medical evaluation."),
            "chest pain": ("urgent", "URGENT: Any chest pain should be evaluated promptly to rule out cardiac causes."),
            "difficulty breathing": ("urgent", "URGENT: Difficulty breathing requires prompt medical evaluation."),
            "severe abdominal pain": ("urgent", "URGENT: Severe abdominal pain may indicate appendicitis or other surgical emergency."),
            "blood in stool": ("urgent", "URGENT: Blood in stool requires prompt medical evaluation."),
            "blood in urine": ("urgent", "URGENT: Blood in urine requires prompt medical evaluation."),
            "severe headache": ("urgent", "URGENT: Sudden severe headache (worst headache of life) requires emergency evaluation."),
            "vision loss": ("urgent", "URGENT: Sudden vision loss requires immediate ophthalmological evaluation."),
            "stiff neck fever": ("urgent", "URGENT: Stiff neck with fever may indicate meningitis. Seek emergency care."),
        }

    def _load_specialty_map(self) -> Dict[str, Dict]:
        return {
            "Emergency Medicine": {
                "description": "For life-threatening conditions requiring immediate care",
                "when_to_see": "Chest pain, difficulty breathing, severe bleeding, loss of consciousness, severe trauma",
                "urgency": "immediate"
            },
            "Cardiology": {
                "description": "Heart and cardiovascular system specialists",
                "when_to_see": "Chest pain, palpitations, high blood pressure, heart disease, irregular heartbeat",
                "urgency": "urgent"
            },
            "Neurology": {
                "description": "Brain, spinal cord, and nervous system specialists",
                "when_to_see": "Headaches, seizures, weakness, numbness, memory problems, movement disorders",
                "urgency": "urgent"
            },
            "Pulmonology": {
                "description": "Lung and respiratory system specialists",
                "when_to_see": "Chronic cough, asthma, COPD, shortness of breath, lung infections",
                "urgency": "moderate"
            },
            "Gastroenterology": {
                "description": "Digestive system specialists",
                "when_to_see": "Abdominal pain, acid reflux, bowel changes, liver problems, digestive issues",
                "urgency": "moderate"
            },
            "General Surgery": {
                "description": "Surgical specialists for various conditions",
                "when_to_see": "Appendicitis, hernias, gallbladder issues, surgical emergencies",
                "urgency": "urgent"
            },
            "Orthopedics": {
                "description": "Bone, joint, and muscle specialists",
                "when_to_see": "Fractures, joint pain, sports injuries, back pain, arthritis",
                "urgency": "moderate"
            },
            "Dermatology": {
                "description": "Skin, hair, and nail specialists",
                "when_to_see": "Rashes, skin lesions, acne, eczema, psoriasis, skin cancer screening",
                "urgency": "low"
            },
            "Endocrinology": {
                "description": "Hormone and gland specialists",
                "when_to_see": "Diabetes, thyroid disorders, hormonal imbalances, metabolic issues",
                "urgency": "moderate"
            },
            "Urology": {
                "description": "Urinary tract and male reproductive system specialists",
                "when_to_see": "Urinary problems, kidney stones, prostate issues, bladder problems",
                "urgency": "moderate"
            },
            "Nephrology": {
                "description": "Kidney disease specialists",
                "when_to_see": "Chronic kidney disease, kidney failure, electrolyte imbalances, dialysis",
                "urgency": "moderate"
            },
            "ENT (Otolaryngology)": {
                "description": "Ear, nose, and throat specialists",
                "when_to_see": "Sinus issues, hearing loss, throat problems, balance disorders",
                "urgency": "low"
            },
            "Ophthalmology": {
                "description": "Eye and vision specialists",
                "when_to_see": "Vision problems, eye pain, cataracts, glaucoma, eye infections",
                "urgency": "urgent"
            },
            "Allergy & Immunology": {
                "description": "Allergy and immune system specialists",
                "when_to_see": "Allergies, asthma, immune deficiencies, autoimmune conditions",
                "urgency": "low"
            },
            "Infectious Disease": {
                "description": "Infection specialists",
                "when_to_see": "Serious infections, HIV/AIDS, tropical diseases, antibiotic-resistant infections",
                "urgency": "moderate"
            },
            "Hematology": {
                "description": "Blood disorder specialists",
                "when_to_see": "Anemia, clotting disorders, blood cancers, bleeding problems",
                "urgency": "moderate"
            },
            "Psychiatry": {
                "description": "Mental health medical specialists",
                "when_to_see": "Depression, anxiety disorders, bipolar disorder, schizophrenia, medication management",
                "urgency": "moderate"
            },
            "Psychology": {
                "description": "Mental health therapy and counseling",
                "when_to_see": "Stress, anxiety, behavioral issues, therapy, coping strategies",
                "urgency": "low"
            },
            "Sleep Medicine": {
                "description": "Sleep disorder specialists",
                "when_to_see": "Insomnia, sleep apnea, narcolepsy, restless leg syndrome",
                "urgency": "low"
            },
            "Sports Medicine": {
                "description": "Sports injury and performance specialists",
                "when_to_see": "Athletic injuries, exercise-related issues, sports performance",
                "urgency": "moderate"
            },
            "Physical Medicine": {
                "description": "Physical rehabilitation specialists",
                "when_to_see": "Chronic pain, rehabilitation, mobility issues, disability management",
                "urgency": "low"
            },
            "Pain Management": {
                "description": "Chronic pain specialists",
                "when_to_see": "Chronic pain conditions, pain medication management, interventional procedures",
                "urgency": "moderate"
            },
            "Physical Therapy": {
                "description": "Movement and rehabilitation therapy",
                "when_to_see": "Post-injury rehabilitation, mobility improvement, strength training",
                "urgency": "low"
            },
            "General Practice / Family Medicine": {
                "description": "Primary care for general health concerns",
                "when_to_see": "Routine checkups, general illnesses, preventive care, health screenings",
                "urgency": "low"
            },
            "Internal Medicine": {
                "description": "Adult disease specialists",
                "when_to_see": "Complex medical conditions, chronic disease management, undiagnosed symptoms",
                "urgency": "moderate"
            },
            "Pediatrics": {
                "description": "Children's health specialists",
                "when_to_see": "Childhood illnesses, developmental concerns, pediatric conditions",
                "urgency": "moderate"
            },
            "Obstetrics & Gynecology": {
                "description": "Women's reproductive health specialists",
                "when_to_see": "Pregnancy, menstrual issues, reproductive health, menopause",
                "urgency": "moderate"
            },
        }

    def _load_self_care_database(self) -> Dict[str, List[Dict]]:
        return {
            "general": [
                {"title": "Stay Hydrated", "description": "Drink at least 8 glasses of water daily. Proper hydration supports all body functions and helps flush toxins.", "icon": "💧"},
                {"title": "Get Adequate Rest", "description": "Aim for 7-9 hours of quality sleep. Rest is essential for immune function and recovery.", "icon": "😴"},
                {"title": "Monitor Your Symptoms", "description": "Keep track of symptom changes, timing, and triggers. This information is valuable for healthcare providers.", "icon": "📊"},
                {"title": "Maintain Good Hygiene", "description": "Wash hands frequently, especially before eating and after using the restroom. Prevents infection spread.", "icon": "🧼"},
            ],
            "pain_management": [
                {"title": "Over-the-Counter Pain Relief", "description": "Acetaminophen or ibuprofen can help with mild to moderate pain. Follow dosage instructions carefully.", "icon": "💊"},
                {"title": "Hot/Cold Therapy", "description": "Use ice packs for acute injuries (first 48 hours) and heat for chronic pain or muscle tension.", "icon": "🌡️"},
                {"title": "Gentle Movement", "description": "Light stretching and walking can reduce stiffness and improve circulation. Avoid overexertion.", "icon": "🚶"},
            ],
            "respiratory": [
                {"title": "Steam Inhalation", "description": "Inhale steam from hot water to loosen mucus and relieve congestion. Add eucalyptus oil for added benefit.", "icon": "💨"},
                {"title": "Elevate Your Head", "description": "Sleep with extra pillows to reduce postnasal drip and ease breathing difficulty.", "icon": "🛏️"},
                {"title": "Humidify Your Environment", "description": "Use a humidifier to add moisture to dry air, which soothes irritated airways.", "icon": "💦"},
                {"title": "Avoid Irritants", "description": "Stay away from smoke, strong perfumes, and other airborne irritants that can worsen respiratory symptoms.", "icon": "🚭"},
            ],
            "digestive": [
                {"title": "BRAT Diet", "description": "Bananas, Rice, Applesauce, and Toast are gentle on the stomach during digestive upset.", "icon": "🍌"},
                {"title": "Small Frequent Meals", "description": "Eat smaller portions more frequently rather than large meals to reduce digestive burden.", "icon": "🍽️"},
                {"title": "Avoid Trigger Foods", "description": "Stay away from spicy, fatty, acidic, and dairy foods until symptoms improve.", "icon": "🚫"},
                {"title": "Ginger & Peppermint", "description": "Natural remedies that can help soothe nausea and aid digestion.", "icon": "🌿"},
            ],
            "skin_care": [
                {"title": "Keep Skin Clean & Dry", "description": "Gently cleanse affected areas and pat dry. Moisture can worsen many skin conditions.", "icon": "🧴"},
                {"title": "Avoid Scratching", "description": "Scratching can break skin and lead to infection. Use cool compresses for itch relief instead.", "icon": "🚫"},
                {"title": "Moisturize Regularly", "description": "Use fragrance-free moisturizers to maintain skin barrier and reduce irritation.", "icon": "🧴"},
            ],
            "mental_health": [
                {"title": "Deep Breathing", "description": "Practice 4-7-8 breathing: Inhale 4 seconds, hold 7 seconds, exhale 8 seconds. Reduces anxiety.", "icon": "🫁"},
                {"title": "Grounding Techniques", "description": "Use the 5-4-3-2-1 method: Identify 5 things you see, 4 you hear, 3 you touch, 2 you smell, 1 you taste.", "icon": "🌍"},
                {"title": "Limit Caffeine & Alcohol", "description": "These substances can worsen anxiety and sleep problems. Reduce or avoid during recovery.", "icon": "☕"},
                {"title": "Reach Out", "description": "Talk to friends, family, or a mental health professional. You do not have to face difficulties alone.", "icon": "🤝"},
            ],
            "emergency": [
                {"title": "Call Emergency Services", "description": "In life-threatening situations, call your local emergency number (911/999/112) immediately.", "icon": "📞"},
                {"title": "Stay Calm", "description": "Try to remain calm while waiting for help. Panic can worsen many medical conditions.", "icon": "🧘"},
                {"title": "Have Information Ready", "description": "Prepare list of medications, allergies, and medical history for emergency responders.", "icon": "📋"},
            ]
        }



# ═══════════════════════════════════════════════════════════════════════════════
# AI SYMPTOM ANALYSIS ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class SymptomAnalyzer:
    """AI-powered symptom analysis engine using intelligent keyword matching."""

    def __init__(self, knowledge_base: MedicalKnowledgeBase):
        self.kb = knowledge_base

    def analyze(self, user_input: str) -> AnalysisResult:
        """Main analysis pipeline."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        processed_input = self._preprocess(user_input)
        emergency_level, emergency_msg = self._check_emergency(processed_input)
        matched_conditions = self._match_conditions(processed_input)
        recommendations = self._generate_recommendations(matched_conditions, emergency_level)
        specialties = self._determine_specialties(matched_conditions, emergency_level)
        general_advice = self._generate_general_advice(matched_conditions, emergency_level)
        confidence = self._calculate_confidence(matched_conditions, processed_input)

        return AnalysisResult(
            timestamp=timestamp,
            input_symptoms=user_input,
            matched_conditions=[self._condition_to_dict(c) for c in matched_conditions],
            recommendations=[self._rec_to_dict(r) for r in recommendations],
            suggested_specialties=specialties,
            emergency_level=emergency_level,
            emergency_message=emergency_msg,
            general_advice=general_advice,
            confidence_score=confidence
        )

    def _preprocess(self, text: str) -> str:
        text = text.lower().strip()
        text = ' '.join(text.split())
        text = text.replace("i'm", "i am").replace("i've", "i have").replace("don't", "do not")
        text = text.replace("can't", "cannot").replace("won't", "will not")
        return text

    def _check_emergency(self, text: str) -> Tuple[str, Optional[str]]:
        for keyword, (level, message) in self.kb.emergency_keywords.items():
            if keyword in text:
                return level, message

        emergency_combos = [
            ("chest", "pain", "arm"),
            ("chest", "pain", "jaw"),
            ("cannot", "breathe"),
            ("severe", "shortness", "breath"),
            ("face", "drooping"),
            ("slurred", "speech"),
            ("worst", "headache"),
            ("stiff", "neck", "fever"),
        ]

        for combo in emergency_combos:
            if all(word in text for word in combo):
                return "urgent", "URGENT: Combination of symptoms suggests a serious condition. Seek immediate medical care."

        return "none", None

    def _match_conditions(self, text: str) -> List[Dict]:
        matches = []
        for condition in self.kb.conditions:
            score = 0
            matched_keywords = []
            for keyword in condition["keywords"]:
                if keyword in text:
                    score += 2
                    matched_keywords.append(keyword)
                else:
                    keyword_words = keyword.split()
                    matches_count = sum(1 for word in keyword_words if word in text)
                    if matches_count == len(keyword_words):
                        score += 2
                        matched_keywords.append(keyword)
                    elif matches_count > 0:
                        score += matches_count * 0.5
                        matched_keywords.extend([w for w in keyword_words if w in text])

            if len(condition["keywords"]) > 0:
                normalized_score = min(score / (len(condition["keywords"]) * 0.8), 1.0)
            else:
                normalized_score = 0

            if normalized_score > 0.15:
                match = {
                    "condition": condition["name"],
                    "body_system": condition["body_system"],
                    "severity": condition["severity"],
                    "confidence": round(normalized_score, 2),
                    "matched_keywords": list(set(matched_keywords)),
                    "description": condition["description"],
                    "self_care": condition["self_care"],
                    "red_flags": condition["red_flags"],
                    "specialties": condition["specialty"]
                }
                matches.append(match)

        matches.sort(key=lambda x: x["confidence"], reverse=True)
        return matches[:5]

    def _generate_recommendations(self, conditions: List[Dict], emergency_level: str) -> List[Dict]:
        recommendations = []

        if emergency_level in ["emergency", "urgent"]:
            for rec in self.kb.self_care_db["emergency"]:
                recommendations.append({
                    "category": "Emergency",
                    "title": rec["title"],
                    "description": rec["description"],
                    "priority": 1,
                    "icon": rec["icon"]
                })

        if not conditions:
            for rec in self.kb.self_care_db["general"]:
                recommendations.append({
                    "category": "General Wellness",
                    "title": rec["title"],
                    "description": rec["description"],
                    "priority": 3,
                    "icon": rec["icon"]
                })
        else:
            body_systems = set(c["body_system"] for c in conditions)
            top_condition = conditions[0]

            recommendations.append({
                "category": "Self-Care",
                "title": "Primary Self-Care",
                "description": top_condition["self_care"],
                "priority": 2,
                "icon": "🩺"
            })

            if top_condition["red_flags"]:
                red_flags_text = "; ".join(top_condition["red_flags"])
                recommendations.append({
                    "category": "Warning Signs",
                    "title": "Watch for Red Flags",
                    "description": f"Seek immediate care if you experience: {red_flags_text}",
                    "priority": 2,
                    "icon": "🚩"
                })

            if "Respiratory" in body_systems:
                for rec in self.kb.self_care_db["respiratory"]:
                    recommendations.append({"category": "Respiratory Care", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

            if "Gastrointestinal" in body_systems:
                for rec in self.kb.self_care_db["digestive"]:
                    recommendations.append({"category": "Digestive Care", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

            if "Musculoskeletal" in body_systems:
                for rec in self.kb.self_care_db["pain_management"]:
                    recommendations.append({"category": "Pain Management", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

            if "Dermatological" in body_systems:
                for rec in self.kb.self_care_db["skin_care"]:
                    recommendations.append({"category": "Skin Care", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

            if "Psychological" in body_systems:
                for rec in self.kb.self_care_db["mental_health"]:
                    recommendations.append({"category": "Mental Health", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

            for rec in self.kb.self_care_db["general"][:2]:
                recommendations.append({"category": "General Wellness", "title": rec["title"], "description": rec["description"], "priority": 3, "icon": rec["icon"]})

        recommendations.sort(key=lambda x: x["priority"])
        return recommendations

    def _determine_specialties(self, conditions: List[Dict], emergency_level: str) -> List[str]:
        specialties = set()

        if emergency_level == "emergency":
            specialties.add("Emergency Medicine")

        for condition in conditions:
            for specialty in condition.get("specialties", []):
                specialties.add(specialty)

        if not specialties:
            specialties.add("General Practice / Family Medicine")

        return sorted(list(specialties))

    def _generate_general_advice(self, conditions: List[Dict], emergency_level: str) -> str:
        if emergency_level == "emergency":
            return "This is a medical emergency. Do not attempt self-diagnosis or self-treatment. Call emergency services immediately and follow their instructions."
        elif emergency_level == "urgent":
            return "Your symptoms require prompt medical attention. Please seek care at an urgent care center or emergency department as soon as possible."
        elif not conditions:
            return "No specific conditions were strongly matched based on your symptoms. Monitor your symptoms closely. If they worsen or new symptoms appear, consult a healthcare provider."
        else:
            top = conditions[0]
            return f"Based on your symptoms, you may be experiencing {top['condition']}. While this analysis provides guidance, it is not a diagnosis. Please consult a healthcare professional for proper evaluation."

    def _calculate_confidence(self, conditions: List[Dict], text: str) -> float:
        if not conditions:
            return 0.0
        top_confidence = conditions[0]["confidence"]
        word_count = len(text.split())
        if word_count < 5:
            multiplier = 0.5
        elif word_count < 15:
            multiplier = 0.8
        else:
            multiplier = 1.0
        return round(min(top_confidence * multiplier, 1.0), 2)

    def _condition_to_dict(self, condition: Dict) -> Dict:
        return condition

    def _rec_to_dict(self, rec: Dict) -> Dict:
        return rec


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION STATE MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

def init_session_state():
    """Initialize session state variables."""
    if "history" not in st.session_state:
        st.session_state.history = []
    if "last_result" not in st.session_state:
        st.session_state.last_result = None
    if "disclaimer_accepted" not in st.session_state:
        st.session_state.disclaimer_accepted = False
    if "show_disclaimer" not in st.session_state:
        st.session_state.show_disclaimer = True


def add_to_history(result: AnalysisResult):
    """Add analysis result to history."""
    history_entry = {
        "timestamp": result.timestamp,
        "symptoms": result.input_symptoms[:100] + "..." if len(result.input_symptoms) > 100 else result.input_symptoms,
        "top_condition": result.matched_conditions[0]["condition"] if result.matched_conditions else "No match",
        "severity": result.matched_conditions[0]["severity"] if result.matched_conditions else "unknown",
        "emergency": result.emergency_level,
        "full_result": result
    }
    st.session_state.history.insert(0, history_entry)
    if len(st.session_state.history) > 20:
        st.session_state.history = st.session_state.history[:20]


# ═══════════════════════════════════════════════════════════════════════════════
# UI RENDERING FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def render_header():
    """Render the application header."""
    st.markdown("""
    <div class="app-header">
        <h1>🏥 Smart Health Symptoms Assistant</h1>
        <p>AI-Powered Symptom Analysis & Health Recommendations</p>
    </div>
    """, unsafe_allow_html=True)


def render_disclaimer():
    """Render medical disclaimer."""
    st.markdown("""
    <div class="disclaimer-box">
        <h4>⚠️ Medical Disclaimer</h4>
        <p><strong>This application is for informational and educational purposes only.</strong> It does not provide medical diagnosis, treatment recommendations, or professional medical advice. The symptom analysis is generated by an AI algorithm and should NOT be used as a substitute for professional healthcare consultation. Always seek the advice of a qualified healthcare provider for any medical concerns. In case of emergency, call your local emergency number (911/999/112) immediately.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        if st.checkbox("I have read and understand the medical disclaimer", key="disclaimer_check"):
            st.session_state.disclaimer_accepted = True
            st.session_state.show_disclaimer = False
            st.rerun()


def render_symptom_input():
    """Render the symptom input section."""
    st.markdown("""
    <div class="medical-card">
        <h3 style="color: #0d7377; margin-bottom: 1rem;">📝 Describe Your Symptoms</h3>
        <p style="color: #6b7280; margin-bottom: 1rem;">Please describe your symptoms in detail. Include when they started, how severe they are, and any other relevant information.</p>
    </div>
    """, unsafe_allow_html=True)

    symptoms = st.text_area(
        "",
        placeholder="Example: I have had a severe headache for 2 days, with nausea and sensitivity to light. The pain is throbbing on one side of my head...",
        height=150,
        key="symptom_input"
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        analyze_btn = st.button("🔍 Analyze Symptoms", use_container_width=True, key="analyze_btn")

    return symptoms, analyze_btn


def render_emergency_banner(level: str, message: str):
    """Render emergency or urgent warning banner."""
    if level == "emergency":
        st.markdown(f"""
        <div class="emergency-banner">
            <h3>🚨 EMERGENCY WARNING</h3>
            <p style="font-size: 1.1rem; margin: 0;">{message}</p>
            <p style="font-size: 0.9rem; margin-top: 0.5rem; opacity: 0.9;"><strong>Call emergency services immediately: 911 / 999 / 112</strong></p>
        </div>
        """, unsafe_allow_html=True)
    elif level == "urgent":
        st.markdown(f"""
        <div class="urgent-banner">
            <h3>⚠️ URGENT MEDICAL ATTENTION NEEDED</h3>
            <p style="font-size: 1.05rem; margin: 0;">{message}</p>
            <p style="font-size: 0.9rem; margin-top: 0.5rem; opacity: 0.9;">Please seek immediate medical care at an urgent care center or emergency department.</p>
        </div>
        """, unsafe_allow_html=True)


def render_analysis_results(result: AnalysisResult):
    """Render the complete analysis results."""

    # Emergency banner if applicable
    if result.emergency_level in ["emergency", "urgent"]:
        render_emergency_banner(result.emergency_level, result.emergency_message)

    # General advice
    st.markdown(f"""
    <div class="medical-card">
        <h4 style="color: #0d7377;">📋 Analysis Summary</h4>
        <p style="color: #374151; font-size: 1rem; line-height: 1.6;">{result.general_advice}</p>
        <div style="margin-top: 1rem;">
            <span style="color: #6b7280; font-size: 0.85rem;">Confidence Score: </span>
            <span style="color: #0d7377; font-weight: 600;">{int(result.confidence_score * 100)}%</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Matched conditions
    if result.matched_conditions:
        st.markdown("""
        <div class="medical-card">
            <h4 style="color: #0d7377; margin-bottom: 1rem;">🔬 Possible Conditions</h4>
        </div>
        """, unsafe_allow_html=True)

        for i, condition in enumerate(result.matched_conditions):
            severity_class = f"severity-{condition['severity']}"
            severity_label = condition['severity'].upper()

            with st.expander(f"{i+1}. {condition['condition']} (Match: {int(condition['confidence']*100)}%)"):
                st.markdown(f"""
                <div style="padding: 0.5rem 0;">
                    <p><strong>Body System:</strong> {condition['body_system']}</p>
                    <p><strong>Severity:</strong> <span class="{severity_class}">{severity_label}</span></p>
                    <p><strong>Description:</strong> {condition['description']}</p>
                    <p><strong>Self-Care:</strong> {condition['self_care']}</p>
                    <p><strong style="color: #dc2626;">Red Flags:</strong> {"; ".join(condition['red_flags'])}</p>
                    <p><strong>Matched Keywords:</strong> {", ".join(condition['matched_keywords'][:5])}</p>
                </div>
                """, unsafe_allow_html=True)

    # Recommendations
    if result.recommendations:
        st.markdown("""
        <div class="medical-card">
            <h4 style="color: #0d7377; margin-bottom: 1rem;">💡 Health Recommendations</h4>
        </div>
        """, unsafe_allow_html=True)

        for rec in result.recommendations:
            st.markdown(f"""
            <div class="recommendation-box">
                <h4>{rec['icon']} {rec['title']}</h4>
                <p><strong>{rec['category']}</strong> | Priority: {rec['priority']}</p>
                <p>{rec['description']}</p>
            </div>
            """, unsafe_allow_html=True)

    # Suggested specialties
    if result.suggested_specialties:
        st.markdown("""
        <div class="medical-card">
            <h4 style="color: #0d7377; margin-bottom: 1rem;">👨‍⚕️ Recommended Medical Specialties</h4>
            <p style="color: #6b7280; margin-bottom: 1rem;">Based on your symptoms, you should consider consulting:</p>
        </div>
        """, unsafe_allow_html=True)

        for specialty in result.suggested_specialties:
            info = result.get('specialty_info', {}).get(specialty, {})
            if not info:
                info = MedicalKnowledgeBase().specialty_map.get(specialty, {})

            with st.expander(f"🏥 {specialty}"):
                st.markdown(f"""
                <div style="padding: 0.5rem 0;">
                    <p><strong>Description:</strong> {info.get('description', 'Specialist in this field')}</p>
                    <p><strong>When to See:</strong> {info.get('when_to_see', 'Consult for related symptoms')}</p>
                    <p><strong>Urgency:</strong> {info.get('urgency', 'moderate').title()}</p>
                </div>
                """, unsafe_allow_html=True)


def render_history():
    """Render symptom history in sidebar."""
    st.sidebar.markdown("""
    <div style="text-align: center; margin-bottom: 1.5rem;">
        <h3 style="color: #0d7377;">📜 Symptom History</h3>
        <p style="color: #6b7280; font-size: 0.85rem;">Your recent symptom checks</p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.history:
        st.sidebar.info("No history yet. Analyze your first symptoms above!")
        return

    for entry in st.session_state.history:
        severity_color = {
            "low": "#10b981",
            "moderate": "#f59e0b",
            "high": "#ef4444",
            "critical": "#dc2626",
            "unknown": "#6b7280"
        }.get(entry["severity"], "#6b7280")

        emergency_icon = "🚨" if entry["emergency"] == "emergency" else "⚠️" if entry["emergency"] == "urgent" else ""

        st.sidebar.markdown(f"""
        <div class="history-item">
            <div class="date">{entry['timestamp']}</div>
            <div class="symptoms">{emergency_icon} {entry['symptoms']}</div>
            <div class="result">
                <span style="color: {severity_color}; font-weight: 600;">{entry['top_condition']}</span>
                <span style="color: #6b7280; font-size: 0.8rem;"> | {entry['severity'].title()}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

    if st.sidebar.button("🗑️ Clear History", key="clear_history"):
        st.session_state.history = []
        st.rerun()


def render_sidebar_info():
    """Render sidebar with app info and history."""
    st.sidebar.markdown("""
    <div style="text-align: center; padding: 1rem 0;">
        <h2 style="color: #0d7377; font-size: 1.5rem;">🏥 Smart Health</h2>
        <p style="color: #6b7280; font-size: 0.85rem;">AI Symptoms Assistant v2.0</p>
    </div>
    <hr style="border-color: #e5e7eb; margin: 1rem 0;">
    """, unsafe_allow_html=True)

    # Quick stats
    total_checks = len(st.session_state.get("history", []))
    emergency_count = sum(1 for h in st.session_state.get("history", []) if h["emergency"] == "emergency")
    urgent_count = sum(1 for h in st.session_state.get("history", []) if h["emergency"] == "urgent")

    col1, col2 = st.sidebar.columns(2)
    col1.metric("Checks", total_checks)
    col2.metric("Alerts", emergency_count + urgent_count)

    st.sidebar.markdown("<hr style='border-color: #e5e7eb; margin: 1rem 0;'>", unsafe_allow_html=True)

    # History section
    render_history()

    st.sidebar.markdown("<hr style='border-color: #e5e7eb; margin: 1rem 0;'>", unsafe_allow_html=True)

    # Emergency numbers
    st.sidebar.markdown("""
    <div style="background: #fef2f2; border-radius: 12px; padding: 1rem; border: 1px solid #fecaca;">
        <h4 style="color: #dc2626; margin: 0 0 0.5rem 0;">🚨 Emergency Numbers</h4>
        <p style="color: #7f1d1d; font-size: 0.9rem; margin: 0;">
            <strong>USA:</strong> 911<br>
            <strong>UK:</strong> 999 / 112<br>
            <strong>EU:</strong> 112<br>
            <strong>Australia:</strong> 000<br>
            <strong>Canada:</strong> 911<br>
            <strong>Global:</strong> 112
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.sidebar.markdown("""
    <div style="margin-top: 1.5rem; padding: 1rem; background: #f0f9ff; border-radius: 12px; border: 1px solid #bae6fd;">
        <h4 style="color: #0369a1; margin: 0 0 0.5rem 0;">💡 Tips</h4>
        <p style="color: #0c4a6e; font-size: 0.85rem; margin: 0;">
            • Be specific about symptoms<br>
            • Include duration and severity<br>
            • Mention any medications<br>
            • Note recent activities or foods
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_footer():
    """Render footer."""
    st.markdown("""
    <div class="footer">
        <p>🏥 <strong>Smart Health Symptoms Assistant</strong> v2.0</p>
        <p>Built with Python & Streamlit | AI-Powered Symptom Analysis</p>
        <p style="color: #9ca3af; font-size: 0.75rem; margin-top: 0.5rem;">
            This application is for educational purposes only and does not provide medical diagnosis.<br>
            Always consult a qualified healthcare professional for medical concerns.
        </p>
    </div>
    """, unsafe_allow_html=True)


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Main application entry point."""
    # Initialize
    init_session_state()

    # Render header
    render_header()

    # Render sidebar
    render_sidebar_info()

    # Disclaimer
    if st.session_state.show_disclaimer:
        render_disclaimer()
        if not st.session_state.disclaimer_accepted:
            st.stop()

    # Main content area
    st.markdown("""
    <div style="text-align: center; margin: 2rem 0;">
        <h2 style="color: #1f2937;">How are you feeling today?</h2>
        <p style="color: #6b7280;">Describe your symptoms below and our AI will analyze them for you.</p>
    </div>
    """, unsafe_allow_html=True)

    # Symptom input
    symptoms, analyze_clicked = render_symptom_input()

    # Analysis
    if analyze_clicked:
        if not symptoms or len(symptoms.strip()) < 5:
            st.warning("⚠️ Please provide more details about your symptoms (at least 5 characters) for accurate analysis.")
        else:
            with st.spinner("🔬 AI is analyzing your symptoms..."):
                # Initialize knowledge base and analyzer
                kb = MedicalKnowledgeBase()
                analyzer = SymptomAnalyzer(kb)

                # Perform analysis
                result = analyzer.analyze(symptoms)

                # Store result
                st.session_state.last_result = result

                # Add to history
                add_to_history(result)

            # Render results
            st.markdown("<hr style='border-color: #e5e7eb; margin: 2rem 0;'>", unsafe_allow_html=True)
            st.markdown("""
            <div style="text-align: center; margin-bottom: 1.5rem;">
                <h2 style="color: #0d7377;">📊 Analysis Results</h2>
                <p style="color: #6b7280;">Analysis completed at {}</p>
            </div>
            """.format(result.timestamp), unsafe_allow_html=True)

            render_analysis_results(result)

    # Show previous result if exists
    elif st.session_state.last_result is not None:
        st.markdown("<hr style='border-color: #e5e7eb; margin: 2rem 0;'>", unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <h2 style="color: #0d7377;">📊 Previous Analysis</h2>
            <p style="color: #6b7280;">Showing your most recent analysis</p>
        </div>
        """, unsafe_allow_html=True)
        render_analysis_results(st.session_state.last_result)

    # Sample symptoms section
    st.markdown("<hr style='border-color: #e5e7eb; margin: 2rem 0;'>", unsafe_allow_html=True)
    st.markdown("""
    <div style="text-align: center; margin-bottom: 1rem;">
        <h3 style="color: #1f2937;">🧪 Try These Examples</h3>
        <p style="color: #6b7280;">Click to copy these example symptoms for testing</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    examples = [
        ("🤧 Common Cold", "I have a runny nose, sneezing, mild cough, and a sore throat. I also feel a bit congested and have watery eyes."),
        ("🤕 Migraine", "I have a severe throbbing headache on one side of my head. I am sensitive to light and sound, and I feel nauseous."),
        ("🫁 Pneumonia", "I have a persistent cough with phlegm, fever, chills, and chest pain when I breathe. I feel very tired and short of breath."),
    ]

    for i, (title, text) in enumerate(examples):
        with [col1, col2, col3][i]:
            st.markdown(f"""
            <div style="background: white; border-radius: 12px; padding: 1rem; border: 1px solid #e5e7eb; margin-bottom: 0.5rem;">
                <p style="font-weight: 600; color: #0d7377; margin: 0 0 0.5rem 0;">{title}</p>
                <p style="color: #6b7280; font-size: 0.85rem; margin: 0;">{text[:80]}...</p>
            </div>
            """, unsafe_allow_html=True)
            if st.button(f"Use Example {i+1}", key=f"example_{i}"):
                st.session_state["symptom_input"] = text
                st.rerun()

    # Footer
    render_footer()


# Run the application
if __name__ == "__main__":
    main()
