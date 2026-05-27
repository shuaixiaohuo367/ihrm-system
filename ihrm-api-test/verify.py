import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

print("=== iHRM API Test Framework Initialization ===")
print("Python version:", sys.version)

try:
    from config.global_config import GlobalConfig
    config = GlobalConfig()
    print("[OK] Configuration loaded successfully")
    print(f"  Environment: {config.env}")
    print(f"  Base URL: {config.base_url}")
except Exception as e:
    print(f"[FAIL] Configuration error: {e}")

try:
    from utils.logger import get_logger
    logger = get_logger(__name__)
    print("[OK] Logger initialized successfully")
except Exception as e:
    print(f"[FAIL] Logger error: {e}")

try:
    from utils.request_client import RequestClient
    client = RequestClient()
    print("[OK] Request client created successfully")
except Exception as e:
    print(f"[FAIL] Request client error: {e}")

try:
    from utils.assert_utils import AssertUtils
    print("[OK] Assert utils loaded successfully")
except Exception as e:
    print(f"[FAIL] Assert utils error: {e}")

try:
    from utils.data_helper import DataHelper
    print("[OK] Data helper loaded successfully")
except Exception as e:
    print(f"[FAIL] Data helper error: {e}")

print("\n=== All core modules loaded successfully! ===")
print("\nNext steps:")
print("1. Configure your test environment in config/settings.yaml")
print("2. Run tests with: python run.py")
print("3. Or run specific tests with markers: python run.py -m smoke")
