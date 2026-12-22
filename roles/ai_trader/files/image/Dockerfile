# syntax=docker/dockerfile:1
# Builds AI-Trader from its pinned source commit. The build needs the source repository and a package source; the result needs neither.
FROM docker.io/library/node:24.24.0-alpine@sha256:deb5d6677935319519001805859a80efb24b45a7e9e291f574809f3b938eba6f AS page
ADD https://github.com/HKUDS/AI-Trader.git#011f8913b3076ddf59400a1225062b095b7d9868 /src
ARG NPM_CONFIG_REGISTRY
WORKDIR /src/service/frontend
RUN npm ci --ignore-scripts && npm run build

FROM docker.io/library/python:3.13.18-slim@sha256:608ead88b4be5e5f73e861b3fc7cc07076c9565a907051140a252e4d7be36534
ARG PIP_INDEX_URL
ARG PIP_TRUSTED_HOST
COPY --from=page /src/service/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir --only-binary=:all: -r /tmp/requirements.txt && rm /tmp/requirements.txt
COPY --from=page /src/service/server /app/service/server
COPY --from=page /src/service/frontend/dist /app/service/frontend/dist
WORKDIR /app/service/server
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 HOME=/tmp
USER 10001:10001
CMD ["python", "main.py"]
