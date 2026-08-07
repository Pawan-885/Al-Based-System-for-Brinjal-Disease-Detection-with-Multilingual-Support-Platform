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
    "Not Brinjal",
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
    "Not Brinjal": {
        "severity": "none",
        "description": "This is not a brinjal plant or unrecognizable image",
        "tamil": "இது ஒரு பிரஞ்சல் செடி அல்ல அல்லது அங்கீகரிக்க முடியாத படம்",
        "treatment": "Please upload an image of a brinjal plant or leaf",
        "tamil_treatment": "பிரஞ்சல் செடி அல்லது இலையின் படத்தை பதிவேற்றவும்",
        "prevention": "Ensure clear and well-lit images of actual brinjal plants"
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
            num_classes=len(DISEASE_CLASSES)  # 11 classes
        )

        model1.load_state_dict(
            torch.load(
                "/Users/pawan/Documents/brinjal-disease-detection/backend/models/model1.pth",
                map_location=device
            )
        )
        print("✅ Model 1 loaded (11 classes)")

        # ✅ Model 2: Swin Transformer
        model2 = timm.create_model(
            "swin_tiny_patch4_window7_224",
            pretrained=False,
            num_classes=len(DISEASE_CLASSES)  # 11 classes
        )

        model2.load_state_dict(
            torch.load(
                "/Users/pawan/Documents/brinjal-disease-detection/backend/models/model2.pth",
                map_location=device
            )
        )
        print("✅ Model 2 loaded (11 classes)")

        model1.to(device).eval()
        model2.to(device).eval()

        print("✅ EfficientNet-B0 and Swin Transformer loaded successfully with 11 classes")

    except Exception as e:
        print(f"❌ Error loading models: {e}")

