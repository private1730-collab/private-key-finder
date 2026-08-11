import sys
import time
import requests
import os
from pybitcointools import privtopub, pubtoaddr

# ---------------- CONFIGURATION ----------------

# Range Definition
MAX_KEY_HEX = "ffffffffffffffffffffffffffffffebaaedce6af48a03bbfd25e8cd0364140"
MIN_KEY_HEX = "0000000000000000000000000000000000000000000000000000000000000001"

# Convert Hex to Integer
START_KEY = int(MAX_KEY_HEX, 16)
END_KEY = int(MIN_KEY_HEX, 16)

# File to save found keys (Saved to Google Drive)
# If you mounted drive, use: /content/drive/MyDrive/privatekeylist.txt
OUTPUT_FILE = "/content/drive/MyDrive/privatekeylist.txt"

# API Endpoint (Blockchain.info)
BLOCKCHAIN_API_URL = "https://blockchain.info/rawaddr/{}?format=json"

# Settings
CHECK_INTERVAL = 1  # Check every key (set to 100 to skip keys)
API_DELAY_SECONDS = 0.2  # 200ms delay to prevent IP ban

# ------------------------------------------------

def get_balance(address):
    """
    Fetches the balance of a Bitcoin address from Blockchain.info API.
    Returns balance in Satoshis (integer).
    """
    try:
        url = BLOCKCHAIN_API_URL.format(address)
        # Use a timeout to prevent hanging
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return data.get('balance', 0)
    except Exception as e:
        # Silently fail or print error
        # print(f"⚠️ API Error: {e}")
        return 0

def save_key(private_key_hex, address, balance_satoshis):
    """
    Appends the found key to the text file.
    """
    btc_balance = balance_satoshis / 1_000_000_000
    line = f"Address: {address} | Private Key: {private_key_hex} | Balance: {btc_balance} BTC\n"
    
    with open(OUTPUT_FILE, "a") as f:
        f.write(line)
    
    print(f"💾 Saved: {line}")

def find_keys_with_balance():
    print(f"🔍 Starting Search: MAX -> MIN")
    print(f"📂 Output File: {OUTPUT_FILE}")
    print(f"🌐 API: Blockchain.info")
    print("-" * 60)

    keys_checked = 0
    start_time = time.time()
    
    # Iterate from START_KEY (Max) down to END_KEY (Min)
    # Note: range(start, stop, step) -> stop is exclusive
    # We use a while loop for better control in Colab
    current_key = START_KEY

    try:
        while current_key >= END_KEY:
            
            # Optional: Skip keys if CHECK_INTERVAL > 1
            if keys_checked % CHECK_INTERVAL != 0:
                current_key -= 1
                keys_checked += 1
                continue

            try:
                # 1. Convert Private Key to Address
                pk_hex = format(current_key, '064x')
                pub_hex = privtopub(pk_hex)
                address = pubtoaddr(pub_hex)

                # 2. Check Balance via API
                balance = get_balance(address)

                # 3. If Balance > 0, Save It
                if balance > 0:
                    print("-" * 60)
                    print("🎉 KEY FOUND WITH BALANCE! 🎉")
                    print(f"✅ Address     : {address}")
                    print(f"✅ Private Key : {pk_hex}")
                    print(f"✅ Balance     : {balance / 1_000_000_000} BTC")
                    print("-" * 60)
                    save_key(pk_hex, address, balance)

            except Exception as e:
                print(f"❌ Error processing key: {e}")

            current_key -= 1
            keys_checked += 1

            # Progress Update (every 50 keys)
            if keys_checked % 50 == 0:
                elapsed = time.time() - start_time
                speed = keys_checked / elapsed
                print(f"📊 Checked: {keys_checked:,} keys | Speed: {speed:,.0f} keys/sec | Elapsed: {elapsed:,.1f}s")
                
                # Small delay to prevent API rate limiting
                if CHECK_INTERVAL == 1:
                    time.sleep(API_DELAY_SECONDS)

    except KeyboardInterrupt:
        print("\n🛑 Search interrupted by user.")
    finally:
        print("🏁 Search Completed or Interrupted.")

# Run the function
find_keys_with_balance()
