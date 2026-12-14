# AYUNA_UID, AYUNA_GID and AYUNA_HOME default to the ayuna user of the
# ayuna-oci images (10001:10001, /opt/ayuna); base-image ARGs are not
# inherited, so they are declared again here.
# Build from the monorepo root so that go.work and sibling modules (for
# example bufgen/go) resolve:
#   podman build -f apps/go/<name>/Containerfile \
#     --build-arg AYUNA_PROJECT=<name> --build-arg AYUNA_PROJECT_DIR=apps/go/<name> .

# Stage 1: Builder
FROM ghcr.io/ayunaoss/ayuna-oci-builder:trixie-slim AS builder

ARG AYUNA_UID=10001
ARG AYUNA_GID=10001
ARG AYUNA_HOME=/opt/ayuna
ARG AYUNA_PROJECT=my-service
ARG AYUNA_PROJECT_DIR=apps/go/my-service

COPY --chown=${AYUNA_UID}:${AYUNA_GID} . ${AYUNA_HOME}/workspace
WORKDIR ${AYUNA_HOME}/workspace
USER ayuna

# Build from the committed go.work, go.mod and go.sum; never modify them inside the image.
RUN go build -mod=readonly -trimpath -o ${AYUNA_HOME}/${AYUNA_PROJECT}/bin/app ./${AYUNA_PROJECT_DIR} && \
    chmod +x ${AYUNA_HOME}/${AYUNA_PROJECT}/bin/app

# Stage 2: Runner
FROM ghcr.io/ayunaoss/ayuna-oci-base:trixie-slim AS runner

ARG AYUNA_UID=10001
ARG AYUNA_GID=10001
ARG AYUNA_HOME=/opt/ayuna
ARG AYUNA_PROJECT=my-service

# Optional system packages for this app. Uncomment and list them if needed
# (example: the OpenDAL Go binding loads libffi at run time, so it needs libffi8).
# USER root
# RUN apt-get update && \
#     apt-get install -y --no-install-recommends libffi8 && \
#     apt-get clean && \
#     rm -rf /var/lib/apt/lists/*

WORKDIR ${AYUNA_HOME}/${AYUNA_PROJECT}
USER ayuna

COPY --from=builder --chown=${AYUNA_UID}:${AYUNA_GID} ${AYUNA_HOME}/${AYUNA_PROJECT}/bin/app ./bin/app

# Exec form does not expand ${...}, so the binary has a fixed name.
ENTRYPOINT ["./bin/app"]
