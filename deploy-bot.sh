#!/bin/bash
set -e

echo "Starting YouCord Bot deployment..."
echo "Server: $DEPLOY_SERVER_URL"
echo "User: $DEPLOY_SERVER_USER"
echo "Repository: $GITHUB_REPOSITORY"

# These variables should be set in your CI/CD environment
SERVER="$DEPLOY_SERVER_URL"
USER="$DEPLOY_SERVER_USER"
PASS="$DEPLOY_SERVER_PASS"
IMAGE="ghcr.io/${GITHUB_REPOSITORY}:latest"
CONTAINER_NAME="youcord-bot"

SSH_SCRIPT=$(cat <<-EOF
    # Set variables on remote server
    GITHUB_TOKEN="$GITHUB_TOKEN"
    GITHUB_ACTOR="$GITHUB_ACTOR"
    GITHUB_REPOSITORY="$GITHUB_REPOSITORY"
    IMAGE="$IMAGE"
    CONTAINER_NAME="$CONTAINER_NAME"
    BOT_TOKEN="$BOT_TOKEN"
    
    echo "=== YouCord Bot Deployment ==="
    echo "Repository: \$GITHUB_REPOSITORY"
    echo "Image: \$IMAGE"
    echo "Container: \$CONTAINER_NAME"
    
    # Login to GitHub Container Registry
    echo "Logging into GitHub Container Registry..."
    echo "\$GITHUB_TOKEN" | docker login ghcr.io -u "\$GITHUB_ACTOR" --password-stdin
    
    # Pull latest image
    echo "Pulling latest image: \$IMAGE"
    docker pull \$IMAGE
    
    # Stop and remove old container
    echo "Stopping existing container (if running)..."
    docker stop \$CONTAINER_NAME 2>/dev/null || true
    docker rm \$CONTAINER_NAME 2>/dev/null || true
    
    # Create data volume if it doesn't exist
    echo "Creating data volume..."
    docker volume create youcord-bot-data 2>/dev/null || true
    
    # Start new container
    echo "Starting new YouCord bot container..."
    docker run -d \\
        --name \$CONTAINER_NAME \\
        --restart unless-stopped \\
        -e BOT_TOKEN="\$BOT_TOKEN" \\
        -v youcord-bot-data:/app/data \\
        \$IMAGE
    
    # Check if container is running
    echo "Checking container status..."
    docker ps --filter name=\$CONTAINER_NAME --format "table {{.Names}}\\t{{.Status}}\\t{{.Image}}"
    
    # Show recent logs
    echo "Recent logs from YouCord bot:"
    docker logs --tail 20 \$CONTAINER_NAME
    
    echo "=== Deployment Complete ==="
EOF
)   

echo "Executing deployment script on remote server..."
sshpass -p "$PASS" ssh -o StrictHostKeyChecking=no "$USER@$SERVER" 'bash -s' <<< "$SSH_SCRIPT"

if [ $? -eq 0 ]; then
    echo "✅ YouCord bot deployment completed successfully!"
else
    echo "❌ Deployment failed!"
    exit 1
fi