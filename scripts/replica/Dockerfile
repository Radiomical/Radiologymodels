# Imagen histórica solo para pruebas, sin secretos ni contenido editorial.
FROM python:3.8.10-slim-buster@sha256:6c0b171f6e4cbd880a972a36b77f18ccb03c3f32a6385e3306e289e9ddbfbcfe
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_DISABLE_PIP_VERSION_CHECK=1
COPY requirements.txt /tmp/dependencias.txt
RUN pip install --no-cache-dir -r /tmp/dependencias.txt && pip check
WORKDIR /web
RUN mkdir -p /recursos/static /recursos/Media && chown -R 65534:65534 /recursos
USER 65534:65534
