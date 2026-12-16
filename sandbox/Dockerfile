# The harness as one container, for a sandbox that gives us no Docker of its own. Build it from the top of the repository:
#   sandbox/build.sh
FROM node:26-bookworm-slim AS pi
RUN npm install -g --ignore-scripts --no-audit --no-fund @earendil-works/pi-coding-agent@1.8.0
COPY router/package.json router/package-lock.json /router/
RUN cd /router && npm ci --ignore-scripts --no-audit --no-fund

FROM python:3.13-slim-bookworm
RUN apt-get update && apt-get install -y --no-install-recommends git libatomic1 && rm -rf /var/lib/apt/lists/* && useradd --create-home builder
COPY --from=pi /usr/local/bin/node /usr/local/bin/node
COPY --from=pi /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s ../lib/node_modules/@earendil-works/pi-coding-agent/dist/bundle/cli.js /usr/local/bin/pi && pi --version
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r /app/requirements.txt
COPY harness /app/harness
COPY router /app/router
COPY --from=pi /router/node_modules /app/router/node_modules
# The builder is another user, who can read the router and nothing of ours.
RUN chmod -R go-rwx /app/harness
ARG HARNESS_COMMIT
WORKDIR /app
ENV HOST=0.0.0.0 PORT=8080 PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HARNESS_COMMIT=${HARNESS_COMMIT}
EXPOSE 8080
ENTRYPOINT ["python", "-m", "harness"]
CMD ["build"]
