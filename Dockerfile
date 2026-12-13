FROM python:3.12-slim

# Configure Python runtime
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Create a dedicated non-root user and group
RUN groupadd --gid 10001 agent \
    && useradd --uid 10001 \
               --gid 10001 \
               --no-create-home \
               --shell /usr/sbin/nologin \
               agent

WORKDIR /app

# Install application dependencies
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code
COPY . .

# Run the application as a non-root user
USER 10001:10001

EXPOSE 8080

ENV RUNTIME_URL=http://127.0.0.1:11434 \
    MODEL_NAME=test-model \
    LLM_TIMEOUT_SECONDS=60 \
    LLM_LOG_RAW_RESPONSE=false \
    LLM_LOG_RAW_RESPONSE_MAX_CHARS=2000 \
    LLM_MAX_OUTPUT_TOKENS=2048 \
    LLM_CONTEXT_LENGTH=4096 \
    LLM_MAX_VALIDATION_RETRIES=2

# Check application health
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8080/health', timeout=3)"]

# Start the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8080"]
