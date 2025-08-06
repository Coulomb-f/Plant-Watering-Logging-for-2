# Use a slim, modern Python base image
FROM python:3.11-slim

# Set the working directory inside the container
WORKDIR /app

# Install the sqlite3 CLI tool
# RUN is a command that executes during the image build process
RUN apt-get update && apt-get install -y sqlite3

# Copy the Python requirements file into the container
# (We'll create this on the fly with docker-compose)
COPY requirements.txt .

# Install Python libraries
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your application code into the container
COPY . .

# Default command to run when the container starts (optional, but good practice)
CMD ["bash"]