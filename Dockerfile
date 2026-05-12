# Use official Python base image
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy requirements file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy all CSV files and Python script
COPY *.csv .
COPY main.py .

# Create output directory
RUN mkdir -p /output

# Command to run the application
CMD ["python", "main.py"]