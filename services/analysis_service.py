import logging
import os

from pydantic import ValidationError

from models.analysis import AnalyzeResponse
from services.runtime_client import call_llm


logger = logging.getLogger("uvicorn.error")

LLM_MAX_VALIDATION_RETRIES = int(
    os.environ["LLM_MAX_VALIDATION_RETRIES"]
)


class LLMOutputValidationError(Exception):
    pass


def format_validation_errors(exc: ValidationError) -> str:
    errors = []

    for error in exc.errors():
        location = ".".join(str(part) for part in error["loc"])
        message = error["msg"]

        errors.append(
            f"- {location}: {message}"
        )

    return "\n".join(errors)


def build_repair_prompt(
    original_prompt: str,
    validation_error: ValidationError,
) -> str:
    validation_errors = format_validation_errors(validation_error)

    return f"""
{original_prompt}

OUTPUT REPAIR:

A previous generation for this request failed validation.

Correct the following validation failures:

{validation_errors}

Important rules for suggested_commands:

- Commands must be complete kubectl commands.
- Commands must be diagnostic and read-only.
- Every command must include a resource or target.
- Do not return only "kubectl get", "kubectl describe", or "kubectl logs".

Valid examples:
- kubectl get pods -n rag
- kubectl describe pod minio-0 -n rag
- kubectl logs minio-0 -n rag

Invalid examples:
- kubectl get
- kubectl describe
- kubectl logs
- Check if the pod is running

Generate the complete response again.

Return ONLY valid JSON matching the required schema.
Do not return Markdown.
Do not include explanations before or after the JSON.
""".strip()

async def generate_validated_analysis(
    prompt: str,
) -> AnalyzeResponse:
    response_schema = AnalyzeResponse.model_json_schema()

    current_prompt = prompt
    total_attempts = LLM_MAX_VALIDATION_RETRIES + 1

    for attempt in range(total_attempts):
        llm_response = await call_llm(
            current_prompt,
            response_schema,
        )

        try:
            return AnalyzeResponse.model_validate_json(llm_response)

        except ValidationError as exc:
            validation_errors = format_validation_errors(exc)

            logger.warning(
                "LLM response validation failed: attempt=%d/%d errors=%s",
                attempt + 1,
                total_attempts,
                validation_errors,
            )

            if attempt == total_attempts - 1:
                raise LLMOutputValidationError(
                    "LLM response failed validation"
                ) from exc

            current_prompt = build_repair_prompt(
                prompt,
                exc,
            )

    raise LLMOutputValidationError(
        "LLM response failed validation"
    )
