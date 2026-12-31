FROM python:3.13
ENV POETRY_VIRUALENVS_CREATE=False

WORKDIR app/
COPY . .
RUN pip install poetry

RUN poetry config installer.max-workers 10

RUN poetry install --no-interaction --no-ansi --no-root


EXPOSE 8000
CMD ["poetry", "run", "uvicorn", "--host", "0.0.0.0", "--port", "8000", "fast_zero.app:app"]
