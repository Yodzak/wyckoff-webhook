"""
╔═══════════════════════════════════════════════════════════════════════╗
║  WYCKOFF RCC - SIMPLE WEBHOOK SERVER v1.0                            ║
║  Version ultra-simple pour déploiement rapide                        ║
╚═══════════════════════════════════════════════════════════════════════╝
"""

import os
from flask import Flask, request, jsonify
import requests

app = Flask(__name__)

# Configuration Telegram (inchangée)
TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '8532778433:AAGqigsHdtS9RGwQ7CBY6TyNNO6tdCNL8w8')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '405252735')

def send_telegram(message):
    """Envoie un message sur Telegram"""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        'chat_id': TELEGRAM_CHAT_ID,
        'text': message,
        'parse_mode': 'HTML'
    }
    try:
        requests.post(url, json=payload, timeout=10)
        return True
    except:
        return False

def format_signal(data):
    """Formate le signal pour Telegram"""
    symbol = data.get('symbol', 'EURUSD')
    direction = data.get('direction', '').upper()
    price = float(data.get('price', 0))
    atr = float(data.get('atr', 0.001))
    timeframe = data.get('timeframe', 'M5')

    # Déterminer direction
    if 'BUY' in direction or 'LONG' in direction or 'ACHAT' in direction:
        dir_text = "ACHAT 🟢"
        dir_icon = "📈"
        sl = price - (atr * 2.0)
        tp = price + (atr * 3.0)
    else:
        dir_text = "VENTE 🔴"
        dir_icon = "📉"
        sl = price + (atr * 2.0)
        tp = price - (atr * 3.0)

    from datetime import datetime
    return f"""🎯 <b>Signal Wyckoff RCC - {dir_text}</b>

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

{dir_icon} <b>Symbole:</b> {symbol}
📊 <b>Timeframe:</b> {timeframe}

{dir_icon} <b>Entry:</b> {price:.5f}
📍 <b>Stop Loss:</b> {sl:.5f} ({(abs(price-sl)*10000):.0f} pips)
🎯 <b>Take Profit:</b> {tp:.5f} ({(abs(tp-price)*10000):.0f} pips)
📊 <b>Ratio R/R:</b> 1:3

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⏰ <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📡 <b>Source:</b> TradingView Alert

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚡ <b>Règles de sortie:</b>
• TP Partiel à 1.5x → 50% position
• Break-Even après 1x risque
• Trailing Stop après 1.5x risque

⚠️ <b>Risk max: 1.5% par trade</b>

🔔 Signal envoyé automatiquement"""

@app.route('/')
def index():
    return jsonify({
        'status': 'online',
        'service': 'Wyckoff RCC Webhook',
        'endpoints': ['/webhook', '/health']
    })

@app.route('/health')
def health():
    return jsonify({'status': 'ok'})

@app.route('/webhook', methods=['POST'])
def webhook():
    """Réception des alertes TradingView"""
    try:
        data = request.get_json()
        print(f"Signal reçu: {data}")

        message = format_signal(data)
        send_telegram(message)

        return jsonify({'status': 'success'})
    except Exception as e:
        print(f"Erreur: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

if __name__ == '__main__':
    print("="*50)
    print("🎯 WYCKOFF RCC WEBHOOK SERVER")
    print("="*50)
    print("Serveur prêt!")
    print("URL Webhook: /webhook")
    app.run(host='0.0.0.0', port=5000)
