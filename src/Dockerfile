# Use a lightweight, secure Python base image
FROM python:3.11-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set workspace directory inside container
WORKDIR /app

# Install system dependencies required for data tools & compilation
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first to leverage Docker layer caching
COPY requirements.txt /app/

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source code and data files
COPY . /app/

# Expose Streamlit default port
EXPOSE 8501

# Command to launch the Streamlit app
CMD ["streamlit", "run", "src/build_dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]