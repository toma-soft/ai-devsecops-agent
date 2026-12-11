from pathlib import Path


PROMPT_PATH = Path("prompts/incident_analysis.txt")


def load_prompt_template() -> str:
    return PROMPT_PATH.read_text()


def build_prompt(
    template: str, question: str, logs: str, metrics: str | None, context: str | None
) -> str:
    return f"""
{template}

--- INPUT ---

Question:
{question}

Logs:
{logs}

Metrics:
{metrics or "N/A"}

Context:
{context or "N/A"}

--- OUTPUT FORMAT ---
Return structured analysis.
"""
