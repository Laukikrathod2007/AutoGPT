FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies (git for cloning repos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY autogpt-dev/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the full application
COPY . .

# Expose the server port
EXPOSE 8050

# Set working directory to the backend
WORKDIR /app/autogpt-dev

# Start the FastAPI server
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8050"]
