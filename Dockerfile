FROM python:3.10-slim

# Install system dependencies (FFmpeg is critical)
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
# We install git+https... for whisper to get the latest codebase if needed, 
# but pip install openai-whisper is usually stable enough.
# python-multipart is required for UploadFile
RUN pip install --no-cache-dir \
    openai-whisper \
    fastapi \
    uvicorn \
    python-multipart

# Copy application code
COPY app.py .

# Default configuration
ENV ASR_MODEL=base
ENV ASR_PORT=9000
ENV XDG_CACHE_HOME=/root/.cache

# Expose the port (this is just documentation in Docker, but good practice)
EXPOSE $ASR_PORT

# Run the application using shell form to expand variables
CMD uvicorn app:app --host 0.0.0.0 --port $ASR_PORT
