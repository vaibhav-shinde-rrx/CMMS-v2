# Multi-stage frontend: install → build → serve (nginx).
# Node 20.19-alpine satisfies dependency engine requirements (>=20.19); lock file must be generated with Node >=20.19 for npm ci.

# --- Install: npm deps only ---
FROM node:20.19-alpine AS install
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci

# --- Build: produce dist/ ---
FROM install AS build
COPY frontend/ ./
RUN npm run build

# --- Serve: nginx static + API proxy to backend ---
FROM nginx:alpine AS serve
COPY --from=build /app/dist /usr/share/nginx/html
COPY docker/nginx-frontend.conf /etc/nginx/conf.d/default.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
