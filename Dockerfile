# Use Playwright-optimized Python image
FROM mcr.microsoft.com/playwright/python:v1.49.1-jammy

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Install Playwright browsers (already in image, but ensuring chromium is ready)
RUN playwright install chromium

# Copy application code
COPY app/ ./app/

# Run the application
CMD ["python", "-m", "app.main"]
