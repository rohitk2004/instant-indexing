import os
import random
from google.oauth2 import service_account
from googleapiclient.discovery import build
from .database import get_key_usage, log_key_usage

# Scopes required for the bot
SCOPES = [
    "https://www.googleapis.com/auth/indexing",
    "https://www.googleapis.com/auth/webmasters.readonly", # For Search Console URL Inspection
    "https://www.googleapis.com/auth/blogger"
]

KEYS_DIR = os.path.join(os.getcwd(), 'keys')
MAX_QUOTA_PER_DAY = 200

class CredentialRotator:
    def __init__(self):
        self.keys = self._load_keys()
        
    def _load_keys(self):
        keys = []
        if not os.path.exists(KEYS_DIR):
            os.makedirs(KEYS_DIR)
            print(f"Warning: '{KEYS_DIR}' directory created. Please add JSON service account keys there.")
            return []
            
        for filename in os.listdir(KEYS_DIR):
            if filename.endswith(".json"):
                keys.append(filename)
        
        if not keys:
            print(f"No JSON keys found in {KEYS_DIR}")
            
        return keys

    def get_service(self, api_name, api_version):
        """
        Returns a service object using a key that hasn't exceeded quota.
        Rotates through keys randomly first, then checks usage.
        """
        if not self.keys:
            raise Exception("No service account keys found in /keys directory.")

        # Shuffle keys to load balance
        random.shuffle(self.keys)
        
        selected_key = None
        
        for key_file in self.keys:
            usage = get_key_usage(key_file)
            if usage < MAX_QUOTA_PER_DAY:
                selected_key = key_file
                break
        
        if not selected_key:
            raise Exception("All service accounts have exceeded their daily quota (200).")
            
        key_path = os.path.join(KEYS_DIR, selected_key)
        creds = service_account.Credentials.from_service_account_file(key_path, scopes=SCOPES)
        
        # Log usage (assuming 1 call per get_service is getting prepared for 1 action, 
        # though strictly usage increments should happen when the API is actually CALLED.
        # For simplicity in this logic, we might want to let the caller log exact usage, 
        # OR we assume getting a service implies intent to use. 
        # BETTER: The caller should call log_key_usage() upon success.
        # BUT: To prevent over-allocation, I'll return the key_file name too so caller can log.
        
        try:
            service = build(api_name, api_version, credentials=creds)
            return service, selected_key
        except Exception as e:
            print(f"Failed to build service with key {selected_key}: {e}")
            return None, None

    def mark_usage(self, key_file):
        log_key_usage(key_file)
