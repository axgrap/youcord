# YouCord 🎵

A Discord bot that automatically collects YouTube links from your messages and creates personal playlists for each user.

## Features

- 🔗 **Auto-detection**: Automatically detects YouTube links in Discord messages
- 📝 **Personal Playlists**: Each user gets their own playlist
- 💾 **Persistent Storage**: Playlists are saved and restored between bot restarts
- 📤 **Export**: Export your playlist as a text file
- 🧹 **Management**: Add, view, and clear your playlists with simple commands

## Commands

- `!add [url]` - Add YouTube URLs to your playlist (or scan recent messages if no URL provided)
- `!playlist` - View your current playlist (shows first 10 videos)
- `!clear` - Clear your entire playlist
- `!export` - Export your playlist as a text file

## Setup

### Discord Bot Configuration

1. **Create a Discord Application**

   - Go to the [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" and give it a name

2. **Create a Bot**

   - Navigate to the "Bot" section in your application
   - Click "Add Bot"
   - Copy the bot token (you'll need this later)

   ![Bot Configuration](docs/image.png)

3. **Set Bot Permissions**

   - Go to the "OAuth2" → "URL Generator" section
   - Select "bot" scope
   - Select the following permissions:
     - Send Messages
     - Read Message History
     - Use Slash Commands
     - Attach Files

   ![Bot Permissions](docs/image-1.png)

4. **Invite Bot to Server**

   - Use the generated URL to invite the bot to your server
   - Or use this pre-configured invite link:

   ```
   https://discord.com/oauth2/authorize?client_id=1421838841505120277&permissions=83968&integration_type=0&scope=bot
   ```

   ![Bot Invite](docs/image-2.png)

### Installation & Running

#### Option 1: Docker (Recommended)

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd youcord
   ```

2. **Set up environment**

   ```bash
   echo "BOT_TOKEN=your_bot_token_here" > .env
   ```

3. **Run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

#### Option 2: Local Installation

1. **Clone and setup**

   ```bash
   git clone <repository-url>
   cd youcord
   pip install -r requirements.txt
   ```

2. **Set environment variable**

   ```bash
   export BOT_TOKEN=your_bot_token_here
   ```

3. **Run the bot**
   ```bash
   python lets-go.py
   ```

## Configuration

The bot requires a Discord bot token set as an environment variable:

- `BOT_TOKEN`: Your Discord bot token from the Discord Developer Portal

## File Structure

```
youcord/
├── lets-go.py          # Main bot code
├── requirements.txt    # Python dependencies
├── Dockerfile         # Docker configuration
├── docker-compose.yml # Docker Compose setup
├── .env              # Environment variables (create this)
├── data/             # Bot data directory (auto-created)
│   └── playlists.json # User playlists storage
└── docs/             # Documentation images
    ├── image.png     # Bot token configuration
    ├── image-1.png   # Bot permissions setup
    └── image-2.png   # Bot invite process
```

## How It Works

1. **Auto-Detection**: The bot monitors all messages in channels it has access to
2. **Link Extraction**: When a YouTube URL is detected, it's automatically added to the user's playlist
3. **Storage**: Playlists are stored in JSON format and persist between bot restarts
4. **Commands**: Users can manage their playlists using simple commands

## Supported YouTube URL Formats

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://youtube.com/watch?v=VIDEO_ID`
- And other common YouTube URL variations

## Data Storage

User playlists are stored in `data/playlists.json`. This file is automatically created and managed by the bot. The data persists between bot restarts when using Docker volumes.

## Contributing

Feel free to submit issues and enhancement requests!
