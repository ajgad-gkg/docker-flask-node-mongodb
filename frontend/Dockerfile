
# Use Node.js base image
FROM node:22-alpine

# Set working directory
WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy frontend application
COPY . .

# Expose frontend port
EXPOSE 3000

# Start Express application
CMD ["node", "app.js"]
