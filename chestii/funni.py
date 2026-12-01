import pathlib

import discord
from discord.ext import commands, tasks
from random import randint
import asyncio
import re
from datetime import datetime, timezone, timedelta
import json

from chestii.wrapped import update_wrapped_data
from chestii.void_deals import build_embed_today_deals, should_send_deals_today, build_void_deals_ping, \
    build_embed_pinned_message, should_update_pin_today

log_ok = 0
kuru_lock = asyncio.Lock()


with open('update_list.json', 'r+') as json_file:
    update_list = json.load(json_file)

async def update_update_list(user_id: int, update_list):
    with open('update_list.json', 'r+') as json_file:
        data = json.load(json_file)
        data['list'] = update_list['list']
        json_file.seek(0)
        json.dump(data, json_file, indent=4)


def rateup_embed():
    # NU SETA ASTA IN ACEEASI SAPTAMANA CA ZIUA DE AZI
    start_date = datetime(2025, 12, 15, 12, 0, tzinfo=timezone.utc)
    end_date = datetime(2100, 12, 31, 12, 0, tzinfo=timezone.utc)

    normal_rateup_emotes = [
        "<:Hero_Nero:1550675670500118628>",
        "<:Hero_Merlin:703020597755510824>",
        "<:Hero_Lilith:1487965100043403374>",
        "<:Hero_Dewitt:703020422005915658>",
        "<:Hero_Dash:703020475647000708>",
        "<:Hero_DarkMerlin:703020537089097789>",
        "<:Hero_Cain:711652423172882442>",
        "<:Hero_Elden:703020676323475536>",
        "<:Hero_KingArthur:1470568923073351914>",
        "<:Hero_Luna:703033646172602508>",
        "<:Hero_Mikhail:703033570402238495>",
        "<:Hero_Lilibeth:1487965050680512562>",
        "<:Hero_Clarissa:1487965135858569256>",
        "<:Hero_Roland:742795363739762778>"
    ]
    normal_rateup_names = ['Nero', 'Merlin', 'Lilith', 'Dewitt', 'Dash', 'Dark Merlin', 'Cain', 'Elden', 'King Arthur',
                           'Luna', 'Mikhail', 'Lilibeth', 'Clarissa', 'Roland']

    fates_rateup_emotes = [
        "<:Hero_Joan:1247636855877406771>",
        "<:Hero_Iseria:1247636854816243822>",
        "<:Hero_Zeus:1247637113521049630>",
        "<:Hero_Boreas:1452633290019442863>"
    ]
    fates_rateup_names = ['Joan of Arc', 'Iseria', 'Zeus', 'Boreas']

    dark_rateup_emotes = [
        "<:Hero_Abel:1205212780769185792>",
        "<:Hero_Bellona:1367087087609839677>",
        "<:Hero_DaryonDevilkin:1487823751423725721>"
    ]
    dark_rateup_names = ["Abel", "Bellona", "Daryon Devilkin"]

    zile_luni, curr_rateup = [], 0
    # DOAR ASTEA 3 CONTEAZA, NU CORESPUND CU INDICII DIN LISTE (DECAT CU -2 SAU CEVA)
    curr_normal_rateup = 7
    curr_clairvoyance_rateup = 0
    curr_fates_rateup = 3
    curr_dark_rateup = 0

    # ASTEA NU CONTEAZA
    next_normal_rateup = 0
    next_clairvoyance_rateup = 0
    next_fates_rateup = 0

    while start_date <= end_date:
        if start_date.weekday() == 0:
            curr_normal_rateup = (curr_normal_rateup + 1) % len(normal_rateup_emotes)
            curr_clairvoyance_rateup = (curr_clairvoyance_rateup + 1) % len(normal_rateup_emotes)
            curr_fates_rateup = (curr_fates_rateup + 1) % len(fates_rateup_emotes)
            curr_dark_rateup = (curr_dark_rateup + 1) % len(dark_rateup_emotes)

            temp = [start_date, curr_normal_rateup, curr_clairvoyance_rateup, curr_fates_rateup, curr_dark_rateup]
            zile_luni.append(temp)
        start_date += timedelta(days=1)

    # NU ATINGE
    next_rateup = datetime.now(tz=timezone.utc)
    for monday in zile_luni:
        if next_rateup > monday[0]:
            # curr_rateup = monday[0]
            curr_normal_rateup = monday[1]
            curr_clairvoyance_rateup = monday[2]
            curr_fates_rateup = monday[3]
            curr_dark_rateup = monday[4]
        else:
            next_rateup = monday[0].timestamp()
            next_normal_rateup = monday[1]
            next_clairvoyance_rateup = monday[2]
            next_fates_rateup = monday[3]
            next_dark_rateup = monday[4]
            break

    embed = discord.Embed(title='Hero Rate-up Rotation', color=0x71368a)
    embed.add_field(name='Tickets Rate-up',
                    value=f'{normal_rateup_emotes[curr_normal_rateup]} {normal_rateup_names[curr_normal_rateup]}'
                          f' (next {normal_rateup_emotes[next_normal_rateup]} {normal_rateup_names[next_normal_rateup]})',
                    inline=False)

    embed.add_field(name='Fates/Totem of Clairvoyance Rate-ups',
                    value=f'{fates_rateup_emotes[curr_fates_rateup]} {fates_rateup_names[curr_fates_rateup]}'
                          f' (next {fates_rateup_emotes[next_fates_rateup]} {fates_rateup_names[next_fates_rateup]})\n'
                          f'{normal_rateup_emotes[curr_clairvoyance_rateup]} {normal_rateup_names[curr_clairvoyance_rateup]}'
                          f' (next {normal_rateup_emotes[next_clairvoyance_rateup]} {normal_rateup_names[next_clairvoyance_rateup]})',
                    inline=False)

    embed.add_field(name='Dark Rate-up',
                    value=f'{dark_rateup_emotes[curr_dark_rateup]} {dark_rateup_names[curr_dark_rateup]}'
                          f' (next {dark_rateup_emotes[next_dark_rateup]} {dark_rateup_names[next_dark_rateup]})',
                    inline=False)

    embed.add_field(name='', value=f'Next rate-up is <t:{next_rateup:.0f}:R>', inline=False)

    embed.set_image(
        url='https://media.discordapp.net/attachments/1141499425722740756/1488176510618702074/image.png?ex=69cbd3e1&is=69ca8261&hm=db600143eb390d80a41dae252158b4980b0540d36b6ccb9466fbd4c4851c8fe1&=&quality=lossless')

    print("embed fraere")
    return embed


