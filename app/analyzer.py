import os
import time
import json
import asyncio
from ollama import AsyncClient
from app.models import IncidentAnalysis
from app.tools import (
        get_service_health,
        get_recent_deployments,
        get_recent_logs,
        )
import truststore
from pydantic import BaseModel

truststore.inject_into_ssl()

SYSTEM_PROMPT="""
You are a production incident analysis assistant.

Your job is to investigate production incidents using the tools
available to you

You must reason conservatively and distinguish facts from hypotheses.

Rules:
    1. Use available tools when they can provide evidence relevant to the
    incident.

    2. observed_facts may contain:
        - facts explicitly provided by the user.
        - facts returned by tools.

    3. Never invent logs, metrics, traffic levels, deployment information,
       infrastructure state, errors, or service behavior.

    4. probable_causes are hypotheses, not confirmed facts.

    5. If required information cannot be obtained using available tools,
       put it in missing_information.

    6. Prefer gathering evidence before recommending production changes.

    7. Do not recommend destructive actions such as  rollback or restart
       unless sufficient evidence supports them.

    7. CRITICAL severity requires evidence of severe outage, major confirmed
       user impact, data loss, security impact, or similar consequences.

    You may call multiple tools if necessary before producing your final 
    analysis.
"""


class IncidentAnalyzer:

    def __init__(self) -> None:
        self.model = os.environ.get("OLLAMA_MODEL", "qwen2.5:14b")
        self.client = AsyncClient()

        self.available_functions = {
                "get_service_health": get_service_health,
                "get_recent_deployments": get_recent_deployments,
                "get_recent_logs": get_recent_logs
        }

        self.tools = [
                get_recent_deployments,
                get_service_health,
                get_recent_logs,
        ]

    async def analyze(self, incident: str) -> IncidentAnalysis:
        
        messages = [
                {
                    "role":"system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role":"user",
                    "content": incident,
                }
        ]

        response = await self.client.chat(
                model = self.model,
                messages = messages,
                format = IncidentAnalysis.model_json_schema(), 
        )

        await self._run_agent_loop(messages)

        return await self._generate_final_analysis(messages)


    async def _run_agent_loop(self, messages: list) -> None:
        max_steps = 5

        for step in range(max_steps):
            print(f"[agent] Step {step + 1}")

            response = await self.client.chat(
                    model=self.model,
                    messages=messages,
                    tools=self.tools
            )

            print (
                    "[agent] Model response:",
                    response.message.content,
            )

            print (
                    "[agent] Tool calls:",
                    response.message.tool_calls,
            )

            messages.append(response.message)

            tool_calls = response.message.tool_calls

            if not tool_calls:
                print("[agent] Investigation Complete")
                return

            start = time.perf_counter()

            tool_messages = await self._execute_tool_calls(tool_calls)

            elapsed = time.perf_counter() - start

            print(f"[agent] Tool batch completed in {elapsed: .2f}s")

            messages.extend(tool_messages)

        raise RuntimeError(
               f"Agent exceeded maximum number of steps: {max_steps}")

    async def _execute_tool_calls(self, tool_calls):
        return await asyncio.gather(
                *[
                    self._execute_tool_call(tool_call)
                    for tool_call in tool_calls
                 ]
        )

    async def _execute_tool_call(self, tool_call) -> dict:
        function_name = tool_call.function.name
        arguments = tool_call.function.arguments

        function = self.available_functions.get(function_name)

        if function is None:
            payload = {
                    "ok": False,
                    "error":{
                        "type":"UnknownToolError",
                        "message":f"Unknown Tool: {function_name}"
                    },
            }

            return {
                    "role": "tool",
                    "tool_name": function_name,
                    "content": json.dumps(payload),
            }


        try:
            result = await asyncio.to_thread(function, **arguments)
            payload = {
                    "ok": True,
                    "data": to_json_serializable(result),
            }

        except Exception as exc:
            payload = {
                    "ok": False,
                    "error": {
                        "type": type(exc).__name__,
                        "message": str(exc),
                    },
            }

        return {
                "role":"tool",
                "tool_name":function_name,
                "content":json.dumps(payload)
            }

    async def _generate_final_analysis(
            self,
            messages: list,
            ) -> IncidentAnalysis:

        messages.append(
                {
                    "role":"user",
                    "content":(
                        "Using the evidence collected so far, produce "
                        "the final incident analysis. Do not invent "
                        "information that is not present in the "
                        "conversation or tool results."
                    ),
                }
        )

        response = await self.client.chat(
                model=self.model,
                messages = messages,
                format = IncidentAnalysis.model_json_schema(),
                options={
                    "temperature":0,
                }
        )

        return IncidentAnalysis.model_validate_json(
                response.message.content
                )
    
def serialize_tool_result(value) -> str:
    return json.dumps(
        to_json_serializable(value)
    )

def to_json_serializable(value):
    if isinstance(value, BaseModel):
        return value.model_dump()

    if isinstance(value, list):
        return [
            to_json_serializable(item)
            for item in value
        ]

    if isinstance(value, dict):
        return {
            key: to_json_serializable(item)
            for key, item in value.items()
        }
    
    return value


