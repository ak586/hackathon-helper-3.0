import ssl
import urllib3
import certifi
import os
import requests

def apply_ssl_fixes():
    # Suppress InsecureRequestWarning
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    
    # Configure default SSL context to use certifi
    ssl_context = ssl.create_default_context(cafile=certifi.where())
    ssl_context.check_hostname = False
    ssl_context.verify_mode = ssl.CERT_NONE

    # Set environment variables for requests/httpx
    os.environ['REQUESTS_CA_BUNDLE'] = certifi.where()
    os.environ['SSL_CERT_FILE'] = certifi.where()

    # Create a custom requests session that ignores verify if needed
    class CustomSession(requests.Session):
        def __init__(self):
            super().__init__()
            self.verify = False

    requests.Session = CustomSession
