import discord
from discord.ext import commands
import re
import os
import json

# Store playlists per user
user_playlists = {}

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

def extract_youtube_urls(text):
    """Extract YouTube URLs from text"""
    # Updated regex to include music.youtube.com and various URL formats
    youtube_regex = r'(https?://)?((?:www\.|music\.)?(?:youtube|youtu)\.(?:com|be))/(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?\s]{11})'
    matches = re.findall(youtube_regex, text)
    return [f"https://youtu.be/{match[3]}" for match in matches if match[3]]

def extract_video_ids(urls):
    """Extract video IDs from YouTube URLs"""
    video_ids = []
    for url in urls:
        # Extract video ID from various YouTube URL formats including music.youtube.com
        video_id_regex = r'(?:(?:music\.)?youtube\.com/watch\?v=|youtu\.be/|(?:music\.)?youtube\.com/embed/)([^&=%\?\s]{11})'
        match = re.search(video_id_regex, url)
        if match:
            video_ids.append(match.group(1))
    return video_ids

def create_youtube_playlist_url(video_ids):
    """Create a YouTube playlist URL from video IDs"""
    if not video_ids:
        return None
    
    # YouTube playlist URL format
    base_url = "https://www.youtube.com/watch_videos?video_ids="
    return base_url + ",".join(video_ids)

def save_playlists():
    """Save playlists to JSON file"""
    try:
        with open('data/playlists.json', 'w') as f:
            json.dump(user_playlists, f)
    except Exception as e:
        print(f"Error saving playlists: {e}")

def load_playlists():
    """Load playlists from JSON file"""
    global user_playlists
    try:
        if os.path.exists('data/playlists.json'):
            with open('data/playlists.json', 'r') as f:
                user_playlists = json.load(f)
                # Convert keys back to integers (JSON stores them as strings)
                user_playlists = {int(k): v for k, v in user_playlists.items()}
    except Exception as e:
        print(f"Error loading playlists: {e}")
        user_playlists = {}

@bot.event
async def on_ready():
    print(f'Bot is ready! Logged in as {bot.user}')

@bot.command()
async def add(ctx, *, url=None):
    """Add YouTube URLs to your playlist"""
    user_id = ctx.author.id
    
    # Initialize playlist if doesn't exist
    if user_id not in user_playlists:
        user_playlists[user_id] = []
    
    # If URL provided in command
    if url:
        urls = extract_youtube_urls(url)
        user_playlists[user_id].extend(urls)
        save_playlists()
        await ctx.send(f"Added {len(urls)} video(s) to your playlist!")
        return
    
    # If no URL, check previous messages
    await ctx.send("Looking for YouTube links in recent messages...")
    
    async for message in ctx.channel.history(limit=50):
        if message.author == ctx.author:
            urls = extract_youtube_urls(message.content)
            if urls:
                user_playlists[user_id].extend(urls)
    
    # Remove duplicates while preserving order
    user_playlists[user_id] = list(dict.fromkeys(user_playlists[user_id]))
    save_playlists()
    
    await ctx.send(f"Your playlist now has {len(user_playlists[user_id])} videos!")

@bot.command()
async def playlist(ctx):
    """Show your current playlist"""
    user_id = ctx.author.id
    
    if user_id not in user_playlists or not user_playlists[user_id]:
        await ctx.send("Your playlist is empty! Use `!add` to add YouTube links.")
        return
    
    playlist_text = "**Your YouTube Playlist:**\n"
    for i, url in enumerate(user_playlists[user_id][:10], 1):
        playlist_text += f"{i}. {url}\n"
    
    if len(user_playlists[user_id]) > 10:
        playlist_text += f"\n... and {len(user_playlists[user_id]) - 10} more videos"
    
    await ctx.send(playlist_text)

@bot.command()
async def clear(ctx):
    """Clear your playlist"""
    user_id = ctx.author.id
    if user_id in user_playlists:
        user_playlists[user_id] = []
        save_playlists()
        await ctx.send("Playlist cleared!")
    else:
        await ctx.send("No playlist to clear!")

