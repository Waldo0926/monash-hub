# Nuxt SSR build, then a runtime image carrying only .output.
FROM node:26-slim AS build

WORKDIR /app

ARG NPM_REGISTRY=""
COPY frontend/package.json frontend/package-lock.json* ./
COPY frontend/scripts/patch-node-pre-gyp.mjs ./scripts/
RUN npm ci --no-audit --no-fund ${NPM_REGISTRY:+--registry="$NPM_REGISTRY"}

COPY frontend .
RUN npm run build


FROM node:26-slim AS runtime

ENV NODE_ENV=production \
    NITRO_PORT=3000 \
    NITRO_HOST=0.0.0.0

WORKDIR /app
COPY --from=build /app/.output ./.output

USER node
EXPOSE 3000

HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD node -e "fetch('http://127.0.0.1:3000/').then(r=>process.exit(r.ok?0:1)).catch(()=>process.exit(1))"

CMD ["node", ".output/server/index.mjs"]