# def init_sheet():
#     # Path to your service account key file
#     SERVICE_ACCOUNT_FILE = 'google_sheets_api_key.json'
#
#     # Define the scope
#     SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
#
#     # Authenticate using the service account key
#     creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
#
#     # Use gspread to access the Google Sheets API
#     gc = gspread.authorize(creds)
#
#     # Open the Google Sheet by its title or URL
#     sheet = gc.open_by_key("1cq3kCdWNpyiOA_XKiUPi62XyspexsgyIP48yMkGmEqM")
#     worksheet = sheet.worksheet('Sheet1')
#
#     return sheet, worksheet


def filter_application_text(text_input):
    text_input = text_input.replace("**", "")
    text_input = text_input.split("\n")

    for i in range(0, len(text_input)):
        index = text_input[i].find(":")
        text_input[i] = text_input[i][(index + 1 if index != -1 else 0):].lstrip()

    return text_input


def load_kuru_data():
    kuru_data = {}

    with open('data.json', 'r') as json_file:
        kuru_data = json.load(json_file)

    return kuru_data


def save_kuru_data(kuru_data):
    path = pathlib.Path("data.json")
    tmp = path.with_suffix(".tmp")

    with tmp.open("w") as f:
        f.seek(0)
        json.dump(kuru_data, f, indent=4)

    tmp.replace(path)


