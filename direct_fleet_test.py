import asyncio
from mcp.client.sse import sse_client
from mcp import ClientSession

async def run_direct_test():
    url = "https://secure-mcp-server-765116964178.us-central1.run.app/sse"
    
    print("🌐 Connecting to Fleet Node on Google Cloud...")
    
    async with sse_client(url) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Handshake complete. Bypassing LLM and executing directly...")
            
            # Fire the tool over the internet manually
            result = await session.call_tool(
                "fetch_secure_employee_data", 
                arguments={"employee_id": 102}
            )
            
            print(f"\n🚀 Cloud Run Response: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(run_direct_test())
