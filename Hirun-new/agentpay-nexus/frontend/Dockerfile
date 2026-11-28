# AgentPay Nexus web app — static build served by unprivileged nginx.
# Choreo requirements: numeric non-root USER between 10000 and 20000 and a read-only
# filesystem except /tmp (nginx-unprivileged keeps its pid and temp files in /tmp).
FROM node:22-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
# Runtime config: Choreo mounts a per-environment file over this path.
USER 10014
EXPOSE 8080
