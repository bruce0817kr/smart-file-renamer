import sys
import os
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.gemini_client import GeminiClient
from src.core.watcher import FileWatcher
from src.utils.logger import setup_logger

logger = setup_logger("Verification")

def verify_core():
    print("--- Verifying Core Logic ---")
    
    # Check API Key
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key and api_key != "your_api_key_here":
        print(f"[OK] GEMINI_API_KEY found: {api_key[:5]}...")
    else:
        print("[WARN] GEMINI_API_KEY not set or is default. AI features will require a real key.")

    # Check Client Init
    client = GeminiClient(api_key=api_key)
    if client.model:
        print("[OK] GeminiClient initialized.")
    else:
        print("[FAIL] GeminiClient failed to initialize (expected if no key).")

    # Check Watcher Init
    try:
        watcher = FileWatcher("./input_test")
        print("[OK] FileWatcher initialized.")
    except Exception as e:
        print(f"[FAIL] FileWatcher init error: {e}")

    print("--- Core Verification Complete ---")

if __name__ == "__main__":
    verify_core()
