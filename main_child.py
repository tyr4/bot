import asyncio
import os
import sys

import discord
from discord.ext import commands
import logging

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="?", intents=intents, help_command=None)
discord.utils.setup_logging(level=logging.INFO, root=False)

@bot.command()
@commands.is_owner()
async def server_info(ctx):
    guilds = ""
    for guild in bot.guilds:
        guilds += f"{guild.name}\n"
        await asyncio.sleep(1)
    await ctx.reply(guilds, mention_author=False)

@bot.event
async def on_ready():
    # with open ("avatar2.gif", "rb") as avatar:
    #     await bot.user.edit(avatar=avatar.read())
    print(f'{bot.user} has awoken')
    await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.listening, name="kurukuru"))

    print("ඞඞ")

async def load_extensions():
    for filename in os.listdir("chestii"):
        if filename.endswith(".py"):
            name = filename[:-3]
            if name not in allow_list:
                continue

            await bot.load_extension(f"chestii.{name}")
            print(f"{filename[:-3].title()} loaded!")

async def amogus():
    await load_extensions()
    bot.tree.copy_global_to(guild=discord.Object(id=993818190008287283))
    await bot.start(token)

token = sys.argv[1]
allow_list = sys.argv[2].split(",")
asyncio.run(amogus())
