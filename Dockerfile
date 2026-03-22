# Use official Python slim image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install dependencies first (cached layer unless requirements.txt changes)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY . .

# Create output directory
RUN mkdir -p output

# Cloud Run Jobs run the container to completion (not a web server)
CMD ["python", "main.py"]
