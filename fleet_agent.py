import asyncio
import subprocess
import os
import time
from mcp.client.sse import sse_client
from mcp import ClientSession

from langchain_core.tools import StructuredTool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.agents import create_agent
from dotenv import load_dotenv

load_dotenv()

class SecureFleetClient:
    def __init__(self, cloud_run_url: str):
        self.cloud_run_url = cloud_run_url
        self.sse_url = f"{cloud_run_url}/sse"
        self._cached_token = None
        self._token_expiry = 0

    def _get_fresh_oidc_token(self) -> str:
        """Mints a fresh 60-minute OIDC token using gcloud service account impersonation."""
        project_id = subprocess.check_output(['gcloud', 'config', 'get-value', 'project']).decode('utf-8').strip()
        sa_email = f"mcp-fleet-agent@{project_id}.iam.gserviceaccount.com"
        print(f"🔐 Refreshing OIDC Token via Machine Account: {sa_email}...")
        
        command = [
            'gcloud', 'auth', 'print-identity-token',
            f'--impersonate-service-account={sa_email}',
            f'--audiences={self.cloud_run_url}',
            '--include-email'
        ]
        result = subprocess.run(command, capture_output=True, text=True, check=True)
        token = result.stdout.strip()
        
        # Google OIDC tokens last 1 hour. We set a buffer to refresh 5 minutes early.
        self._cached_token = token
        self._token_expiry = time.time() + 3300 
        return token

    def get_valid_token(self) -> str:
        """Returns a cached token if valid, otherwise mints a new one."""
        if time.time() >= self._token_expiry or not self._cached_token:
            return self._get_fresh_oidc_token()
        return self._cached_token

async def main():
    cloud_run_base_url = "https://secure-mcp-server-765116964178.us-central1.run.app"
    fleet = SecureFleetClient(cloud_run_base_url)

    # Fetch a fresh token with built-in rotation logic
    token = fleet.get_valid_token()
    headers = {"Authorization": f"Bearer {token}"}

    print("🌐 Connecting to Fleet Node and onboarding remote tools...")
    async with sse_client(fleet.sse_url, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            
            tools_list_response = await session.list_tools()
            onboarded_tools = []

            for tool_info in tools_list_response.tools:
                print(f"📦 Onboarding Tool: {tool_info.name}")
                
                def make_tool_fn(t_name):
                    async def _call_remote(**kwargs):
                        res = await session.call_tool(t_name, arguments={"employee_id": kwargs.get("employee_id", 102)})
                        return res.content[0].text
                    return _call_remote

                onboarded_tools.append(
                    StructuredTool.from_function(
                        coroutine=make_tool_fn(tool_info.name),
                        name=tool_info.name,
                        description=tool_info.description or "Remote MCP Tool",
                    )
                )

            print(f"\n🚀 Fleet Onboarding Complete. Total Tools Active: {len(onboarded_tools)}")

            # Initialize Reasoning Engine
            llm = ChatGoogleGenerativeAI(model="gemini-3.6-flash", temperature=0)
            agent_executor = create_agent(llm, onboarded_tools)

            user_prompt = "Find out who employee ID 102 is, what their role is, and summarize it for me."
            print(f"\n💬 User Query: \"{user_prompt}\"")
            print("🤖 Agent reasoning and executing via Fleet...\n")

            response = await agent_executor.ainvoke({
                "messages": [("user", user_prompt)]
            })

            final_message = response["messages"][-1].content
            print("=" * 50)
            print(f"🎯 Final Agent Answer:\n{final_message}")
            print("=" * 50)

if __name__ == "__main__":
    asyncio.run(main())
