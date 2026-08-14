import asyncio
import subprocess
from mcp.client.sse import sse_client
from mcp import ClientSession

def get_identity_token():
    """Fetches a fresh Google IAM Identity Token via your local gcloud credentials."""
    print("🔐 Minting Google IAM Identity Token...")
    
    # FIX: Dropped the --audiences flag because you are testing as a Human User
    command = [
        'gcloud', 'auth', 'print-identity-token'
    ]
    token = subprocess.check_output(command).decode('utf-8').strip()
    return token

async def run_restricted_test():
    base_url = "https://secure-mcp-server-765116964178.us-central1.run.app"
    sse_url = f"{base_url}/sse"
    
    # 1. Grab the token securely from the CLI
    token = get_identity_token()
    
    # 2. Package it into a Bearer Auth Header
    headers = {
        "Authorization": f"Bearer {token}"
    }
    
    print("🌐 Breaching restricted Cloud Run perimeter...")
    
    # 3. Inject the header into the SSE handshake
    async with sse_client(sse_url, headers=headers) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            print("✅ Secure Handshake complete! Executing tool...")
            
            result = await session.call_tool(
                "fetch_secure_employee_data", 
                arguments={"employee_id": 102}
            )
            
            print(f"\n🚀 Secure Cloud Run Response: {result.content[0].text}")

if __name__ == "__main__":
    asyncio.run(run_restricted_test())
