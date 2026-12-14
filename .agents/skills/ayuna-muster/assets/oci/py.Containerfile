# AYUNA_UID, AYUNA_GID and AYUNA_HOME default to the ayuna user of the
# ayuna-oci images (10001:10001, /opt/ayuna); base-image ARGs are not
# inherited, so they are declared again here.
# Build from the monorepo root so that uv.lock and sibling workspace packages
# resolve:
#   podman build -f apps/py/<name>/Containerfile --build-arg AYUNA_PROJECT=<name> .
# AYUNA_PROJECT is the package name in the app's pyproject.toml.

# Stage 1: Builder
FROM ghcr.io/ayunaoss/ayuna-oci-builder:trixie-slim AS builder

ARG AYUNA_UID=10001
ARG AYUNA_GID=10001
ARG AYUNA_HOME=/opt/ayuna
ARG AYUNA_PROJECT=my-service

# The virtual environment is created at its final path, because its scripts
# record that path. --no-editable installs the app and its workspace
# dependencies as packages, so the runner needs no source tree.
ENV UV_PROJECT_ENVIRONMENT=${AYUNA_HOME}/${AYUNA_PROJECT}/.venv \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

COPY --chown=${AYUNA_UID}:${AYUNA_GID} . ${AYUNA_HOME}/workspace
WORKDIR ${AYUNA_HOME}/workspace
USER ayuna

# Install exactly what uv.lock pins; fail if the lockfile is missing or stale.
# --no-dev keeps development dependencies (test and lint tools) out of the production image.
RUN uv sync --locked --no-dev --no-editable --no-cache --package ${AYUNA_PROJECT}

# Stage 2: Final service image
FROM ghcr.io/ayunaoss/ayuna-oci-py:trixie-slim

ARG AYUNA_UID=10001
ARG AYUNA_GID=10001
ARG AYUNA_HOME=/opt/ayuna
ARG AYUNA_PROJECT=my-service

# Optional system packages for this app. Uncomment and list them if needed
# (example: ffmpeg).
# USER root
# RUN apt-get update && \
#     apt-get install -y --no-install-recommends ffmpeg && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/*

ENV PATH="${AYUNA_HOME}/${AYUNA_PROJECT}/.venv/bin:${PATH}"

COPY --chown=${AYUNA_UID}:${AYUNA_GID} --from=builder ${AYUNA_HOME}/${AYUNA_PROJECT}/.venv ${AYUNA_HOME}/${AYUNA_PROJECT}/.venv
WORKDIR ${AYUNA_HOME}/${AYUNA_PROJECT}
USER ayuna

# `run-app` is the console script that the py-app generator declares in
# [project.scripts]; change it if the app declares another entry point.
CMD ["run-app"]
