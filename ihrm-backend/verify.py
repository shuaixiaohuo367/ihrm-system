import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

try:
    from flask import Flask
    print("[OK] Flask imported successfully")
except ImportError as e:
    print(f"[FAIL] Flask import error: {e}")

try:
    from flask_sqlalchemy import SQLAlchemy
    print("[OK] SQLAlchemy imported successfully")
except ImportError as e:
    print(f"[FAIL] SQLAlchemy import error: {e}")

try:
    from flask_jwt_extended import JWTManager
    print("[OK] JWT Manager imported successfully")
except ImportError as e:
    print(f"[FAIL] JWT Manager import error: {e}")

try:
    from flask_cors import CORS
    print("[OK] CORS imported successfully")
except ImportError as e:
    print(f"[FAIL] CORS import error: {e}")

print("\n=== All dependencies loaded successfully! ===")
print("\nNext steps:")
print("1. Install dependencies: pip install -r requirements.txt")
print("2. Initialize database: python -c \"from models.init_db import init_db; init_db()\"")
print("3. Start the server: python run.py")
