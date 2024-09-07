import firebase_admin
from firebase_admin import credentials, db
from dotenv import load_dotenv
import os

load_dotenv()

FIREBASE_SERVICE_ACCOUNT = os.getenv("FIREBASE_SERVICE_ACCOUNT")
FIREBASE_DATABASE = os.getenv("FIREBASE_DATABASE")

# Initialize Firebase Admin SDK
cred = credentials.Certificate(FIREBASE_SERVICE_ACCOUNT)
try:
    firebase_admin.initialize_app(cred, {
        'databaseURL': FIREBASE_DATABASE
    })
except ValueError:
    pass

# seeder (change the value of passcode in firebase)
def seed_passcode(ref):
    INITIAL_PASSCODE = os.getenv("INITIAL_PASSCODE", 'iCog@1234')
    ref.set(INITIAL_PASSCODE)

def get_passcode():
    ref = db.reference('passcode')
    passcode = ref.get()
    if passcode is None:
        print("Seeding passcode to default iCog@1234. Please change it in the firebase console.")
        seed_passcode(ref)
        passcode = ref.get()
    return passcode