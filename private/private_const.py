import os
from pathlib import Path
from dotenv import load_dotenv

MAIN_DIR = Path(__file__).resolve().parent
if not MAIN_DIR.exists(): raise FileNotFoundError("MAIN_DIR not found")
load_dotenv(MAIN_DIR.joinpath(".env"))

TESTING_MAIL = os.getenv("TESTING_MAIL")
TESTING_MAIL_PWD = os.getenv("TESTING_MAIL_PWD")

TESTING_MAIL_MICROSOFT = os.getenv("TESTING_MAIL_MICROSOFT")
TESTING_MAIL_MICROSOFT_PWD = os.getenv("TESTING_MAIL_MICROSOFT_PWD")

TESTING_PHONE = os.getenv("TESTING_PHONE")