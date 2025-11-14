FROM node:20-alpine

WORKDIR /app
COPY package.json package-lock.json* /app/
RUN npm install
COPY src /app/src
COPY vite.config.js /app/
EXPOSE 5173
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
