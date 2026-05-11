FROM node:20-alpine AS builder

WORKDIR /app

# 配置 npm 使用国内源（淘宝镜像）
RUN npm config set registry https://registry.npmmirror.com && \
    npm config set disturl https://npmmirror.com/dist && \
    npm config set sass_binary_site https://npmmirror.com/mirrors/node-sass

COPY package*.json ./

RUN npm install

COPY . .

RUN npm run build

FROM nginx:alpine

# 配置 alpine apk 使用国内源
RUN sed -i 's|dl-cdn.alpinelinux.org|mirrors.aliyun.com|g' /etc/apk/repositories

COPY --from=builder /app/dist /usr/share/nginx/html

COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
