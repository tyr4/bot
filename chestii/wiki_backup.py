import asyncio
import discord
from discord.ext import commands, tasks

from datetime import datetime, timezone
from wiki import git_update as git

def build_changes_text(names: dict):
    message = "\n"

    for name in names:
        message += f"`{name["title"]} ({name["author"]})`"
        diff = name.get("diff_link", "")
        message += f" [View Diff]({diff})\n" if diff else "\n"

    # character limit
    message = message[:1000]
    # message += "```"

    return message

async def build_changes_embed():
    changes = await asyncio.to_thread(git.commit_files)
    if not changes:
        print("no changes this backup")
        return None

    time = datetime.now()
    embed = discord.Embed(title=f'Wiki Backup UTC {time.year}-{time.month}-{time.day}', color=0x71368a)

    added = changes["added"]
    modified = changes["modified"]
    deleted = changes["deleted"]

    embed.add_field(name=f"Timestamp: <t:{int(time.timestamp())}:f>",
                    value=f"**Total changes: {len(added) + len(modified) + len(deleted)}**", inline=False)

    if added:
        embed.add_field(name=f"Added ({len(added)})", value=build_changes_text(added), inline=False)

    if modified:
        embed.add_field(name=f"Modified ({len(modified)})", value=build_changes_text(modified), inline=False)

    if deleted:
        embed.add_field(name=f"Deleted ({len(deleted)})", value=build_changes_text(deleted), inline=False)

    embed.add_field(name="", value="\n**View the changes __[here](https://github.com/tyr4/wiki-backup)__**")
    embed.set_footer(text="If you spot any issues with this bot, please ping '@_tyrael.'",
                     icon_url="https://cdn.discordapp.com/emojis/1139252590278889529.gif")

    return embed

class WikiBackup(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.backup_channel_id = 1583998259167240283
        self.backup_channel = None
        self.lock = asyncio.Lock()

        self.send_backup_to_channel.start()

    @tasks.loop(minutes=5)
    async def send_backup_to_channel(self):
        if self.backup_channel is None:
            return

        if self.lock.locked():
            print("A backup is in progress")
            return

        async with self.lock:
            try:
                embed = await build_changes_embed()
            except Exception as e:
                print(f"Backup failed: {e}")
                return

            # no changes occurred
            if not embed:
                return

            await self.backup_channel.send(embed=embed)
            print("Logged changes")

    @send_backup_to_channel.before_loop
    async def before_send_backup_to_channel(self):
        print("se asteapta wiki backup")
        await self.bot.wait_until_ready()

        if self.bot.user.id == 1577381910995406848:
            return

        self.backup_channel = await self.bot.fetch_channel(self.backup_channel_id)
        print(self.backup_channel)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(WikiBackup(bot))