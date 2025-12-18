# 1. Start with a "base layer" - a lightweight version of Python
FROM python:3.9-slim

# 2. Create a folder inside the container to work in
WORKDIR /app

# 3. Copy the "shopping list" into the container
COPY requirements.txt .

# 4. Install the ingredients (the requests library)
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy your actual code (the cake) into the container
COPY main.py .

# 6. The command to run when the container starts
CMD ["python", "main.py"]