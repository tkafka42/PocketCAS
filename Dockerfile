# PocketCAS-Frontend: PWA bauen und mit Caddy ausliefern (HTTPS + /api-Proxy)

FROM node:24-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
COPY src-pwa/package.json src-pwa/package-lock.json ./src-pwa/
# postinstall (quasar prepare) braucht die Konfiguration, daher erst später
RUN npm ci --ignore-scripts && npm ci --prefix src-pwa
COPY . .
RUN npx quasar prepare && npm run build

FROM caddy:2-alpine
COPY Caddyfile /etc/caddy/Caddyfile
COPY --from=build /app/dist/pwa /srv/www
