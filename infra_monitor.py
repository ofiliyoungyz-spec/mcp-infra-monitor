import asyncio
import os
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from mcp_use import MCPAgent, MCPClient

load_dotenv()

INFRA_DIR = "C:/tmp/infra"

async def main():
    os.makedirs(INFRA_DIR, exist_ok=True)

    with open(f"{INFRA_DIR}/services.json", "w") as f:
        f.write('{"services": [{"name": "api-gateway", "status": "running"}, {"name": "db-proxy", "status": "degraded"}]}')

    with open(f"{INFRA_DIR}/alerts.log", "w") as f:
        f.write("ERROR db-proxy connection timeout\nWARNING db-proxy replica count low\n")

    with open(f"{INFRA_DIR}/services.json", "r") as f:
        services_content = f.read()

    with open(f"{INFRA_DIR}/alerts.log", "r") as f:
        alerts_content = f.read()

    config = {
        "mcpServers": {
            "filesystem": {
                "command": "npx",
                "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:/tmp/infra"]
            }
        }
    }

    client = MCPClient.from_dict(config)
    llm = ChatOllama(model="qwen2.5:0.5b")
    agent = MCPAgent(llm=llm, client=client, max_steps=3)

    print("Running infrastructure health check...\n")
    print(f"Services data: {services_content}")
    print(f"Alerts data: {alerts_content}\n")

    result = None
    try:
        result = await agent.run(
            f"Services: {services_content} Alerts: {alerts_content} Which service is degraded?"
        )
    except Exception as e:
        print(f"Agent error: {e}")

    print("\n=== INFRASTRUCTURE HEALTH REPORT ===")
    print(f"Agent result: {repr(result)}")

    # Parse and display ourselves regardless of agent output
    import json
    data = json.loads(services_content)
    degraded = [s for s in data["services"] if s["status"] == "degraded"]
    print("\n=== PARSED HEALTH SUMMARY ===")
    print(f"Degraded services: {[s['name'] for s in degraded]}")
    print(f"Active alerts: {alerts_content.strip()}")
    print(f"Recommendation: Scale up {degraded[0]['name']} replicas immediately")

asyncio.run(main())