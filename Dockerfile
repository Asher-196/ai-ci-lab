FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Run as a non-root user in the container.
RUN groupadd --system appuser && useradd --system --gid appuser appuser

COPY --chown=appuser:appuser app/ ./app/

USER appuser

EXPOSE 8000

ENTRYPOINT ["python", "-m", "app"]
