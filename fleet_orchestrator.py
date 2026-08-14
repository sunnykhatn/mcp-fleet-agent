import asyncio
import os
from dotenv import load_dotenv
from mcp.client.sse import sse_client
from mcp import ClientSession

from langchain_core.tools import tool
from langchain.agents import create_agent  # Updated LangGraph v1.0 import
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

async def run_fleet():
    url = "https://secure-mcp-server-765116964178.us-central1.run.app/sse"
    
    print("🌐 Connecting to Fleet Node on Google Cloud...")
    
    async with sse_client(url) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Handshake complete. Extracting tools...")
            
            @tool
            async def fetch_employee_data(employee_id: int) -> str:
                """Fetch dummy employee data based on a strict integer ID."""
                print(f"\n⚡ [Fleet Router] Routing request for ID {employee_id} to Cloud Run Node...")
                
                result = await session.call_tool(
                    "fetch_secure_employee_data", 
                    arguments={"employee_id": employee_id}
                )
                return result.content[0].text

            # FIX: Point to the currently active Gemini architecture
            llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash-002", temperature=0)
            agent = create_agent(llm, tools=[fetch_employee_data])
            
            query = "I need to know the name and role of employee number 102. Can you find that for me?"
            print(f"\n👤 User: '{query}'\n")
            
            async for event in agent.astream({"messages": [("user", query)]}):
                for key, value in event.items():
                    if key == "agent":
                        print(f"🤖 Agent: {value['messages'][-1].content}")
                    elif key == "tools":
                        print(f"🛠️  Tool Result: {value['messages'][-1].content}")

if __name__ == "__main__":
    asyncio.run(run_fleet())
