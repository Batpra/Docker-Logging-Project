FROM python:3.9-slim

WORKDIR /app

# Install required packages in a single RUN for efficiency
RUN pip install apscheduler mysql-connector-python requests

# Copy all Python scripts (including log_exporter.py and any others)
COPY . .

CMD ["python", "volume_monitor.py"]
