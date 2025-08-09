import os
from dotenv import load_dotenv
import requests
from datetime import datetime
import threading
import json
import websocket

# --- Load ENV Variables ---
load_dotenv()
gemini_api_key = os.getenv("GEMINI_API_KEY")
if not gemini_api_key:
    print("⚠️ GEMINI_API_KEY nahi mila .env file mein")

# --- Tool 1: Get Specific Crypto Price ---
def get_crypto_price(symbol: str = "BTCUSDT") -> dict:
    """Fetch current crypto price from Binance."""
    try:
        url = f"https://api.binance.com/api/v3/ticker/price?symbol={symbol.upper()}"
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        price = float(data["price"])
        suggestion = (
            "Price is low — consider buying." if price < 100 else
            "Price is high — consider selling." if price > 50000 else
            "Hold for now — market is stable."
        )
        return {
            "symbol": data["symbol"],
            "price": price,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "suggestion": suggestion
        }
    except Exception as e:
        return {"error": str(e)}

# --- Tool 2: Get Lowest Price Coin ---
def get_lowest_price_coin() -> dict:
    """Fetch the lowest and second lowest priced coins from Binance."""
    try:
        url = "https://api.binance.com/api/v3/ticker/price"
        data = requests.get(url).json()
        sorted_data = sorted(data, key=lambda x: float(x["price"]))
        lowest = sorted_data[0]
        second_lowest = sorted_data[1]
        return {
            "lowest": lowest,
            "second_lowest": second_lowest,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    except Exception as e:
        return {"error": str(e)}

# --- Live Stream Function ---
def stream_market_data():
    ws_url = "wss://stream.binance.com:9443/ws/!ticker@arr"

    def on_message(ws, message):
        data = json.loads(message)
        for ticker in data:
            if ticker.get("s") in ["BTCUSDT", "ETHUSDT"]:
                print(f"{ticker['s']} - Price: {ticker['c']} | Change: {ticker['P']}%")

    ws = websocket.WebSocketApp(ws_url, on_message=on_message)
    ws.run_forever()

# --- Helper Function ---
def process_query(query: str):
    """Process user query and call appropriate function"""
    query_lower = query.lower()
    
    if "lowest" in query_lower or "cheapest" in query_lower or "sasti" in query_lower:
        result = get_lowest_price_coin()
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"\n🔥 Lowest Price Coins:")
            print(f"1️⃣ {result['lowest']['symbol']}: ${float(result['lowest']['price']):.8f}")
            print(f"2️⃣ {result['second_lowest']['symbol']}: ${float(result['second_lowest']['price']):.8f}")
            print(f"⏰ Time: {result['time']}")
    
    elif any(symbol in query_lower for symbol in ["btc", "eth", "bnb", "ada", "xrp", "doge", "sol"]):
        # Extract symbol from query
        symbol_map = {
            "btc": "BTCUSDT", "bitcoin": "BTCUSDT",
            "eth": "ETHUSDT", "ethereum": "ETHUSDT", 
            "bnb": "BNBUSDT", "binance": "BNBUSDT",
            "ada": "ADAUSDT", "cardano": "ADAUSDT",
            "xrp": "XRPUSDT", "ripple": "XRPUSDT",
            "doge": "DOGEUSDT", "dogecoin": "DOGEUSDT",
            "sol": "SOLUSDT", "solana": "SOLUSDT"
        }
        
        symbol = "BTCUSDT"  # default
        for key, value in symbol_map.items():
            if key in query_lower:
                symbol = value
                break
                
        result = get_crypto_price(symbol)
        if "error" in result:
            print(f"❌ Error: {result['error']}")
        else:
            print(f"\n💰 {result['symbol']} Price: ${result['price']:.2f}")
            print(f"💡 Suggestion: {result['suggestion']}")
            print(f"⏰ Time: {result['time']}")
    
    else:
        print("\n🤖 Available Commands:")
        print("• 'btc price' or 'bitcoin' - Get Bitcoin price")
        print("• 'eth price' or 'ethereum' - Get Ethereum price")  
        print("• 'lowest price coin' - Get cheapest coins")
        print("• 'live' - Start live market stream")
        print("• 'exit' - Quit program")

# --- Main Loop ---
print("🚀 Crypto Price Checker - Roman Urdu Version")
print("=" * 50)

while True:
    query = input("\n💬 Apna query enter karo (type 'live' for stream ya 'exit' to quit): ").strip()
    
    if query.lower() == "exit":
        print("👋 Allah hafiz! Crypto trading mein hamesha careful rehna!")
        break
    elif query.lower() == "live":
        print("📡 Live market feed start kar raha hun (CTRL+C se band karo)...")
        try:
            threading.Thread(target=stream_market_data, daemon=True).start()
            input("Press Enter to stop live feed...")
        except KeyboardInterrupt:
            print("\n📡 Live feed band kar diya!")
    else:
        process_query(query)