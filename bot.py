from flask import Flask, request
import requests, os, time, threading

app = Flask(__name__)
TOKEN = os.environ.get("TOKEN")
CHAT_ID = os.environ.get("CHAT_ID")
ultima_senal = ""

def enviar(mensaje):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    try:
        requests.post(url, json={"chat_id": CHAT_ID, "text": mensaje}, timeout=10)
    except:
        pass

def ema(data, periodo):
    k = 2 / (periodo + 1)
    e = data[0]
    for p in data[1:]:
        e = p * k + e * (1 - k)
    return e

def rsi(data, periodo=14):
    ganancias, perdidas = 0, 0
    for i in range(1, periodo+1):
        d = data[i] - data[i-1]
        if d > 0: ganancias += d
        else: perdidas += -d
    if perdidas == 0: return 100
    rs = (ganancias/periodo) / (perdidas/periodo)
    return 100 - (100 / (1 + rs))

def revisar():
    global ultima_senal
    while True:
        try:
            # Precio oro gratis de Yahoo - futuros GC
            url = "https://query1.finance.yahoo.com/v8/finance/chart/GC=F?interval=15m&range=5d"
            r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=15).json()
            closes = r["chart"]["result"][0]["indicators"]["quote"][0]["close"]
            closes = [c for c in closes if c is not None]
            if len(closes) < 30:
                time.sleep(300); continue
            precio = closes[-2]  # vela cerrada
            ema9 = ema(closes[-30:], 9)
            ema21 = ema(closes[-30:], 21)
            r = rsi(closes[-20:])
            hora = r["chart"]["result"][0]["timestamp"][-2]
            clave = f"{hora}-{precio:.0f}"

            direccion = None
            # ESTRATEGIA ESTRICTA
            if precio > ema9 > ema21 and 50 < r < 68:
                direccion = "BUY"
            elif precio < ema9 < ema21 and 32 < r < 50:
                direccion = "SELL"

            if direccion and clave != ultima_senal:
                ultima_senal = clave
                if direccion == "BUY":
                    sl, tp1, tp2, tp3, tp4 = precio-30, precio+60, precio+120, precio+180, precio+300
                    emoji = "🟢"
                else:
                    sl, tp1, tp2, tp3, tp4 = precio+30, precio-60, precio-120, precio-180, precio-300
                    emoji = "🔴"
                mensaje = f"""{emoji} XAUUSD {direccion} - 15m

SL: {sl:.1f}
Entrar: {precio:.1f}
TP1: {tp1:.1f}
TP2: {tp2:.1f}
TP3: {tp3:.1f}
TP4: {tp4:.1f}
RSI: {r:.0f}"""
                enviar(mensaje)
        except Exception as e:
            print(e)
        time.sleep(300) # revisa cada 5 min

@app.route('/webhook', methods=['POST'])
def webhook():
    return "OK", 200

@app.route('/')
def home():
    return "Bot Dei XAU activo - Gratis"

threading.Thread(target=revisar, daemon=True).start()

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=10000)