def ensemble_predict(image_tensor, confidence_threshold=0.35):
    """
    Perform ensemble prediction using both models with confidence validation.
    Rejects images with low overall confidence or when models disagree significantly.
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
        
        final_pred_val = final_pred.item()
        final_conf_val = final_conf.item()
        predicted_disease = DISEASE_CLASSES[final_pred_val]
        
        # Check if prediction is "Not Brinjal" with high confidence
        if predicted_disease == "Not Brinjal" and final_conf_val > 0.60:
            return {
                "disease": "not brinjal",
                "confidence": round(final_conf_val * 100, 2),
                "message": "This is not a brinjal plant. Please upload a clear image of a brinjal leaf or fruit.",
                "is_valid_brinjal": False,
                "model1_confidence": round(conf1.item() * 100, 2),
                "model2_confidence": round(conf2.item() * 100, 2),
            }
        
        # Check if models drastically disagree (possible non-brinjal)
        model_disagreement = abs(pred1.item() - pred2.item())
        if model_disagreement >= 5 and final_conf_val < 0.45:
            return {
                "disease": "not brinjal",
                "confidence": round(final_conf_val * 100, 2),
                "message": "Image is unclear or not a brinjal plant. Please upload a clearer image.",
                "is_valid_brinjal": False,
                "model1_confidence": round(conf1.item() * 100, 2),
                "model2_confidence": round(conf2.item() * 100, 2),
            }
        
        # Very low confidence on any prediction
        if final_conf_val < confidence_threshold:
            return {
                "disease": "not brinjal",
                "confidence": round(final_conf_val * 100, 2),
                "message": "Image quality too low or not a brinjal plant. Please upload a clearer image.",
                "is_valid_brinjal": False,
                "model1_confidence": round(conf1.item() * 100, 2),
                "model2_confidence": round(conf2.item() * 100, 2),
            }
        
        return {
            "disease": predicted_disease,
            "confidence": round(final_conf_val * 100, 2),
            "is_valid_brinjal": True,
            "model1_confidence": round(conf1.item() * 100, 2),
            "model2_confidence": round(conf2.item() * 100, 2),
        }

def get_llama_response(message: str, language: str, disease: str, context: str = ""):
    """
    Get response from Llama model
    You can use Ollama locally or an API service like Groq
    """
    
    import os
    
    # Using Groq API (faster, cloud-based)
    # Set GROQ_API_KEY environment variable for security
    groq_api_key = os.getenv("GROQ_API_KEY")
    
    if groq_api_key:
        try:
            response = requests.post(
                'https://api.groq.com/openai/v1/chat/completions',
                headers={
                    'Authorization': f'Bearer {groq_api_key}',
                    'Content-Type': 'application/json'
                },
                json={
                    'model': 'llama-3.1-70b-versatile',
                    'messages': [
                        {'role': 'system', 'content': f'You are an agricultural AI assistant specializing in brinjal disease management. The plant has {disease}. Respond in {'Tamil' if language == 'tamil' else 'English'}. Be concise and practical.'},
                        {'role': 'user', 'content': message}
                    ]
                },
                timeout=10
            )
            if response.status_code == 200:
                return response.json()['choices'][0]['message']['content']
        except Exception as e:
            print(f"⚠️ Groq API error: {e}")
    
    # Fallback: Enhanced rule-based responses
    info = DISEASE_INFO[disease]
    msg_lower = message.lower()
    
    if language == "tamil":
        # Greetings/casual conversation
        if any(word in msg_lower for word in ['hello', 'hi', 'hai', 'hey', 'thanks']):
            return f"👋 வணக்கம்! நான் உனக்கு {disease} பற்றி உதவ முடியும். என்னிடம் கேளுங்கள்:\n\n🔧 சிகிச்சை\n🛡️ தடுக்கம்\n⚠️ கடுமையின் அளவு\n🔍 அறிகுறிகள்"
        
        # Treatment/cure questions
        if any(word in msg_lower for word in ['treat', 'cure', 'தீர்வு', 'சிகிச்சை', 'செய்ய', 'உதவி', 'மருந்து']):
            return f"🔧 {disease} - சிகிச்சை பদ்ধதி:\n{info['tamil_treatment']}\n\n⏰ டिप்पणी: প্রতি 5-7 দিনে পুনরাবৃত্তি করুন এবং উন্নতি পর্যবেক্ষণ করুন।"
        
        # Prevention questions
        elif any(word in msg_lower for word in ['prevent', 'தடுக்க', 'தவிர்க்க', 'முன்னெச்சரிக்கை', 'பாதுகாப்பு']):
            return f"🛡️ {disease} தটுக్ कण:\n{info.get('prevention', 'வழக்கமான பராமரிப்பு மற்றும் கண்காணிப்பு அவசியம்')}.\n\n✅ தினசரி கண்காணிப்பு மேற்கொள்ளுங்கள்."
        
        # Severity/seriousness questions
        elif any(word in msg_lower for word in ['serious', 'கடுமையான', 'ம்க்ங்கம்', 'பலம்', 'அபாயம்']):
            severity_msg = 'உடனடி조치 தேவை!' if info['severity'] in ['high', 'critical'] else 'முறையான பராமரிப்பு மூலம் நிர்வహிக்க முடியும்.'
            return f"⚠️ {disease} - கு தீவிரம்: {info['severity']}\n{severity_msg}\n{info['tamil_treatment']}"
        
        # Symptoms/identification
        elif any(word in msg_lower for word in ['what', 'என்ன', 'கறிக்க', 'அறிய', 'படம்', 'தெரிய', 'symptom']):
            return f"🔍 {disease} - அறிகுறிகள்:\n{info['tamil']}\n\nநீங்கள் முறையான சிகிச்சை பற்றி அறிய விரும்பினால் கேளுங்கள்."
        
        # Default - provide comprehensive info
        else:
            return f"ℹ️ {disease} பற்றிய தகவல்:\n{info['tamil']}\n\n💊 சிகிச்சை: {info['tamil_treatment']}\n\nமேலும் உதவிக்கு சிகிச்சை, தடுக்கம் அல்لاదி பற்றி கேளுங்கள்."
    
    else:  # English
        # Greetings/casual conversation
        if any(word in msg_lower for word in ['hello', 'hi', 'hai', 'hey', 'thanks', 'thank you', 'okay', 'ok', 'good']):
            return f"👋 Hello! I can help you with {disease}. Ask me about:\n\n🔧 Treatment\n🛡️ Prevention\n⚠️ Severity level\n🔍 Symptoms/Identification\n\nWhat would you like to know?"
        
        # Treatment/cure questions
        if any(word in msg_lower for word in ['treat', 'cure', 'how to', 'help', 'fix', 'manage', 'control', 'medicine', 'remedy']):
            return f"🔧 Treatment for {disease}:\n{info['treatment']}\n\n⏰ Repeat every 5-7 days and monitor plant recovery. Ensure consistent care."
        
        # Prevention questions
        elif any(word in msg_lower for word in ['prevent', 'avoid', 'stop', 'prevention', 'protect', 'reduce chance']):
            return f"🛡️ Prevention measures for {disease}:\n{info.get('prevention', 'Regular monitoring and proper care are essential')}.\n\n✅ Monitor plants daily and maintain proper hygiene."
        
        # Severity/seriousness questions
        elif any(word in msg_lower for word in ['serious', 'bad', 'danger', 'severe', 'critical', 'how bad', 'level']):
            severity_msg = 'Immediate action required!' if info['severity'] in ['high', 'critical'] else 'Can be managed with proper care.'
            return f"⚠️ {disease} - Severity Level: {info['severity'].upper()}\n{severity_msg}\n\n📋 Recommended treatment: {info['treatment']}"
        
        # Symptoms/identification
        elif any(word in msg_lower for word in ['what', 'symptom', 'sign', 'look like', 'identify', 'appearance', 'how to identify']):
            return f"🔍 What is {disease}?\n{info['description']}\n\n{info['tamil']} (Tamil)\n\nAsk about treatment or prevention methods for more help!"
        
        # Default - provide comprehensive info
        else:
            return f"ℹ️ Information on {disease}:\n{info['description']}\n\n💊 Treatment: {info['treatment']}\n\n🔗 Ask about: treatment, prevention, severity, or symptoms for specific guidance."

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
        
        # Add disease information only if valid brinjal and not "not brinjal"
        disease = prediction["disease"]
        if prediction.get("is_valid_brinjal", True) and disease != "not brinjal":
            prediction["info"] = DISEASE_INFO[disease]
        elif disease == "not brinjal":
            prediction["info"] = DISEASE_INFO.get("Not Brinjal", {})
        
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
        # Map "not brinjal" back to "Not Brinjal" for disease info lookup
        disease_for_lookup = "Not Brinjal" if request.disease == "not brinjal" else request.disease
        
        response = get_llama_response(
            message=request.message,
            language=request.language,
            disease=disease_for_lookup,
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