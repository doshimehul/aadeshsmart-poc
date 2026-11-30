
# Use an official Python runtime
FROM python:3.11-slim

# Set working directory inside the container
WORKDIR /app

# Normalize timestamp-discontinuous WebM recordings before transcription.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first
COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

# Copy the FastAPI application from the repository's backend directory.
COPY backend/ .

# Keep the image, API uploads, background processor, and mounted volume on one path.
ENV RECORDINGS_DIR=/app/storage/recordings
RUN mkdir -p /app/storage/recordings

# FastAPI application port
EXPOSE 8000

# Start the application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
