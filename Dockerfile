FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask pikepdf gunicorn
COPY app.py .
EXPOSE 10000
CMD ["gunicorn", "-b", "0.0.0.0:10000", "-w", "2", "--timeout", "120", "app:app"]
