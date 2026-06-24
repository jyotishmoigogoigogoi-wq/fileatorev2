#!/bin/bash

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║                       🎯 YoriFile Bot Setup Script                           ║
# ║                        Ultimate File Store Solution                         ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

echo "🎯 YoriFile Bot Setup Script"
echo "============================"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python version
echo -e "${YELLOW}Checking Python version...${NC}"
python3 --version || { echo -e "${RED}Python 3 not found!${NC}"; exit 1; }

# Create virtual environment
echo -e "${YELLOW}Creating virtual environment...${NC}"
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo -e "${YELLOW}Installing dependencies...${NC}"
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file...${NC}"
    cp .env.example .env
    echo -e "${GREEN}.env file created!${NC}"
    echo -e "${YELLOW}Please edit .env and add your credentials.${NC}"
else
    echo -e "${GREEN}.env file already exists.${NC}"
fi

# Test MongoDB connection
echo -e "${YELLOW}Testing MongoDB connection...${NC}"
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()
from pymongo import MongoClient
try:
    client = MongoClient(os.getenv('MONGODB_URI'), serverSelectionTimeoutMS=5000)
    client.admin.command('ping')
    print('✅ MongoDB connection successful!')
except Exception as e:
    print(f'⚠️ MongoDB connection failed: {e}')
    print('Please check your MONGODB_URI in .env')
"

# Test bot token
echo -e "${YELLOW}Testing bot token...${NC}"
python3 -c "
import os
from dotenv import load_dotenv
load_dotenv()
import requests
token = os.getenv('BOT_TOKEN')
if token and token != 'your_bot_token_here':
    try:
        response = requests.get(f'https://api.telegram.org/bot{token}/getMe')
        if response.json().get('ok'):
            print('✅ Bot token valid!')
            print(f'Bot name: {response.json().get(\"result\", {}).get(\"first_name\")}')
        else:
            print('⚠️ Invalid bot token')
    except Exception as e:
        print(f'⚠️ Error testing token: {e}')
else:
    print('⚠️ Please set BOT_TOKEN in .env')
"

echo ""
echo "============================"
echo -e "${GREEN}Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Edit .env with your credentials"
echo "2. Deploy to Vercel: vercel --prod"
echo "3. Set webhook: curl -X POST 'https://api.telegram.org/bot<TOKEN>/setWebhook?url=<VERCEL_URL>/webhook'"
echo ""
echo -e "Need help? Contact ${YELLOW}@YorichiiPrime${NC}"
echo ""

# Create vercel.json if it doesn't exist
if [ ! -f vercel.json ]; then
    echo -e "${YELLOW}Creating vercel.json...${NC}"
    cat > vercel.json << 'EOF'
{
  "version": 2,
  "builds": [
    {
      "src": "api/webhook.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/webhook.py"
    }
  ],
  "functions": {
    "api/webhook.py": {
      "memory": 1024,
      "maxDuration": 10
    }
  }
}
EOF
    echo -e "${GREEN}vercel.json created!${NC}"
fi