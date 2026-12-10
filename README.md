# 🌱 AI-Based Brinjal Disease Detection with Multilingual Support

An AI-powered mobile application designed to identify brinjal (eggplant) leaf diseases using deep learning and provide farmers with accessible disease information, treatment suggestions, and preventive guidance in English and Tamil.

## 📌 Project Overview

Brinjal is one of the important vegetable crops cultivated in India. However, diseases affecting brinjal plants can reduce crop quality and yield, particularly when symptoms are not identified at an early stage.

This project introduces an AI-based disease detection system that analyses images of brinjal leaves and predicts the associated disease using a hybrid deep learning approach.

The application combines image-based disease detection with a multilingual AI chatbot to help users understand the detected disease and receive relevant agricultural guidance.

## ✨ Key Features

- **AI-Based Disease Detection:** Identifies brinjal leaf diseases from images.
- **Hybrid Deep Learning Model:** Combines EfficientNet-B0 and Swin Transformer using soft voting.
- **Camera and Gallery Support:** Capture a leaf image directly or upload an existing image.
- **Prediction Confidence:** Displays the confidence score associated with the prediction.
- **Multilingual Support:** Provides assistance in English and Tamil.
- **AI-Powered Chatbot:** Answers questions related to disease symptoms, causes, treatments, and prevention.
- **Mobile Application:** User-friendly application developed using Flutter.
- **Agricultural Guidance:** Helps users understand possible disease management approaches.

## 🧠 Deep Learning Architecture

The project uses an ensemble of two deep learning architectures:

### 1. EfficientNet-B0
EfficientNet-B0 is used to extract meaningful visual features from brinjal leaf images while maintaining computational efficiency.

### 2. Swin Transformer
Swin Transformer captures visual patterns and contextual information using its hierarchical attention mechanism.

### 3. Ensemble Model – Soft Voting

The predictions from both models are combined using soft voting, where their probability outputs are averaged to obtain the final prediction.

**Reported model performance:**

| Model | Accuracy |
|---|---:|
| EfficientNet-B0 | 99.45% |
| Swin Transformer | 98.14% |
| Ensemble Model | **99.68%** |

*These are the reported experimental results from the project.*

## 📊 Dataset and Preprocessing

The dataset is divided into three subsets:

- Training: 70%
- Validation: 15%
- Testing: 15%

Image preprocessing includes:

- Resizing images to 224 × 224 pixels.
- ImageNet normalization.
- Training-time augmentation where applicable.

The dataset is used to train and evaluate the individual models and the final ensemble architecture.

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Mobile Application | Flutter |
| Programming Language | Python, Dart |
| Deep Learning | PyTorch |
| Image Classification | EfficientNet-B0 |
| Vision Transformer | Swin Transformer |
| Ensemble Technique | Soft Voting |
| AI Chatbot | Groq API / LLM integration |
| Supported Languages | English and Tamil |

## 🏗️ System Workflow

1. The user captures a brinjal leaf image using the mobile camera or selects an image from the gallery.
2. The image is processed and passed to the disease detection model.
3. EfficientNet-B0 and Swin Transformer generate prediction probabilities.
4. The ensemble model combines both predictions.
5. The application displays the predicted disease and confidence score.
6. The user can interact with the AI chatbot to understand the disease and receive treatment and prevention guidance.
7. Chatbot responses are available in English and Tamil.

## 📁 Project Structure

```text
Al-Based-System-for-Brinjal-Disease-Detection/
│
├── backend/
│   └── Backend implementation
│
├── mobile/
│   └── Flutter mobile application
│
├── .env.example
├── .gitignore
├── SETUP_GUIDE.md
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Pawan-885/Al-Based-System-for-Brinjal-Disease-Detection-with-Multilingual-Support-Platform.git

cd Al-Based-System-for-Brinjal-Disease-Detection-with-Multilingual-Support-Platform
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Install the dependencies listed in the project's requirements file.

Configure the required environment variables using the provided `.env.example` file.

### 3. Configure the AI Chatbot

The chatbot supports external LLM API integration.

Available configuration options include:

- Groq API
- OpenAI API
- Google Gemini API

Create a `.env` file and configure at least one API key:

```env
GROQ_API_KEY=your_groq_api_key
OPENAI_API_KEY=your_openai_api_key
GEMINI_API_KEY=your_gemini_api_key
```

Keep API keys private. Never commit your actual `.env` file to GitHub.

Refer to [SETUP_GUIDE.md](SETUP_GUIDE.md) for detailed chatbot configuration instructions.

### 4. Mobile Application Setup

Navigate to the mobile directory:

```bash
cd mobile
```

Install the Flutter dependencies:

```bash
flutter pub get
```

Configure the backend connection as required by the application.

Run the application:

```bash
flutter run
```

*Note: Ensure the backend service is running and the mobile application is configured with the correct backend URL.*

## 🌍 Multilingual AI Assistance

The integrated chatbot provides agricultural assistance in English and Tamil.

Users can ask questions about:

- Disease symptoms and identification.
- Possible causes of infection.
- Treatment recommendations.
- Disease prevention techniques.
- General plant health and cultivation guidance.

The chatbot uses an LLM API integration and includes a fallback response mechanism when external AI services are unavailable.

## 🎯 Project Objectives

- Develop an automated system for brinjal leaf disease detection.
- Improve prediction performance through hybrid deep learning.
- Make disease information accessible through a mobile application.
- Provide agricultural guidance in regional languages.
- Support early awareness of plant diseases and their management.

## 🔮 Future Enhancements

- Expand the dataset to cover additional brinjal diseases.
- Improve model generalization across different lighting and environmental conditions.
- Introduce offline disease detection capabilities.
- Extend multilingual support to additional Indian languages.
- Integrate more comprehensive agricultural knowledge resources.
- Conduct field-level testing with farmers.

## 👨‍💻 Contributors

Developed as an academic project focused on deep learning, computer vision, and multilingual agricultural assistance.

## 📄 Note

This repository may contain libraries, packages, code or resources developed by third parties. All rights belong to their respective owners. This repository is intended for educational and research purposes only. Some portions of the code may have been developed with assistance of AI tools.

---

**Making AI-powered agricultural assistance more accessible through intelligent disease detection and multilingual support.** 🌱
