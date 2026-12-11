import logging
import os
import httpx


logger = logging.getLogger("uvicorn.error")

RUNTIME_URL = os.environ["RUNTIME_URL"]
MODEL_NAME = os.environ["MODEL_NAME"]

LLM_TIMEOUT_SECONDS = float(os.environ["LLM_TIMEOUT_SECONDS"])
LLM_LOG_RAW_RESPONSE = (os.environ["LLM_LOG_RAW_RESPONSE"].lower() == "true")
LLM_LOG_RAW_RESPONSE_MAX_CHARS = int(os.environ["LLM_LOG_RAW_RESPONSE_MAX_CHARS"])
LLM_MAX_OUTPUT_TOKENS = int(os.environ["LLM_MAX_OUTPUT_TOKENS"])
LLM_CONTEXT_LENGTH = int(os.environ["LLM_CONTEXT_LENGTH"])

async def call_llm(prompt: str, response_schema: dict) -> str:
    async with httpx.AsyncClient(timeout=LLM_TIMEOUT_SECONDS) as client:
        response = await client.post(
            RUNTIME_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "stream": False,
                "format": response_schema,
                "options": {
                    "temperature": 0,
                    "num_predict": LLM_MAX_OUTPUT_TOKENS,
                    "num_ctx": LLM_CONTEXT_LENGTH,
                },
            },
        )

        response.raise_for_status()

        data = response.json()
        llm_response = data.get("response", "")

        logger.info(
            "LLM response received: model=%s done=%s response_chars=%d",
            data.get("model"),
            data.get("done"),
            len(llm_response),
        )

        if LLM_LOG_RAW_RESPONSE:
            logger.info(
                "RAW LLM RESPONSE (truncated to %d chars):\n%s",
                LLM_LOG_RAW_RESPONSE_MAX_CHARS,
                llm_response[:LLM_LOG_RAW_RESPONSE_MAX_CHARS],
            )

        return llm_response
