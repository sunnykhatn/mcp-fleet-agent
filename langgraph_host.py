import asyncio
import os
from dotenv import load_dotenv
from mcp import ClientSession
from mcp.client.sse import sse_client

load_dotenv()

async def test_cloud_fleet_host():
    # Live GCP Cloud Run URL with SSE endpoint suffix
    url = "https://secure-mcp-server-765116964178.us-central1.run.app/sse"
    
    print(f"Connecting to live GCP MCP Server at {url}...")
    
    # Establish the remote streaming connection over the internet
    async with sse_client(url) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("Remote Cloud Handshake Complete!")
            
            # Dynamic Tool Discovery from the cloud pod
            tools = await session.list_tools()
            print(f"Discovered Tools from GCP Pod: {[tool.name for tool in tools.tools]}")
            
            # Execute the tool remotely
            print("\nExecuting Remote Tool: fetch_secure_employee_data(101)")
            result = await session.call_tool("fetch_secure_employee_data", arguments={"employee_id": 101})
            
            print(f"Cloud Server Response: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(test_cloud_fleet_host())
