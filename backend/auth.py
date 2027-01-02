import os
import sys
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/drive.file"]
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CREDS_PATH = os.path.join(BASE_DIR, "credentials.json")
TOKEN_PATH = os.path.join(BASE_DIR, "token.json")

flow = InstalledAppFlow.from_client_secrets_file(CREDS_PATH, SCOPES)
# Imprimir la URL antes de bloquear
auth_url, _ = flow.authorization_url(prompt="consent")
print(auth_url)
sys.stdout.flush()

creds = flow.run_local_server(port=8001, open_browser=False)

with open(TOKEN_PATH, "w", encoding="utf-8") as token:
    token.write(creds.to_json())

print("¡Autenticación exitosa! Se guardó token.json")
