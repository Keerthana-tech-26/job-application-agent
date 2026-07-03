import os
from dotenv import load_dotenv
load_dotenv()

email = os.getenv("GMAIL_ADDRESS")
pwd = os.getenv("GMAIL_APP_PASSWORD")

print(f"Email: '{email}'")
print(f"Password length: {len(pwd) if pwd else 'None'}")
print(f"Password: '{pwd}'")