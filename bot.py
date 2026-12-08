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
        sl = float(data.get("sl", 0))
        tp1 = float(data.get("tp1", 0))
        tp2 = float(data.get("tp2", 0))
        tp3 = float(data.get("tp3", 0))
        tp4 = float(data.get("tp4", 0))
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