async def update(user_id: str, name, mode):
    async with kuru_lock:
        data = load_kuru_data()

        if user_id not in data:
            data[user_id] = {"kurureact1": 0, "kurureact2": 0, "kuruemote": 0, "kurugif": 0, "dancyreply": 0,
                             "dancygif": 0, "dancyspam": 0, "dancybread": 0, "name": name}

        if "dancyreply" not in data[user_id]:
            data[user_id]['dancyreply'] = 0

        if "dancygif" not in data[user_id]:
            data[user_id]['dancygif'] = 0

        if "dancyspam" not in data[user_id]:
            data[user_id]['dancyspam'] = 0

        if "dancybread" not in data[user_id]:
            data[user_id]['dancybread'] = 0

        if mode == 1:
            data[user_id]['kurureact1'] += 1
        elif mode == 2:
            data[user_id]['kurureact2'] += 1
        elif mode == 3:
            data[user_id]['kuruemote'] += 1
        elif mode == 4:
            data[user_id]['kurugif'] += 1

        elif mode == 5:
            data[user_id]['dancyreply'] += 1
        elif mode == 6:
            data[user_id]['dancygif'] += 1
        elif mode == 7:
            data[user_id]['dancyspam'] += 1
        elif mode == 8:
            data[user_id]['dancybread'] += 1

        data[user_id]["name"] = name

        save_kuru_data(data)


embed_message_general = None
general_channel = None
help_channel = None
embed_message_help = None
void_plus_channel = None
void_plus_message = None


