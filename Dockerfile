FROM python:3.14-slim-trixie
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY smart_system.py test_smart_system.py ./
RUN useradd --create-home appuser
USER appuser
CMD ["python", "smart_system.py"]
