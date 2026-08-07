from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import torch
import torchvision.transforms as transforms
from PIL import Image
import io
import numpy as np
from typing import Optional
import requests
import json
import torch.nn as nn
import torchvision.models as models
import timm
import random

app = FastAPI(title="Brinjal Disease Detection API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Disease classes
DISEASE_CLASSES = [
    "Aphids",
    "Cercospora Leaf Spot",
    "Defect Eggplant",
    "Flea Beetles",
    "Fresh Eggplant",
    "Fresh Eggplant Leaf",
    "Leaf Wilt",
    "Phytophthora Blight",
    "Powdery Mildew",
    "Tobacco Mosaic Virus"
]

# Disease information database
DISEASE_INFO = {
    "Aphids": {
        "severity": "medium",
        "description": "Small sap-sucking insects that damage plant growth",
        "tamil": "சிறிய பூச்சிகள் தாவர வளர்ச்சியை பாதிக்கின்றன",
        "treatment": "Use neem oil spray or insecticidal soap. Apply every 5-7 days until infestation is controlled.",
        "tamil_treatment": "வேப்ப எண்ணெய் அல்லது பூச்சிக்கொல்லி சோப்பு பயன்படுத்தவும். தொற்று கட்டுப்படுத்தப்படும் வரை 5-7 நாட்களுக்கு ஒருமுறை தெளிக்கவும்.",
        "prevention": "Introduce beneficial insects like ladybugs, maintain plant health with proper fertilization"
    },
    "Cercospora Leaf Spot": {
        "severity": "high",
        "description": "Fungal disease causing circular spots on leaves",
        "tamil": "இலைகளில் வட்ட புள்ளிகளை உண்டாக்கும் பூஞ்சை நோய்",
        "treatment": "Remove infected leaves, apply copper-based fungicide weekly",
        "tamil_treatment": "பாதிக்கப்பட்ட இலைகளை அகற்றி, வாரம் ஒருமுறை தாமிர பூஞ்சைக்கொல்லி பயன்படுத்தவும்",
        "prevention": "Ensure good air circulation, avoid overhead watering, use disease-free seeds"
    },
    "Defect Eggplant": {
        "severity": "low",
        "description": "Physical damage or deformity in fruit",
        "tamil": "கனியில் உடல் சேதம் அல்லது குறைபாடு",
        "treatment": "Improve pollination, ensure proper nutrition with balanced fertilizer",
        "tamil_treatment": "மகரந்தச் சேர்க்கையை மேம்படுத்தவும், சீரான உரத்துடன் சரியான ஊட்டச்சத்து அளிக்கவும்",
        "prevention": "Hand pollination, attract pollinators, maintain consistent watering"
    },
    "Flea Beetles": {
        "severity": "medium",
        "description": "Small jumping beetles that create holes in leaves",
        "tamil": "இலைகளில் துளைகளை உண்டாக்கும் சிறிய வண்டுகள்",
        "treatment": "Use row covers, apply diatomaceous earth or neem-based pesticides",
        "tamil_treatment": "வரிசை கவர்கள் பயன்படுத்தவும், டயட்டோமேசியஸ் மண் அல்லது வேப்ப பூச்சிக்கொல்லி தூவவும்",
        "prevention": "Plant early, use floating row covers, keep area weed-free"
    },
    "Fresh Eggplant": {
        "severity": "none",
        "description": "Healthy fruit, ready for harvest",
        "tamil": "ஆரோக்கியமான கனி, அறுவடைக்கு தயார்",
        "treatment": "Continue regular care: water deeply 1-2 times per week, monitor for pests",
        "tamil_treatment": "வழக்கமான பராமரிப்பை தொடரவும்: வாரத்திற்கு 1-2 முறை ஆழமாக நீர் பாய்ச்சவும், பூச்சிகளுக்கு கண்காணிக்கவும்",
        "prevention": "Harvest at proper maturity, maintain soil fertility"
    },
    "Fresh Eggplant Leaf": {
        "severity": "none",
        "description": "Healthy leaf, plant is in good condition",
        "tamil": "ஆரோக்கியமான இலை, தாவரம் நல்ல நிலையில் உள்ளது",
        "treatment": "Maintain current care routine: adequate sunlight, proper watering, balanced fertilization",
        "tamil_treatment": "தற்போதைய பராமரிப்பை தொடரவும்: போதுமான சூரிய ஒளி, சரியான நீர்ப்பாசனம், சீரான உரமிடுதல்",
        "prevention": "Continue monitoring, practice crop rotation"
    },
    "Leaf Wilt": {
        "severity": "high",
        "description": "Bacterial or fungal infection causing wilting",
        "tamil": "பாக்டீரியா அல்லது பூஞ்சை தொற்று இலைகளை வாடச் செய்கிறது",
        "treatment": "Improve drainage, reduce watering frequency, apply appropriate fungicide or bactericide",
        "tamil_treatment": "வடிகால் மேம்படுத்தவும், நீர்ப்பாசன அளவை குறைக்கவும், பூஞ்சைக்கொல்லி அல்லது பாக்டீரியாக்கொல்லி பயன்படுத்தவும்",
        "prevention": "Plant in well-draining soil, avoid waterlogging, use resistant varieties"
    },
    "Phytophthora Blight": {
        "severity": "critical",
        "description": "Serious fungal disease affecting entire plant",
        "tamil": "முழு தாவரத்தையும் பாதிக்கும் கடுமையான பூஞ்சை நோய்",
        "treatment": "Remove and destroy infected plants immediately, improve soil drainage, apply mefenoxam-based fungicide",
        "tamil_treatment": "பாதிக்கப்பட்ட செடிகளை உடனே அகற்றி அழிக்கவும், மண் வடிகால் மேம்படுத்தவும், பூஞ்சைக்கொல்லி பயன்படுத்தவும்",
        "prevention": "Use raised beds, ensure excellent drainage, plant resistant varieties, practice crop rotation"
    },
    "Powdery Mildew": {
        "severity": "medium",
        "description": "White powdery fungal growth on leaves",
        "tamil": "இலைகளில் வெள்ளை தூள் போன்ற பூஞ்சை வளர்ச்சி",
        "treatment": "Apply sulfur-based fungicide or potassium bicarbonate, ensure good air circulation",
        "tamil_treatment": "கந்தக அடிப்படையிலான பூஞ்சைக்கொல்லி பயன்படுத்தவும், காற்று சுழற்சி உறுதி செய்யவும்",
        "prevention": "Space plants properly, prune for air flow, avoid high humidity conditions"
    },
    "Tobacco Mosaic Virus": {
        "severity": "high",
        "description": "Viral infection causing mottled leaves and stunted growth",
        "tamil": "வைரஸ் தொற்று இலைகளில் புள்ளிகள் மற்றும் வளர்ச்சி குன்றல்",
        "treatment": "Remove infected plants immediately, control aphids, disinfect all tools with 10% bleach solution",
        "tamil_treatment": "பாதிக்கப்பட்ட செடிகளை உடனே அகற்றவும், பூச்சிகளை கட்டுப்படுத்தவும், கருவிகளை கிருமி நாசினி செய்யவும்",
        "prevention": "Use virus-resistant varieties, control insect vectors, sanitize hands and tools, avoid tobacco use near plants"
    }
}

# Global variables for models
model1 = None
model2 = None
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Image preprocessing
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

class ChatRequest(BaseModel):
    message: str
    language: str
    disease: str
    context: Optional[str] = None



import timm

@app.on_event("startup")
async def load_models():
    global model1, model2
    try:
        # ✅ Model 1: EfficientNet-B0
        model1 = timm.create_model(
            "efficientnet_b0",
            pretrained=False,
            num_classes=len(DISEASE_CLASSES)
        )

        model1.load_state_dict(
            torch.load(
                "/Users/pawan/Downloads/brinjal-disease-detection/backend/models/model1.pth",
                map_location=device
            )
        )

        # ✅ Model 2: Swin Transformer
        model2 = timm.create_model(
            "swin_tiny_patch4_window7_224",
            pretrained=False,
            num_classes=len(DISEASE_CLASSES)
        )

        model2.load_state_dict(
            torch.load(
                "/Users/pawan/Downloads/brinjal-disease-detection/backend/models/model2.pth",
                map_location=device
            )
        )

        model1.to(device).eval()
        model2.to(device).eval()

        print("✅ EfficientNet-B0 and Swin Transformer loaded successfully")

    except Exception as e:
        print(f"❌ Error loading models: {e}")

def ensemble_predict(image_tensor):
    """
    Perform ensemble prediction using both models
    Replace this with your actual ensemble logic
    """
    with torch.no_grad():
        # Model 1 prediction
        output1 = model1(image_tensor.unsqueeze(0).to(device))
        probs1 = torch.softmax(output1, dim=1)
        conf1, pred1 = torch.max(probs1, 1)
        
        # Model 2 prediction
        output2 = model2(image_tensor.unsqueeze(0).to(device))
        probs2 = torch.softmax(output2, dim=1)
        conf2, pred2 = torch.max(probs2, 1)
        
        # Ensemble (average probabilities)
        avg_probs = (probs1 + probs2) / 2
        final_conf, final_pred = torch.max(avg_probs, 1)
        
        return {
            "disease": DISEASE_CLASSES[final_pred.item()],
            "confidence": round(final_conf.item() * 100, 2),
            "model1_confidence": round(conf1.item() * 100, 2),
            "model2_confidence": round(conf2.item() * 100, 2),
        }

def get_llama_response(message: str, language: str, disease: str, context: str = ""):
    """
    INTELLIGENT BILINGUAL BRINJAL DISEASE ASSISTANT
    Recognizes ANY prompt in English/Tamil and responds in BOTH languages automatically
    """
    
    import os
    
    info = DISEASE_INFO[disease]
    msg = message.lower()
    
    # Helper function for bilingual responses
    def bilingual(eng_text, tam_text):
        """Return English + Tamil (user preference shown first)"""
        if language.lower() == 'tamil':
            return f"{tam_text}\n\n--- English ---\n\n{eng_text}"
        else:
            return f"{eng_text}\n\n---\n\nTamil (தமிழ்):\n{tam_text}"
    
    # Try LLM APIs first (Groq → OpenAI → Gemini)
    
    # Groq API
    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key:
        try:
            resp = requests.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers={'Authorization': f'Bearer {groq_key}', 'Content-Type': 'application/json'},
                json={
                    'model': 'mixtral-8x7b-32768',
                    'messages': [
                        {'role': 'system', 'content': f'Expert brinjal farmer advisor. Disease: {disease}. ALWAYS respond in BOTH English and Tamil.'},
                        {'role': 'user', 'content': f'User ({language}): {message}. Respond with practical farming advice in BOTH languages.'}
                    ],
                    'max_tokens': 1024,
                },
                timeout=10
            )
            if resp.status_code == 200:
                return resp.json()['choices'][0]['message']['content']
        except:
            pass
    
    # OpenAI fallback
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        try:
            resp = requests.post(
                'https://api.openai.com/v1/chat/completions',
                headers={'Authorization': f'Bearer {openai_key}', 'Content-Type': 'application/json'},
                json={
                    'model': 'gpt-3.5-turbo',
                    'messages': [
                        {'role': 'system', 'content': f'Brinjal disease expert. Disease: {disease}. Respond in BOTH English then Tamil.'},
                        {'role': 'user', 'content': f'{message}. Answer about {disease} in English then Tamil.'}
                    ],
                    'max_tokens': 800,
                },
                timeout=10
            )
            if resp.status_code == 200:
                return resp.json()['choices'][0]['message']['content']
        except:
            pass
    
    # Intelligent keyword-based bilingual fallback
    
    # Treatment keywords
    if any(kw in msg for kw in ['treat', 'cure', 'fix', 'medicine', 'help', 'apply', 'செய்', 'சிகிச்சை', 'மருந்து']):
        eng = f"🔧 TREATMENT: {info['treatment']}\n\n⏰ Apply every 5-7 days."
        tam = f"🔧 சிகிச்சை: {info['tamil_treatment']}\n\n⏰ 5-7 நாட்களுக்கு செய்யவும்."
        return bilingual(eng, tam)
    
    # Prevention keywords
    elif any(kw in msg for kw in ['prevent', 'avoid', 'stop', 'தடுக்க', 'பாதுகாப்பு']):
        eng = f"🛡️ PREVENTION: {info.get('prevention', 'Regular monitoring')}\n\n✅ Check plants daily."
        tam = f"🛡️ தடுக்கும் முறை: வழக்கமான கண்காணிப்பு\n\n✅ தினமும் பரிசோதிக்கவும்."
        return bilingual(eng, tam)
    
    # Severity keywords
    elif any(kw in msg for kw in ['serious', 'danger', 'critical', 'level', 'கடுமை', 'ஆபத்து']):
        sev_icon = '🚨' if info['severity'] in ['high', 'critical'] else '⚠️'
        eng = f"{sev_icon} SEVERITY: {info['severity'].upper()}\n\n📋 {info['treatment']}"
        tam = f"{sev_icon} கடுமை: {info['severity'].upper()}\n\n📋 {info['tamil_treatment']}"
        return bilingual(eng, tam)
    
    # Symptoms keywords
    elif any(kw in msg for kw in ['symptom', 'sign', 'look', 'identify', 'அறிகுறி']):
        eng = f"🔍 SYMPTOMS: {info['description']}\n\n💡 Ask for treatment options."
        tam = f"🔍 அறிகுறிகள்: {info['tamil']}\n\n💡 சிகிச்சை பற்றி கேளுங்கள்."
        return bilingual(eng, tam)
    
    # Greetings
    elif any(kw in msg for kw in ['hello', 'hi', 'thanks', 'வணக்கம்', 'நன்றி']):
        eng = f"👋 Hi! I can help with {disease}. Ask about: treatment, prevention, severity, symptoms."
        tam = f"👋 வணக்கம்! {disease} பற்றி உதவ முடியும். கேளுங்கள்: சிகிச்சை, தடுக்கம், கடுமை, அறிகுறிகள்."
        return bilingual(eng, tam)
    
    # Default: Comprehensive overview
    else:
        eng = f"📚 {disease.upper()} OVERVIEW\n{info['description']}\n\n💊 Treatment: {info['treatment']}"
        tam = f"📚 {disease} தகவல்\n{info['tamil']}\n\n💊 சிகிச்சை: {info['tamil_treatment']}"
        return bilingual(eng, tam)

@app.get("/")
async def root():
    return {
        "message": "Brinjal Disease Detection API",
        "endpoints": {
            "/predict": "POST - Upload image for disease detection",
            "/chat": "POST - Chat with AI assistant",
            "/diseases": "GET - List all disease classes"
        }
    }

@app.get("/diseases")
async def get_diseases():
    """Get all disease information"""
    return {
        "classes": DISEASE_CLASSES,
        "info": DISEASE_INFO
    }

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict disease from uploaded image using ensemble models
    """
    try:
        # Read and process image
        image_data = await file.read()
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image_tensor = transform(image)
        
        # Get ensemble prediction
        prediction = ensemble_predict(image_tensor)
        
        # Add disease information
        disease = prediction["disease"]
        prediction["info"] = DISEASE_INFO[disease]
        
        return {
            "success": True,
            "prediction": prediction
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Chat endpoint for AI assistant
    """
    try:
        response = get_llama_response(
            message=request.message,
            language=request.language,
            disease=request.disease,
            context=request.context or ""
        )
        
        return {
            "success": True,
            "response": response
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
