# Frontend Dockerfile - Simple Version for Beginners
FROM node:18

# Set working directory inside container
WORKDIR /app

# Copy package.json and package-lock.json
COPY package*.json ./

# Install dependencies with proper platform detection
RUN npm ci --include=optional

# Copy all frontend code
COPY . .

# Tell Docker this container uses port 3000
EXPOSE 3000

# Start the development server (with proxy to backend)
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]

# ========================================
# PRODUCTION VERSION (Build + Serve)
# Uncomment below and comment above for production deployment
# This creates optimized static files but requires nginx for API proxy
# ========================================

# # Build the React app for production
# RUN npm run build

# # Install a simple web server to serve our built files
# RUN npm install -g serve

# # Start the web server when container runs
# CMD ["serve", "-s", "dist", "-l", "3000"]

# ========================================
# ADVANCED VERSION (Multi-stage build with nginx)
# Uncomment below and comment above when you're comfortable with Docker
# This creates smaller, more efficient containers for production
# ========================================

# FROM node:18-alpine as build
# WORKDIR /app
# COPY package*.json ./
# RUN npm ci
# COPY . .
# RUN npm run build

# FROM nginx:alpine
# COPY --from=build /app/dist /usr/share/nginx/html
# COPY nginx.conf /etc/nginx/conf.d/default.conf
# EXPOSE 80
# CMD ["nginx", "-g", "daemon off;"]
