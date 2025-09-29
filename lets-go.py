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
    youtube_regex = r'(https?://)?(www\.)?(youtube|youtu)\.(com|be)/(watch\?v=|embed/|v/|.+\?v=)?([^&=%\?]{11})'
    matches = re.findall(youtube_regex, text)
    return [f"https://youtu.be/{match[5]}" for match in matches]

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