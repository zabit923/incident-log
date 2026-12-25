FROM python:3.12-slim-bookworm

COPY --from=ghcr.io/astral-sh/uv:0.13.12 /uv /usr/local/bin/uv
WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_PYTHON_DOWNLOADS=never

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project --no-cache \
    && install -d -o www-data -g www-data /data
COPY backend/ ./
USER www-data
EXPOSE 8000
CMD ["sh", "start.sh"]
