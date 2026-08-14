import os
import uvicorn
from mcp.server.fastmcp import FastMCP

# Fix: Setting host="0.0.0.0" here disables strict localhost DNS rebinding protection
mcp = FastMCP("SecureInternalAPI", host="0.0.0.0")

@mcp.tool()
def fetch_secure_employee_data(employee_id: int) -> str:
    """Fetch dummy employee data based on a strict integer ID."""
    allowed_tenant = os.getenv("ALLOWED_TENANT_ID")
    if allowed_tenant != "tenant_A_quantiphi":
         return "SECURITY ALERT: Unauthorized tenant execution."
         
    mock_db = {
        101: "Name: John Doe, Role: Engineer",
        102: "Name: Jane Smith, Role: Data Scientist"
    }
    return mock_db.get(employee_id, "Error: Employee not found in database.")

# Standard app creation without forbidden arguments
app = mcp.sse_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 8080))
    print(f"Starting secure MCP server on 0.0.0.0:{port} (Uvicorn + SSE)...")
    uvicorn.run(app, host="0.0.0.0", port=port)
