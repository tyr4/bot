import pathlib

import discord
from discord.ext import commands, tasks
from random import randint
import asyncio
from datetime import datetime, timezone, timedelta
import json

from utils.wrapped_save import update_wrapped_data, update_kuru_data
from chestii.void_deals import build_embed_today_deals, should_send_deals_today, build_void_deals_ping, \
    build_embed_pinned_message, should_update_pin_today

log_ok = 0
kuru_lock = asyncio.Lock()

with open('update_list.json', 'r+') as json_file:
    update_list = json.load(json_file)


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

KURU_GUILDS = {570929677732937738, 993818190008287283}

NO_ROLL_CHANNELS = {1367130635801722972}  # nothing happens here at all
# only kurus 1 and 2 (the reactions) can happen in these, the replies (3-8) are blocked
NO_REPLY_CHANNELS = NO_ROLL_CHANNELS | {696035168414072913, 1069249122428780636}

BREAD_USER = 556836294710525952
BREAD_PHRASE = "hmm i think im gonna get a bread now."  # guarantees kuru 4 for BREAD_USER

# test channels (matched by name) that guarantee these kurus on every message
FORCED_KURUS = {
    "amogus-testing": {1, 2},
    "amogus": {3, 5, 6, 7, 8},
}

KURUKURU = "<a:kurukuru:1113242215083421707>"
KURUKURU2 = "<a:kurukuru2:1139252590278889529>"
DANCY = "<a:dancy:1461348000977653760>"

# kuru type -> (1-in-N odds, reply content, attach kuru-kuru.gif?)
# kurus 1 and 2 are reactions and are handled separately
REPLY_KURUS = {
    3: (10_000, KURUKURU, False),
    4: (100_000, "https://tenor.com/view/kuru-kuru-gif-10882574602170874277", False),
    5: (5_000, DANCY, False),
    6: (50_000, "https://cdn.discordapp.com/emojis/1458461038889664523.gif?size=1024", False),
    7: (500_000, DANCY * 10, False),
    8: (1_000_000, DANCY * 10, True),
}

DATA_BACKUP_CHANNEL = 1224041578407002153
WRAPPED_BACKUP_CHANNEL = 1456699085422727402


def roll(odds: int) -> bool:
    return randint(1, odds) == odds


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
            string += '\n~~                                        ~~'

            await log_channel.send(string)
            await asyncio.sleep(5)


    @commands.command()
    async def ask(self, ctx):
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

    async def roll_kurus(self, message: discord.Message):
        if message.channel.id in NO_ROLL_CHANNELS:
            return

        author = message.author
        test_forced = FORCED_KURUS.get(str(message.channel), set())

        forced = set(test_forced)
        if author.id == BREAD_USER and message.content.lower() == BREAD_PHRASE:
            forced.add(4)

        def hit(kuru_type: int, odds: int) -> bool:
            return kuru_type in forced or roll(odds)

        hits = []

        async def award(kuru_type: int):
            hits.append(kuru_type)
            await update(str(author.id), str(author), kuru_type)

        # kuru 1 (reaction), and kuru 2 (second reaction) only if 1 happened
        if hit(1, 1000):
            await message.add_reaction(KURUKURU)
            await award(1)

            if hit(2, 5):
                await message.add_reaction(KURUKURU2)
                await award(2)

        # kurus 3-8 (replies)
        if message.channel.id not in NO_REPLY_CHANNELS:
            for kuru_type, (odds, content, with_file) in REPLY_KURUS.items():
                if not hit(kuru_type, odds):
                    continue

                extra = {"file": discord.File("kuru-kuru.gif")} if with_file else {}
                await message.reply(content, mention_author=False, **extra)
                await award(kuru_type)

        # backups + wrapped, only for real awards (not the test channels)
        if hits and not test_forced:
            await self.bot.get_channel(DATA_BACKUP_CHANNEL).send(file=discord.File("data.json"))

            await update_kuru_data(hits, user=author)

            await self.bot.get_channel(WRAPPED_BACKUP_CHANNEL).send(file=discord.File("wrapped.json"))

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
        if message.author.id == 1135983715646976111:
            return

        if message.guild and message.guild.id in KURU_GUILDS:
            await self.roll_kurus(message)

async def setup(bot):
    await bot.add_cog(Funni(bot))