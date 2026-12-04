# ---- Build Stage ----
FROM node:22.22.0-alpine3.22 AS builder

# Set the working directory in the container to /console
WORKDIR /console

# Create the pnpm directory and set the PNPM_HOME environment variable
RUN mkdir -p ~/.pnpm
ENV PNPM_HOME=/root/.pnpm

# Set environment
ARG ENVIRONMENT=production

# Attribution
ARG DISABLE_FLEETBASE_ATTRIBUTION=false
ENV DISABLE_FLEETBASE_ATTRIBUTION=$DISABLE_FLEETBASE_ATTRIBUTION

# Add the pnpm global bin to the PATH
ENV PATH=/root/.pnpm/bin:$PATH
# Write dist/host-modules.json in every build, development included: the API's extension installer checks
# prebuilt engines against it (REGISTRY_HOST_MODULES_PATH=http://console:4200/host-modules.json).
ENV FLEETBASE_HOST_MODULES=1

# Copy package metadata first for better dependency caching
COPY console/package.json console/pnpm-lock.yaml console/pnpm-workspace.yaml ./
COPY packages/fleetops /packages/fleetops
COPY packages/customer-portal /packages/customer-portal

# All Git dependencies in the lockfile are public. Use HTTPS for fetching.
RUN apk add --no-cache git && npm install -g pnpm@11.0.9

# Install app dependencies
RUN pnpm install --frozen-lockfile

# Copy the console directory contents into the container at /console
COPY console/ ./

# Build the application
RUN pnpm build --environment $ENVIRONMENT

# ---- Serve Stage ----
FROM nginx:alpine

# Copy the built app to our served directory
COPY --from=builder /console/dist /usr/share/nginx/html

# Expose the port nginx is bound to
EXPOSE 4200

# Use custom nginx.conf
COPY console/nginx.conf /etc/nginx/conf.d/default.conf

# Start Nginx server
CMD ["nginx", "-g", "daemon off;"]
