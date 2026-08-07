#!/bin/bash
# 🌾 Brinjal Disease Detection - Quick Start LLM Setup
# This script helps you set up the AI chatbot

echo "🚀 Setting up Brinjal Disease Detection Chatbot"
echo "================================================"
echo ""

# Check if in correct directory
if [ ! -f "main.py" ]; then
    echo "❌ Please run this script from the backend directory:"
    echo "   cd /Users/pawan/Documents/brinjal-disease-detection/backend"
    exit 1
fi

echo "✅ Found main.py"
echo ""

# Offer API choices
echo "Choose an API for your chatbot:"
echo "1️⃣  Groq (Free, Fast) - RECOMMENDED"
echo "2️⃣  OpenAI (ChatGPT)"
echo "3️⃣  Google Gemini (Free, Powerful)"
echo ""

read -p "Enter your choice (1-3): " choice

case $choice in
    1)
        echo ""
        echo "📝 Groq Setup Instructions:"
        echo "1. Go to: https://console.groq.com/"
        echo "2. Sign up for free"
        echo "3. Create API Key"
        echo "4. Copy your API key"
        echo ""
        read -p "Paste your GROQ API key: " api_key
        echo "GROQ_API_KEY=$api_key" > .env
        echo "✅ .env file created with Groq API key"
        ;;
    2)
        echo ""
        echo "📝 OpenAI Setup Instructions:"
        echo "1. Go to: https://platform.openai.com/api-keys"
        echo "2. Sign up and add payment method"
        echo "3. Create API Key"
        echo "4. Copy your API key"
        echo ""
        read -p "Paste your OPENAI API key: " api_key
        echo "OPENAI_API_KEY=$api_key" > .env
        echo "✅ .env file created with OpenAI API key"
        ;;
    3)
        echo ""
        echo "📝 Google Gemini Setup Instructions:"
        echo "1. Go to: https://makersuite.google.com/app/apikey"
        echo "2. Sign in with Google"
        echo "3. Create API Key"
        echo "4. Copy your API key"
        echo ""
        read -p "Paste your GEMINI API key: " api_key
        echo "GEMINI_API_KEY=$api_key" > .env
        echo "✅ .env file created with Gemini API key"
        ;;
    *)
        echo "❌ Invalid choice. Using fallback (rule-based responses)"
        ;;
esac

echo ""
echo "📦 Installing dependencies..."
pip install -r requirements.txt

echo ""
echo "✅ Setup complete!"
echo ""
echo "🚀 Start your server:"
echo "   python main.py"
echo ""
echo "📱 The API will be available at:"
echo "   http://localhost:8000"
echo ""
echo "💬 Test the chatbot at:"
echo "   POST http://localhost:8000/chat"
echo ""
echo "📚 For more details, see SETUP_GUIDE.md"