@bot.command()
async def export(ctx):
    """Export your playlist as text"""
    user_id = ctx.author.id
    
    if user_id not in user_playlists or not user_playlists[user_id]:
        await ctx.send("Your playlist is empty!")
        return
    
    # Create a text file with all URLs
    playlist_text = "\n".join(user_playlists[user_id])
    
    # Send as file if too long, otherwise as message
    if len(playlist_text) > 2000:
        with open("/tmp/playlist.txt", "w") as f:
            f.write(playlist_text)
        await ctx.send("Here's your playlist:", file=discord.File("/tmp/playlist.txt"))
    else:
        await ctx.send(f"**Your Playlist URLs:**\n{playlist_text}")

@bot.command()
async def scan(ctx, count: int = 20):
    """Scan channel messages for YouTube links and create a playlist URL
    
    Usage: !scan [count]
    - count: Number of YouTube links to find (default: 20, max: 100)
    """
    if count < 1:
        await ctx.send("❌ Count must be at least 1")
        return
    
    if count > 100:
        await ctx.send("❌ Maximum count is 100 links")
        return
    
    await ctx.send(f"🔍 Scanning channel messages for {count} YouTube links...")
    
    found_urls = []
    found_ids = []
    messages_scanned = 0
    
    try:
        # Scan through channel history
        async for message in ctx.channel.history(limit=None):
            messages_scanned += 1
            
            # Skip bot messages and commands
            if message.author.bot or message.content.startswith('!'):
                continue
            
            # Extract YouTube URLs from message
            urls = extract_youtube_urls(message.content)
            if urls:
                for url in urls:
                    if len(found_urls) >= count:
                        break
                    
                    # Avoid duplicates
                    if url not in found_urls:
                        found_urls.append(url)
                        video_ids = extract_video_ids([url])
                        if video_ids:
                            found_ids.extend(video_ids)
            
            # Stop if we found enough links
            if len(found_urls) >= count:
                break
            
            # Safety limit - don't scan more than 1000 messages
            if messages_scanned >= 1000:
                break
    
    except discord.Forbidden:
        await ctx.send("❌ I don't have permission to read message history in this channel")
        return
    except Exception as e:
        await ctx.send(f"❌ Error scanning messages: {str(e)}")
        return
    
    if not found_urls:
        await ctx.send(f"❌ No YouTube links found in the last {messages_scanned} messages")
        return
    
    # Create playlist URL
    playlist_url = create_youtube_playlist_url(found_ids)
    
    # Create response
    response = f"🎵 **Found {len(found_urls)} YouTube links** (scanned {messages_scanned} messages)\n\n"
    
    if playlist_url:
        response += f"**🔗 YouTube Playlist:**\n{playlist_url}\n\n"
    
    # Show first 10 videos found
    response += "**📺 Videos found:**\n"
    for i, url in enumerate(found_urls[:10], 1):
        response += f"{i}. {url}\n"
    
    if len(found_urls) > 10:
        response += f"... and {len(found_urls) - 10} more videos"
    
    # Split response if too long
    if len(response) > 2000:
        # Send playlist URL first
        if playlist_url:
            await ctx.send(f"🎵 **YouTube Playlist ({len(found_urls)} videos):**\n{playlist_url}")
        
        # Send video list as file
        video_list = "\n".join([f"{i}. {url}" for i, url in enumerate(found_urls, 1)])
        with open("/tmp/scan_results.txt", "w") as f:
            f.write(f"Scanned {messages_scanned} messages\nFound {len(found_urls)} YouTube videos:\n\n{video_list}")
        await ctx.send("📋 Complete video list:", file=discord.File("/tmp/scan_results.txt"))
    else:
        await ctx.send(response)

# Auto-detect YouTube links in messages
@bot.event
async def on_message(message):
    if message.author.bot:
        return
    
    # Check for YouTube URLs
    urls = extract_youtube_urls(message.content)
    if urls and not message.content.startswith('!'):
        user_id = message.author.id
        if user_id not in user_playlists:
            user_playlists[user_id] = []
        
        user_playlists[user_id].extend(urls)
        user_playlists[user_id] = list(dict.fromkeys(user_playlists[user_id]))
        save_playlists()
        
        if len(urls) == 1:
            await message.channel.send(f"✅ Added to your playlist! Use `!playlist` to view.", delete_after=10)
        else:
            await message.channel.send(f"✅ Added {len(urls)} videos to your playlist! Use `!playlist` to view.", delete_after=10)
    
    await bot.process_commands(message)

# Load playlists on startup
load_playlists()

# Get token from environment variable
token = os.environ.get('BOT_TOKEN')
if not token:
    print("Error: BOT_TOKEN environment variable not set!")
    exit(1)

bot.run(token)