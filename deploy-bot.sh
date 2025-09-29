#!/bin/bash
set -e

echo "Starting YouCord Bot deployment..."

# Validate required environment variables
MISSING_VARS=()

if [ -z "$DEPLOY_SERVER_URL" ] || [ "$DEPLOY_SERVER_URL" = "***" ]; then
    MISSING_VARS+=("DEPLOY_SERVER_URL")
fi

if [ -z "$DEPLOY_SERVER_USER" ] || [ "$DEPLOY_SERVER_USER" = "***" ]; then
    MISSING_VARS+=("DEPLOY_SERVER_USER")
fi

if [ -z "$DEPLOY_SERVER_PASS" ] || [ "$DEPLOY_SERVER_PASS" = "***" ]; then
    MISSING_VARS+=("DEPLOY_SERVER_PASS")
fi

if [ -z "$BOT_TOKEN" ] || [ "$BOT_TOKEN" = "***" ]; then
    MISSING_VARS+=("BOT_TOKEN")
fi

if [ ${#MISSING_VARS[@]} -ne 0 ]; then
    echo "❌ Missing or empty required secrets:"
    for var in "${MISSING_VARS[@]}"; do
        echo "  - $var"
    done
    echo ""
    echo "📝 To fix this:"
    echo "1. Go to your GitHub repository: https://github.com/$GITHUB_REPOSITORY"
    echo "2. Navigate to: Settings → Secrets and variables → Actions"
    echo "3. Add these repository secrets with proper values:"
    for var in "${MISSING_VARS[@]}"; do
        echo "   - $var"
    done
    echo ""
    echo "💡 Make sure the values are not empty and don't contain extra spaces"
    exit 1
fi

echo "✅ All required secrets are present"
echo "Server: $DEPLOY_SERVER_URL"
echo "User: $DEPLOY_SERVER_USER"
echo "Repository: $GITHUB_REPOSITORY"

# These variables should be set in your CI/CD environment
SERVER="$DEPLOY_SERVER_URL"
USER="$DEPLOY_SERVER_USER"
PASS="$DEPLOY_SERVER_PASS"
IMAGE="ghcr.io/${GITHUB_REPOSITORY}:latest"
CONTAINER_NAME="youcord-bot"

# Create temporary script file
TEMP_SCRIPT=$(mktemp)
cat > "$TEMP_SCRIPT" << 'EOF'
#!/bin/bash
set -e

echo "=== YouCord Bot Deployment ==="
echo "Repository: $GITHUB_REPOSITORY"
echo "Image: $IMAGE"
echo "Container: $CONTAINER_NAME"

# Login to GitHub Container Registry
echo "Logging into GitHub Container Registry..."
echo "$GITHUB_TOKEN" | docker login ghcr.io -u "$GITHUB_ACTOR" --password-stdin

# Pull latest image
echo "Pulling latest image: $IMAGE"
docker pull $IMAGE

# Stop and remove old container
echo "Stopping existing container (if running)..."
docker stop $CONTAINER_NAME 2>/dev/null || true
docker rm $CONTAINER_NAME 2>/dev/null || true

# Create data volume if it doesn't exist
echo "Creating data volume..."
docker volume create youcord-bot-data 2>/dev/null || true

# Start new container
echo "Starting new YouCord bot container..."
docker run -d \
    --name $CONTAINER_NAME \
    --restart unless-stopped \
    -e BOT_TOKEN="$BOT_TOKEN" \
    -v youcord-bot-data:/app/data \
    $IMAGE

# Check if container is running
echo "Checking container status..."
docker ps --filter name=$CONTAINER_NAME --format "table {{.Names}}\t{{.Status}}\t{{.Image}}"

# Show recent logs
echo "Recent logs from YouCord bot:"
docker logs --tail 20 $CONTAINER_NAME

echo "=== Deployment Complete ==="
EOF

echo "Executing deployment script on remote server..."

# Execute the script on remote server with environment variables
sshpass -p "$PASS" ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null "$USER@$SERVER" \
    "GITHUB_TOKEN='$GITHUB_TOKEN' GITHUB_ACTOR='$GITHUB_ACTOR' GITHUB_REPOSITORY='$GITHUB_REPOSITORY' IMAGE='$IMAGE' CONTAINER_NAME='$CONTAINER_NAME' BOT_TOKEN='$BOT_TOKEN' bash -s" < "$TEMP_SCRIPT"

# Clean up temporary file
rm -f "$TEMP_SCRIPT"

if [ $? -eq 0 ]; then
    echo "✅ YouCord bot deployment completed successfully!"
else
    echo "❌ Deployment failed!"
    exit 1
fi