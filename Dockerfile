FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY secure_mcp_server.py .

# Expose the Cloud Run default port
EXPOSE 8080

# Execute the SSE server
CMD ["python", "secure_mcp_server.py"]
