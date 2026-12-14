import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
USER_ID = int(os.getenv("USER_ID"))
SALARIO = float(os.getenv("SALARIO"))
PORCENTAGEM_GUARDAR = float(os.getenv("PORCENTAGEM_GUARDAR"))

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna")
IA_ATIVA = bool(OPENAI_API_KEY)