class Funni(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.check_rateup_embed.start()
        self.check_void_deals_daily.start()
        self.check_void_deals_embed.start()

    @commands.command()
    # @commands.has_permissions(manage_messages=True)
    async def embed(self, ctx, *, args):
        if ctx.author.id == 556836294710525952:
            embed = discord.Embed(title='hello zero', color=0x71368a)
            embed.add_field(name='', value=args, inline=False)

            await ctx.channel.send(embed=embed)

    @tasks.loop(seconds=60)
    async def check_rateup_embed(self):
        global log_ok
        global general_channel
        global embed_message_general
        global embed_message_help
        global help_channel

        embed = rateup_embed()
        await embed_message_general.edit(embed=embed)
        await embed_message_help.edit(embed=embed)

        # log_channel = self.bot.get_channel(1319074955492589649)
        # if not log_ok and datetime.datetime.now(tz=pytz.utc).hour == 14:
        #     log_ok = 1
        #     async for message in log_channel.history(limit=None):
        #         await message.delete()
        #         await asyncio.sleep(1)

    @tasks.loop(seconds=1)
    async def check_void_deals_daily(self):
        global void_plus_channel

        if should_send_deals_today():
            embed, file = build_embed_today_deals()
            pings = build_void_deals_ping()

            await void_plus_channel.send(pings, embed=embed, file=file)

    @tasks.loop(seconds=30)
    async def check_void_deals_embed(self):
        global void_plus_channel
        global void_plus_message

        # print(should_update_pin_today())
        if should_update_pin_today():
            embed, file = build_embed_pinned_message()
            await void_plus_message.edit(embed=embed, attachments=[file])

    @check_void_deals_embed.before_loop
    @check_void_deals_daily.before_loop
    async def before_check_void_deals_embed(self):
        global void_plus_channel
        global void_plus_message

        print("se asteapta void deals")
        await self.bot.wait_until_ready()

        void_plus_channel = await self.bot.fetch_channel(952006398076657664)
        void_plus_message = await void_plus_channel.fetch_message(1543577334374735883)

    @check_rateup_embed.before_loop
    async def before_check_rateup_embed(self):
        global general_channel
        global embed_message_general
        global embed_message_help
        global help_channel

        print("se asteapta rateup")
        await self.bot.wait_until_ready()
        general_channel = await self.bot.fetch_channel(570929677732937740)
        help_channel = await self.bot.fetch_channel(696035168414072913)

        embed_message_general = await general_channel.fetch_message(1369768813272371210)
        embed_message_help = await help_channel.fetch_message(1453161876375601196)

    # @commands.command()
    # @commands.has_permissions(administrator=True)
    # async def angel(self, ctx, *, arg):
    #     print(arg)
    #     channel = self.bot.get_channel(1240742251420712990)
    #     if ctx.author.id != 839495136500514886:
    #         await channel.send(f"**{ctx.author}** ({ctx.author.id}): **{arg}**")
    #         await ctx.channel.send(arg)

    #     await ctx.message.delete()

    @commands.Cog.listener()
    async def on_message_edit(self, message_before, message_after):
        if "whar" in message_after.content.lower() or "whatr" in message_after.content.lower():
            await message_after.delete()

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.guild_id == 570929677732937738:
            guild = await self.bot.fetch_guild(payload.guild_id)
            channel = await guild.fetch_channel(payload.channel_id)
            message = await channel.fetch_message(payload.message_id)

            hasCrocodile, hasSaxophone = False, False
            hasEagle, hasAmerica = False, False

            for reaction in message.reactions:
                emoji = str(reaction.emoji)  # str or Emoji
                count = reaction.count
                me = reaction.me  # did the bot react?

                if "🐊" in emoji or "crocodile" in emoji:
                    hasCrocodile = True

                if "🎷" in emoji or "saxophone" in emoji:
                    hasSaxophone = True

                if "🦅" in emoji:
                    hasEagle = True

                if "🇺🇸" in emoji:
                    hasAmerica = True

                print(f"Emoji: {emoji} | Count: {count} | Bot reacted: {me}")

            if hasCrocodile and hasSaxophone:
                print(payload.user_id)
                user = await self.bot.fetch_user(payload.user_id)
                await user.send("🇫🇷")
                print(f"sent french to {user.display_name}")

            if hasAmerica and hasEagle:
                user = await self.bot.fetch_user(payload.user_id)
                await user.send("🍔")

        if payload.guild_id == 570929677732937738 and payload.user_id in [1174101270471114864, 685600652633964603,
                                                                          1381989758418419805]:
            await asyncio.sleep(5)
            user, user_id = payload.member.name, payload.user_id
            channel = self.bot.get_channel(payload.channel_id)
            log_channel = self.bot.get_channel(1352323971860795393)
            message = await channel.fetch_message(payload.message_id)

            string = (f'# {user} {user_id} #{channel.name}\n'
                      f'**Reacted "{payload.emoji.name}" to the message:** \n"`{message.content}`"')
            # if payload.emoji.name.lower() in emoji_list:
            #     string += " <@556836294710525952>"

            string += '\n~~                                        ~~'

            await log_channel.send(string)
            await asyncio.sleep(5)

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def kuro(self, ctx, *, arg):
        user = self.bot.get_user(556836294710525952)
        await user.send(arg)
        print('am primit')

    @commands.command()
    @commands.has_permissions(administrator=True)
    async def gala(self, ctx):
        user = await self.bot.fetch_user(313692765429170177)
        dm = await user.create_dm()

        async for message in dm.history(limit=9999):
            print(
                message.author.id,
                message.content,
                message.created_at
            )
            if message.attachments:
                for attachment in message.attachments:
                    print(attachment.url)

    @commands.command()
    async def ask(self, ctx):
        # if ctx.guild.id == 570929677732937738 and ctx.author.id != 556836294710525952:
        # return
        try:
            if ctx.guild.id == 570929677732937738 and ctx.author.id != 556836294710525952:
                return
            idk = randint(1, 2)
            if idk == 1:
                await ctx.reply("<a:yescat:1422854452947189811>", mention_author=False)
            else:
                await ctx.reply("<a:NoNoNoNoNoNo:1422854397066608672>", mention_author=False)
        except:
            idk = randint(1, 2)
            if idk == 1:
                await ctx.reply("<a:yescat:1279088548162572319>", mention_author=False)
            else:
                await ctx.reply("<a:NoNoNoNoNo:1279088570350571673>", mention_author=False)

    # @commands.command()
    # @commands.has_permissions(administrator=True)
    # async def alpha_history(self, ctx, channel_id):
    #     data = datetime.datetime(2025, 8, 20, tzinfo=pytz.utc)
    #     channel = self.bot.get_channel(int(channel_id))
    #     counter = 0
    #     start = time.time()
    #     matrix = []
    #
    #     async for message in channel.history(limit=None, after=data):
    #         if message.author.id == 151495292418654210:
    #             continue
    #
    #         counter += 1
    #         filtered_text = [message.author.display_name, message.author.name, message.created_at.strftime("%Y-%m-%d %H:%M:%S"), str(message.author.id), str(message.content)]
    #         matrix.append(filtered_text)
    #         print(filtered_text)
    #
    #     dump_all_info_alpha_sheet(matrix)
    #
    #     end = time.time()
    #     await ctx.reply(f"{counter} messages found in <#{1102311924735168517}> in {format(end - start, '.2f')}s!")

    @commands.Cog.listener()
    async def on_message_delete(self, message):
        if message.author.bot or message.guild.id != 570929677732937738:
            return

        canal = self.bot.get_channel(1352323971860795393)
        await canal.send(f'# {message.author} {message.author.id} #{message.channel} (deleted)\n'
                         f'"`{message.content[:1900]}`"')

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.id == 1135983715646976111:
            return

        try:
            if message.guild.id in [1030490217855074304, 570929677732937738, 748126143584141332, 1134464290477330432,
                                    1412320952678613043]:
                print(f"{message.author} imparte intelepciune: '{message.content}', #{message.channel}")
        except Exception as e:
            print(f"{message.author} imparte intelepciune: '{message.content}' DM")

        if message.guild.id in [570929677732937738, 993818190008287283, 1507129472682426459]:
            z = randint(1, 1000)
            zplus = randint(1, 10000)
            kurukuru_jackpo = randint(1, 100_000)
            kurukuru2 = 0
            dancyreply = randint(1, 5000)
            dancygif = randint(1, 50_000)
            dancyspam = randint(1, 500_000)
            dancybread = randint(1, 1_000_000)

            if (message.author.id == 556836294710525952 and str(
                    message.content).lower() == "hmm i think im gonna get a bread now."):
                kurukuru_jackpo = 100000

            if message.author.id == 977660878080057344:
                dancyspam = 0
                dancybread = 0

            if message.channel.id not in [1367130635801722972]:
                if z == 1000 or str(message.channel) == "amogus-testing" and message.channel.id:
                    await message.add_reaction("<a:kurukuru:1113242215083421707>")
                    await update(str(message.author.id), str(message.author), 1)
                    kurukuru2 = randint(1, 5)
                    if kurukuru2 == 5 or str(message.channel) == "amogus-testing":
                        await message.add_reaction("<a:kurukuru2:1139252590278889529>")
                        await update(str(message.author.id), str(message.author), 2)

                if message.channel.id not in [696035168414072913, 1069249122428780636, 1367130635801722972]:
                    if kurukuru_jackpo == 100000:
                        if message.author.id == 977660878080057344:
                            kurukuru_jackpo = 0
                        else:
                            await message.reply("https://tenor.com/view/kuru-kuru-gif-10882574602170874277",
                                                mention_author=False)

                            await update(str(message.author.id), str(message.author), 4)

                    if zplus == 10000 or str(message.channel) == "amogus":
                        await message.reply("<a:kurukuru:1113242215083421707>", mention_author=False)
                        await update(str(message.author.id), str(message.author), 3)

                    if dancyreply == 5000 or str(message.channel) == "amogus":
                        await message.reply("<a:dancy:1461348000977653760>", mention_author=False)
                        await update(str(message.author.id), str(message.author), 5)

                    if dancygif == 50_000 or str(message.channel) == "amogus":
                        await message.reply("https://cdn.discordapp.com/emojis/1458461038889664523.gif?size=1024",
                                            mention_author=False)
                        await update(str(message.author.id), str(message.author), 6)

                    if dancyspam == 500_000 or str(message.channel) == "amogus":
                        await message.reply(f"{'<a:dancy:1461348000977653760>' * 10}", mention_author=False)
                        await update(str(message.author.id), str(message.author), 7)

                    if dancybread == 1_000_000 or str(message.channel) == "amogus":
                        await message.reply(f"{'<a:dancy:1461348000977653760>' * 10}",
                                            file=discord.File("kuru-kuru.gif"), mention_author=False)
                        await update(str(message.author.id), str(message.author), 8)

                if zplus == 10000 or kurukuru_jackpo == 100000 or z == 1000 or dancyreply == 5000 or dancygif == 50_000 or dancyspam == 500_000 or dancybread == 1_000_000:
                    chanel = self.bot.get_channel(1224041578407002153)
                    await chanel.send(file=discord.File("data.json"))

                    await update_wrapped_data("kurukuru", z == 1000, kurukuru2 == 5, zplus == 10000,
                                              kurukuru_jackpo == 100000, username=str(message.author),
                                              user_id=message.author.id)
                    chanel = self.bot.get_channel(1456699085422727402)
                    await chanel.send(file=discord.File("wrapped.json"))

async def setup(bot):
    await bot.add_cog(Funni(bot))