#!/bin/bash

# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║                      🔗 YoriFile Webhook Setter                              ║
# ║                        Ultimate File Store Solution                         ║
# ╚══════════════════════════════════════════════════════════════════════════════╝

echo "🔗 YoriFile Webhook Setter"
echo "=========================="

# Load environment variables
if [ -f .env ]; then
    export $(cat .env | grep -v '^#' | xargs)
fi

# Check if BOT_TOKEN is set
if [ -z "$BOT_TOKEN" ] || [ "$BOT_TOKEN" = "your_bot_token_here" ]; then
    echo "❌ BOT_TOKEN not set!"
    echo "Please set BOT_TOKEN in your .env file"
    exit 1
fi

# Check if WEBHOOK_URL is set
if [ -z "$WEBHOOK_URL" ] || [ "$WEBHOOK_URL" = "https://your-vercel-app.vercel.app" ]; then
    echo "❌ WEBHOOK_URL not set!"
    echo "Please set WEBHOOK_URL in your .env file"
    exit 1
fi

echo "📋 Configuration:"
echo "   Bot Token: ${BOT_TOKEN:0:10}..."
echo "   Webhook URL: $WEBHOOK_URL"
echo ""

# Set webhook
echo "🔄 Setting webhook..."
response=$(curl -s -X POST "https://api.telegram.org/bot$BOT_TOKEN/setWebhook" \
    -d "url=$WEBHOOK_URL/webhook" \
    -d "max_connections=100" \
    -d "allowed_updates=message,callback_query")

echo "Response: $response"

if echo "$response" | grep -q '"ok":true'; then
    echo ""
    echo "✅ Webhook set successfully!"
    
    # Get webhook info
    echo ""
    echo "📋 Webhook Info:"
    info=$(curl -s "https://api.telegram.org/bot$BOT_TOKEN/getWebhookInfo")
    echo "$info" | python3 -c "
import json, sys
data = json.load(sys.stdin)
result = data.get('result', {})
print(f\"   URL: {result.get('url', 'N/A')}\")
print(f\"   Has Custom Certificate: {result.get('has_custom_certificate', False)}\")
print(f\"   Pending Updates: {result.get('pending_update_count', 0)}\")
print(f\"   Last Error Date: {result.get('last_error_date', 'N/A')}\")
if result.get('last_error_message'):
    print(f\"   Last Error: {result.get('last_error_message')}\")
"
else
    echo ""
    echo "❌ Failed to set webhook!"
    echo "Please check your BOT_TOKEN and WEBHOOK_URL"
fi

echo ""
echo "🎯 YoriFile Bot is ready!"
echo "Contact @YorichiiPrime for support"