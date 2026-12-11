from fastapi import FastAPI, HTTPException, status

from models.analysis import (
    AnalyzeRequest,
    AnalyzeResponse,
)
from services.analysis_service import (
    LLMOutputValidationError,
    generate_validated_analysis,
)
from services.kubernetes_client import (
    format_deployments_summary,
    get_deployments_summary,
)
from services.prompt_builder import (
    build_prompt,
    load_prompt_template,
)


app = FastAPI(title="AI DevOps Agent", version="0.0.1")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(request: AnalyzeRequest) -> AnalyzeResponse:
    template = load_prompt_template()
    kubernetes_context = ""

    if (
        "observability" in request.question.lower()
        or "monitoring" in request.question.lower()
    ):
        deployments = get_deployments_summary(namespace="monitoring")
        kubernetes_context = format_deployments_summary(
            namespace="monitoring",
            deployments=deployments,
        )

    prompt = build_prompt(
        template=template,
        question=request.question,
        logs=request.logs,
        metrics=request.metrics,
        context="\n\n".join(
            item for item in [request.context, kubernetes_context] if item
        ),
    )

    try:
        return await generate_validated_analysis(prompt)

    except LLMOutputValidationError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="LLM returned an invalid structured response",
        ) from exc


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
    )
