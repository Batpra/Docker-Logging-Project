# Use Node.js 22 (latest patch release)
FROM node:22



# Set working directory inside the container
WORKDIR /app

# Copy package.json and package-lock.json (if available)
COPY package*.json ./

# Install dependencies
RUN npm install

# Copy the rest of the app's source code
COPY . .

# Expose port (if your Express app listens on 3000)
EXPOSE 3002

# Command to run the app
CMD ["npm", "start"]
