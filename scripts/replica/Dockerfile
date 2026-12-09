# El mismo montaje y las mismas pruebas para los dos intérpretes.
ARG VARIANTE=py38
FROM python:3.8.10-slim-buster@sha256:6c0b171f6e4cbd880a972a36b77f18ccb03c3f32a6385e3306e289e9ddbfbcfe AS py38
FROM python:3.12-slim-bookworm@sha256:44cf1793efa7c7a476bb0f2cff81443f4a072c90c1cb127e2924933daa3e8c64 AS py312
# Compartir exactamente el intérprete de la prueba de 3.12 con la variante de Django 5.2.
FROM py312 AS django52
ENV DEPENDENCIAS=requirements-django52.txt
FROM ${VARIANTE} AS ensayo
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements*.txt /tmp/
RUN pip install --no-cache-dir -r "/tmp/${DEPENDENCIAS:-requirements.txt}" && pip check
WORKDIR /web
RUN mkdir -p /recursos/static /recursos/Media && chown -R 65534:65534 /recursos
USER 65534:65534
