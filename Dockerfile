FROM python:3.11-slim

# 1. Set the working directory
WORKDIR /app

ENV PYTHONUNBUFFERED=1

# 2. Install dependencies from requirements.txt
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 3. Copy the contents of your local 'app' folder into the container's '/app'
COPY app/ .

# 4. Run main.py when the container starts
CMD ["python", "main.py"]