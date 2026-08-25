from types import SimpleNamespace
from app.analyzer import IncidentAnalyzer
import pytest

def make_tool_call(name :str, arguments: dict):
    return SimpleNamespace(
                function = SimpleNamespace(
                    name=name,
                    arguments=arguments
                )
            )

@pytest.mark.asyncio
async def test_execute_single_tool():
    analyzer = IncidentAnalyzer()

    def fake_health(service: str):
        return {
                "service": service,
                "status": "healthy",
            }
    
    analyzer.available_functions = {
            "get_service_health": fake_health,
    }

    tool_call = make_tool_call(
            "get_service_health",
            {
                "service": "payment-service"
            }
        )

    message = await analyzer._execute_tool_call(tool_call)

    assert message["role"] == "tool"
    assert message["tool_name"] == "get_service_health"
    assert '"status": "healthy"' in message["content"]


@pytest.mark.asyncio
async def test_one_tool_failure_causes_batch_to_raise():
    analyzer = IncidentAnalyzer()

    def healthy_tool():
        return {"status": "healthy"}

    def broken_tool():
        raise RuntimeError("backend unavailable")

    analyzer.available_functions = {
            "healthy_tool": healthy_tool,
            "broken_tool": broken_tool,
    }

    tool_calls = [
            make_tool_call("healthy_tool", {}),
            make_tool_call("broken_tool", {}),
    ]

    with pytest.raises(RuntimeError, match="backend unavailable"):
        await analyzer._execute_tool_calls(tool_calls)




