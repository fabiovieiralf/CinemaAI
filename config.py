from pathlib import Path
from openai import OpenAI

ROOT = Path(__file__).resolve().parent

MODEL = "qwen2.5:7b"
EMBED_MODEL = "nomic-embed-text"
TEMPERATURE = 0

MAX_TURNS = 8
TOKEN_BUDGET = 16000
MAX_OUTPUT_TOKENS = 512
CONTEXT_WINDOW = 8192

DATA_DIR = ROOT / "data"
DOCS_DIR = ROOT / "docs"
STATE_DIR = ROOT / "state"
REPORTS_DIR = ROOT / "reports"

client = OpenAI(
    base_url="http://localhost:11434/v1",
    api_key="ollama",
    timeout=120,
    max_retries=0
)
