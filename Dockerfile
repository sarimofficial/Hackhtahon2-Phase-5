FROM python:3.11-slim



WORKDIR /app

# Install dependencies
COPY requirements.txt .

RUN pip install --upgrade pip && pip install -r requirements.txt

# Copy application code
COPY . /app

EXPOSE 7860

# Start the FastAPI app on the port that Spaces expects (7860)
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]

# Note: Ensure that 'main. py' contains the FastAPI application instance named 'app'. 