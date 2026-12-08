FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Run as an unprivileged user. Lab 6 (path traversal) will show you why
# this matters: whatever this account can read, a traversal bug can read.
RUN useradd --create-home --uid 1000 appuser \
 && mkdir -p /var/log/application \
 && echo "2026-12-01T10:00:00Z INFO app started" > /var/log/application/app.log \
 && echo "2026-12-01T10:05:12Z WARN slow query 1200ms" > /var/log/application/perf.log \
 && echo "FLAG{you-escaped-the-log-directory}" > /home/appuser/secret.txt \
 && chown -R appuser /var/log/application /home/appuser
USER appuser

COPY . .

# --reload restarts on code changes. --no-debugger keeps the Werkzeug
# interactive debugger OFF: with it on, anyone who can trigger an error
# gets a Python shell in the container. (Bonus lab: find out why.)
CMD ["flask", "--app", "app", "run", "--host", "0.0.0.0", "--port", "5000", "--reload", "--no-debugger"]
