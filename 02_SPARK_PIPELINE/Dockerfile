FROM apache/spark:3.5.3-python3
USER root
COPY requirements-spark.txt /tmp/r.txt
RUN pip install --no-cache-dir -r /tmp/r.txt
