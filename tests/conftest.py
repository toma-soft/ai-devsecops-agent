import os

os.environ.setdefault("RUNTIME_URL", "http://127.0.0.1:11434")
os.environ.setdefault("MODEL_NAME", "test-model")
os.environ.setdefault("LLM_TIMEOUT_SECONDS", "60")
os.environ.setdefault("LLM_LOG_RAW_RESPONSE", "false")
os.environ.setdefault("LLM_LOG_RAW_RESPONSE_MAX_CHARS", "2000")
os.environ.setdefault("LLM_MAX_OUTPUT_TOKENS", "2048")
os.environ.setdefault("LLM_CONTEXT_LENGTH", "4096")
os.environ.setdefault("LLM_MAX_VALIDATION_RETRIES", "2")
