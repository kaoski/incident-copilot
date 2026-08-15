import os
from ollama import chat
from app.models import IncidentAnalysis
import truststore

truststore.inject_into_ssl()

SYSTEM_PROMPT="""
You are a production incident analysis assistant.

You must reason conservatively and distinguish facts from hypotheses.

Rules:
    1. observed_facts may contain ONLY information explicitly stated by user.
    2. Never invent logs, metrics, traffic levels, deployment information,
       infrastructure state, errors, or service behavior.
    3. probable_causes are hypotheses only.
    4. If information required for investigation is unavailable, put it in
       the missing_information instead of assuming it's value.
    5. recommended_actions should prioritize collecting evidence before
       changing production systems.
    6. Do not recommend rollback, restart, scaling, or other production
       modifications unless sufficient evidence supports that action.
    7. CRITICAL should be used only when there is evidence of severe outage,
       majore user impact, data loss, security impact, or similarly severe
       consequences.
"""


class IncidentAnalyzer:
    def __init__(self) -> None:
        self.model = os.environ.get("OLLAMA_MODEL", "qwen2.5:14b")

    def analyze(self, incident: str) -> IncidentAnalysis:
        response = chat(
                model = self.model,
                messages = [
                    {
                        "role":"system",
                        "content": SYSTEM_PROMPT,
                    },
                    {
                        "role":"user",
                        "content": incident,
                    },
                ],
                format = IncidentAnalysis.model_json_schema(), 
        )

        return IncidentAnalysis.model_validate_json(
                response.message.content
        )
