import asyncio
import json
import os
import re
from datetime import datetime, timedelta
from random import randint

import discord
from discord.ext import commands

from chestii.funni import rateup_embed
from chestii.void_deals import build_embed_today_deals
from chestii.wrapped import update_wrapped_data

with open('raids_list.json', 'r+') as json_file:
    raids_list = json.load(json_file)

async def update_raids_list(user_id: int, raids_list):
    with open('raids_list.json', 'r+') as json_file:
        data = json.load(json_file)
        data['list'] = raids_list['list']
        json_file.seek(0)
        json.dump(data, json_file, indent=4)

class MessageReplies(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        super().__init__()

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.author.bot or message.guild.id != 570929677732937738:
            return

        canal = self.bot.get_channel(1352323971860795393)
        await canal.send(f'# {message.author} {message.author.id} #{message.channel} (deleted)\n'
                         f'"`{message.content[:1900]}`"')

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.bot:
            return

        try:
            if message.guild.id in [1030490217855074304, 570929677732937738, 748126143584141332, 1134464290477330432,
                                    1412320952678613043, 993818190008287283]:
                print(f"{message.author} imparte intelepciune: '{message.content}', #{message.channel}")
        except Exception as e:
            print(f"{message.author} imparte intelepciune: '{message.content}' DM")

        masaj = re.findall(r'\w+', str(message.content.lower()))

        if message.guild.id not in [570929677732937738, 993818190008287283, 1507129472682426459]:
            return

        raids_channel_exclusion_list = [696035168414072913, 1069249122428780636, 637388798396858379]
        parent_id = None
        try:
            parent_id = message.channel.parent.id
        except:
            pass

        if message.attachments and not message.author.bot and message.guild.id == 570929677732937738:
            canal = self.bot.get_channel(1352323971860795393)
            await canal.send(f'# {message.author} {message.author.id} #{message.channel}\n'
                             f'"`{message.content}`"')

            for attachment in message.attachments:
                get_file_format = lambda url: f".{url.split('/')[-1].split('?')[0].split('.')[-1]}" if '.' in \
                                                                                                       url.split(
                                                                                                           '/')[
                                                                                                           -1] else None

                print(get_file_format(attachment.url))
                path = f"image{get_file_format(attachment.url)}"
                await attachment.save(path)

                await canal.send(f"Sent by {message.author} {message.author.id}",
                                 file=discord.File(f'image{get_file_format(attachment.url)}'))

                os.remove(path)

                print(attachment.url)
                await asyncio.sleep(30)

        if "the" in masaj and "man" in masaj and message.author.id in [556836294710525952, 278798822937853953]:
            if masaj.index("the") < masaj.index("man"):
                await message.channel.send("Dave the man <:LETSFUCKINGGOO:1286739473085759519>", reference=message,
                                           mention_author=False)

        if "silwuf" in message.content and "prestige" in message.content:
            await message.channel.send(
                "You might be wondering how I got WT Prestige, huh? Here's how: || |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| ||||:||||)|||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| |||| ||",
                reference=message, mention_author=False)

        if message.author.id == 599358572002017281:
            t = message.content.lower()
            if "uwu" in t or "pwease" in t or "owo" in t or "sowwy" in t or "hewo" in t or "hewwo" in t:
                # ["uwu", "pwease", "owo", "sowwy", "hewo", "hewwo"]:
                await message.add_reaction("<a:ayakabonk:1237138645970849812>")

        if "furismug" in message.content.lower():
            if randint(1, 10) == 10:
                await message.add_reaction("<:furismug:1272514766757433374>")

        if "dancy" in message.content.lower() and message.author.id != 954082451762847746:
            if randint(1, 10) == 10:
                await message.add_reaction("<:dancy:1461348000977653760>")

        if "pettheevl" in message.content.lower():
            if randint(1, 10) == 10:
                await message.add_reaction("<a:pettheevl:1331245568940314658>")

        if "#dark glarissa" in message.content.lower():
            await message.reply(
                "<:Hero_Clarissa:703021406270783573> <#1169777605143166976> <:Hero_Clarissa:703021406270783573>",
                mention_author=False)

        if "?rateup" in message.content.lower():
            print("am intrat")
            embed = rateup_embed()
            print("am embed fraere", embed)

            embed.set_image(url=None)

            await message.reply(
                f"Weekly Hero Rate-up: https://discord.com/channels/570929677732937738/570929677732937740/1369768813272371210",
                mention_author=False, embed=embed)

            await update_wrapped_data("?rateup", username=message.author.name, user_id=message.author.id)

        if ("🐊" in message.content.lower() and "🎷" in message.content.lower()) or (
                "crocodile" in message.content.lower() and "saxophone" in message.content.lower()):
            user = await self.bot.fetch_user(message.author.id)
            print(f"sent french to {user.display_name}")
            await user.send("🇫🇷")

        if "🦅" in message.content.lower() and "🇺🇸" in message.content.lower():
            user = await self.bot.fetch_user(message.author.id)
            await user.send("🍔")

        if "?deals" in message.content.lower():
            embed, file = build_embed_today_deals()
            await message.reply(embed=embed, file=file, mention_author=False)

            await update_wrapped_data("?deals", username=message.author.name, user_id=message.author.id)

        if message.channel.id not in raids_channel_exclusion_list or parent_id not in raids_channel_exclusion_list:
            if message.author.id not in raids_list['list'] and 'raids' in message.content.lower():
                raids_list['list'].append(message.author.id)
                base_date = datetime(2022, 8, 22)
                base_date += timedelta(weeks=675 + len(raids_list['list']))
                unix = int(base_date.timestamp())

                await message.reply(
                    f"Did someone mention Guild Raids? Well, they got delayed by another week, well done <@{message.author.id}>!\n"
                    f"(They are **not** developed yet!)\n**Current deadline: <t:{unix}:D>**", mention_author=False)
                await update_raids_list(message.author.id, raids_list)
                chanel = self.bot.get_channel(1224041578407002153)
                await chanel.send(file=discord.File('raids_list.json'))

                await update_wrapped_data("raids", username=message.author.name, user_id=message.author.id)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(MessageReplies(bot))