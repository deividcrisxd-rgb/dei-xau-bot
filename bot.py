from flask import Flask, request
import requests
import os

app = Flask(__name__)

TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")

def enviar(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    requests.post(url, json={"chat_id": CHAT_ID, "text": mensaje})

@app.route('/webhook', methods=['POST'])
def webhook():
    data = request.json
    tipo = data.get("tipo", "señal")
    if tipo == "señal":
        direccion = data.get("direccion", "SELL")
        entry = float(data.get("entry", 0))
        if direccion == "SELL":
            sl = entry + 30
            tp1 = entry - 60
            tp2 = entry - 120
            tp3 = entry - 180
            tp4 = entry - 300
        else:
            sl = entry - 30
            tp1 = entry + 60
            tp2 = entry + 120
            tp3 = entry + 180
            tp4 = entry + 300
        emoji = "🔴" if direccion == "SELL" else "🟢"
        mensaje = f"""{emoji} XAUUSD {direccion} - 15m

SL: {sl}
Entrar: {entry}
TP1: {tp1}
TP2: {tp2}
TP3: {tp3}
TP4: {tp4}"""
        enviar(mensaje)
    elif tipo == "tp":
        tp = data.get("tp", "TP1")
        direccion = data.get("direccion", "")
        enviar(f"✅ {tp} alcanzado en XAUUSD {direccion} 🔥")
    elif tipo == "sl":
        enviar(f"❌ SL tocado en XAUUSD. Sin problema, siguiente operación.")
    return "OK", 200

@app.route('/')
def home():
    return "Bot Dei XAU activo"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
