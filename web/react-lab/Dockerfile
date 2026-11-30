FROM node:22-bookworm-slim AS build
WORKDIR /app
COPY package*.json ./
RUN npm install --no-audit --no-fund
COPY . .
RUN npm run build
FROM node:22-bookworm-slim
WORKDIR /app
COPY --from=build /app/dist ./dist
COPY education-api.mjs education-erp.mjs deploy-server.mjs ./
RUN mkdir /data && chown node:node /data
USER node
ENV MX_EDU_DB=/data/education.sqlite PORT=8080
EXPOSE 8080
CMD ["node","deploy-server.mjs"]
