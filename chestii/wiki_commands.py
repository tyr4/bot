import asyncio
import json
import os
import pathlib
import re

import discord
import requests
from discord.ext import commands
from discord import app_commands
from rapidfuzz import process, fuzz

from chestii.sheet import get_event_week_data
from chestii.sheet import build_reset_times_embed
from utils.wrapped_save import update_wrapped_data

WIKI_URL = "https://daysbygone.wiki.gg/wiki"
PAGE_LIST_URL = "https://daysbygone.wiki.gg/api.php?action=query&list=allpages&aplimit=500&format=json"
PAGE_ANCHORS_URL = "https://daysbygone.wiki.gg/api.php?action=parse&prop=sections&format=json&page=REPLACEME"
headers = {"User-Agent": "Silwuf/1.0 (User:Tyrael; cevamail@gmail.com)"}
REPLACE_TOKEN = "REPLACEME"
ABBREVIATIONS_PATH = "abbreviations.json"
MATCH_THRESHOLD = 70

bot_ref: commands.Bot | None = None


def get_wiki_deals_basic_embed():
    embed = discord.Embed(title="Wiki Commands <a:kafkakurukuru:1118233531110412461>", color=0x71368a)
    embed.set_footer(text="If you spot any issues with this bot, please ping '@_tyrael.'",
                     icon_url="https://cdn.discordapp.com/emojis/1139252590278889529.gif")

    return embed


def get_page_list_json():
    response = requests.get(PAGE_LIST_URL, headers=headers)

    return response.json()


def get_page_list():
    response = get_page_list_json()
    all_pages = []
    exclusion_list = ["days bygone - castle defense wiki",
                      "days bygone - castle defense wiki/about",
                      "days bygone - castle defense wiki/contribute",
                      "days bygone - castle defense wiki/external",
                      "days bygone - castle defense wiki/pages",
                      "days bygone - castle defense wiki/welcome",
                      "example character",
                      "multiinfobox/core",
                      ]

    for page in response['query']['allpages']:
        name = page['title']

        if name.lower() not in exclusion_list:
            all_pages.append(name)

    return all_pages


def get_page_anchors_json(parent_page):
    full_url = PAGE_ANCHORS_URL.replace(REPLACE_TOKEN, parent_page)
    response = requests.get(full_url, headers=headers)

    return response.json()


def get_page_anchors(parent_page):
    response = get_page_anchors_json(parent_page)
    results = []

    for anchor in response['parse']['sections']:
        results.append(anchor['anchor'])

    return results


def command_to_page_matcher(command: str):
    if len(command) < 3:
        return []

    all_pages = get_page_list()
    lookup = {p.lower(): p for p in all_pages}
    choices = list(lookup.keys())

    results = process.extract(command.lower(), choices, scorer=fuzz.WRatio, limit=5)
    # print(results)
    if results[0][1] < MATCH_THRESHOLD:
        return []

    return [(lookup[match], score, idx) for match, score, idx in results]


def command_to_page_anchor_matcher(command: list[str], parent_page: str | None = None):
    # if len(command) != 2 or len(command[0]) < 3:
    #     return []

    pages = command_to_page_matcher(command[0])
    full_command = ""

    for cmd in command[1:]:
        full_command += cmd
        full_command += " "

    if not pages:
        return []

    best_match = pages[0][0]
    page_anchors = get_page_anchors(best_match)

    if not page_anchors:
        return pages

    lookup = {p.lower(): p for p in page_anchors}
    choices = list(lookup.keys())

    results = process.extract(full_command.lower(), choices, scorer=fuzz.WRatio, limit=5)
    if results[0][1] < MATCH_THRESHOLD:
        return pages

    return [pages[0], [(lookup[match], score, idx) for match, score, idx in results]]

def page_to_all_anchors_matcher(command: str):
    command = expand_command(command)
    output = ""

    matches = command_to_page_matcher(command)
    if not matches:
        return

    best_match = matches[0][0]
    page_anchors = get_page_anchors(best_match)

    for anchor in page_anchors:
        output += f"-# **[{best_match.replace("_", " ")} -> {anchor.replace("_", " ")}](<{build_wiki_link_from_raw(best_match, anchor)}>)**\n"

    return output

async def parse_all_headers(message: discord.Message):
    parts = message.content.lower().split(" ")
    index = parts.index("?headers")
    page = parts[index + 1] if len(parts) >= index + 1 else None

    if page is None:
        return

    output = page_to_all_anchors_matcher(page)
    await message.channel.send(output)

def page_to_emote_matcher(guild_id, page_name) -> discord.Emoji | None:
    guild = bot_ref.get_guild(guild_id)
    emojis = guild.emojis
    emoji_names = [emoji.name for emoji in emojis]
    clean_names = []

    for emoji in emoji_names:
        if emoji.find("Hero_") != -1:
            clean_names.append(emoji.replace("Hero_", ""))
    # clean_names = [emoji.replace("Hero_", "") for emoji in emoji_names]

    result = process.extract(page_name, clean_names, scorer=fuzz.WRatio, limit=5)
    if result[0][1] < 70:
        return None

    emoji: str = result[0][0]

    return emojis[emoji_names.index(f"Hero_{emoji}")]


def expand_command(content: str) -> str:
    abbreviations = load_abbreviations()
    words = content.split()

    expanded = [abbreviations.get(word, word) for word in words]

    return " ".join(expanded)


async def parse_message(message: discord.Message):
    exclusion_list = [
        "evl",
        "tyr",
        "death",
        "rateup",
        "darksheet",
        "events",
        "wtcalc",
        "halloween",
        "mammoths",
        "deals"
    ]

    pattern = r"[?]\w+(?:\s+\S+){0,2}"
    # content = expand_command(message.content)
    for match in re.finditer(pattern, message.content):
        raw = match.group(0)
        raw_list = raw.split()

        # removes matches like "??? words"
        if " " in raw_list[0]:
            return

        for exclusion in exclusion_list:
            if exclusion in raw_list:
                return

        no_prefix_list = expand_command(raw.lstrip("?#")).split()

        # removes gibberish matches
        if len(no_prefix_list[0]) > 18:
            return


        result = command_to_page_anchor_matcher(no_prefix_list)

        if not result:
            continue

        url = build_wiki_link_from_page(result)
        await send_message(message, url, result)


def build_wiki_link_from_page(result):
    parent_page = result[0]
    anchor = None

    if len(result) == 2:
        anchor = result[1]

    fixed_parent = parent_page[0].replace(" ", "_")
    best_anchor = anchor[0][0] if anchor else ''

    page_link = f"{WIKI_URL}/{fixed_parent}#{best_anchor}"

    return page_link

def build_wiki_link_from_raw(page_name, anchor_name):
    return f"{WIKI_URL}/{page_name}#{anchor_name}"

async def send_message(message, url, result):
    if not result:
        return

    formatted = ''
    parent_page_name = result[0][0]
    anchor_name = result[1][0][0]
    emoji = page_to_emote_matcher(message.guild.id, parent_page_name)

    if emoji:
        formatted += f"<:{emoji.name}:{emoji.id}> "

    if len(result) == 2:
        formatted += f"**[{parent_page_name} -> {anchor_name.replace("_", " ")}](<{url}>)**"
    else:
        formatted += f"**[{parent_page_name}](<{url}>)**"

    await message.reply(formatted, mention_author=False)


def load_abbreviations() -> dict:
    if not os.path.exists(ABBREVIATIONS_PATH):
        return {}

    with open(ABBREVIATIONS_PATH, "r") as f:
        return json.load(f)


def save_abbreviation(data) -> None:
    path = pathlib.Path(ABBREVIATIONS_PATH)
    tmp = path.with_suffix(".tmp")

    with tmp.open("w") as f:
        json.dump(data, f, indent=4)

    tmp.replace(ABBREVIATIONS_PATH)


def add_abbreviation(abbreviated: str, original: str):
    embed = get_wiki_deals_basic_embed()

    print(original.split(), abbreviated.split())
    if len(abbreviated.split()) > 1:
        embed.add_field(name="Error!", value="Input can only be one word long", inline=False)
        return embed

    data = load_abbreviations()
    data[abbreviated] = original

    save_abbreviation(data)
    embed.add_field(name="Success!", value=f"Added **\"{abbreviated}\"** as **\"{original}\"**!", inline=False)

    return embed


def remove_abbreviation(abbreviated: str):
    embed = get_wiki_deals_basic_embed()

    if len(abbreviated.split()) > 1:
        embed.add_field(name="Error!", value="Input can only be one word long", inline=False)
        return embed

    data = load_abbreviations()
    popped = data.pop(abbreviated, None)

    if popped:
        save_abbreviation(data)
        embed.add_field(name="Success!", value=f"Removed **\"{abbreviated}\"** as **\"{popped}\"**!", inline=False)
    else:
        embed.add_field(name="Error!", value="No such abbreviation!", inline=False)

    return embed


def list_abbreviations():
    embed = get_wiki_deals_basic_embed()
    data = load_abbreviations()

    formatted = "```\n"
    column_length = 10

    for key, value in data.items():
        spaces = " " * (column_length - len(key))
        formatted += f"{key}:{spaces}{value}\n"

    formatted += "```"

    embed.add_field(name="All abbreviations", value=formatted, inline=False)
    return embed


class WikiCommands(commands.GroupCog, name="wiki_helper"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        super().__init__()

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.id in [1100716645875466270, 1135983715646976111]:
            return
        if message.guild.id not in [570929677732937738, 993818190008287283, 1507129472682426459, 897064561113456681]:
            return

        message_lower = message.content.lower()

        if "?gala" in message_lower:
            await message.reply(
                f"An updated gala for players at 0-36k like <@977660878080057344> and me: [THE NEW GALA](<https://docs.google.com/document/d/1ZBD3OQuU0kuBt3L-s7zq__QWxjnge1meVs5B_nke9nM/edit?tab=t.0>)\n\n"
                "If you only want to use the command for yourself, you can use it in <#699337693238263900> or find the link in <#637933543699513367>",
                mention_author=False)
            await update_wrapped_data("?gala", message.author)

        elif "?evl" in message_lower:
            await message.reply(
                f"An updated evl for players at 0-36k like <@553194887701331969> and me: [THE NEW EVL](<https://docs.google.com/document/d/1ZBD3OQuU0kuBt3L-s7zq__QWxjnge1meVs5B_nke9nM/edit?tab=t.0>)\n\n"
                "If you only want to use the command for yourself, you can use it in <#699337693238263900> or find the link in <#637933543699513367>")
            await update_wrapped_data("?evl", message.author)

        elif "?website" in message_lower:
            await message.reply(f"DBG Site with most sheets/formulas: https://dbg-calculator.vercel.app",
                                mention_author=False)
            await update_wrapped_data("?cyber", message.author)

        elif "?tyr" in message_lower:
            await message.reply(
                "Updated Optimal Rewind Calculator with stats calculations: <https://docs.google.com/spreadsheets/d/1ChZHbUy914-4r9vvcjviKCUfBqnJKiUvpnsG321XoWM/edit?gid=0#gid=0>",
                mention_author=False)
            await update_wrapped_data("?tyr", message.author)

        elif "?death" in message_lower:
            await message.channel.send("<@674287880981708821> Hi hi hello")

            await asyncio.sleep(6)

            await message.channel.send("<@674287880981708821> Once more for good measure")

            await update_wrapped_data("?death", message.author)

        elif "?darksheet" in message_lower:
            await message.reply(
                "You can find all Dark Tome buff values and costs here: <https://docs.google.com/spreadsheets/d/1Q1c3qUT74m3kT6ePJOm-Nib05v7I1Ua5AB9XdKn6HME/edit?gid=0#gid=0>",
                mention_author=False)
            await update_wrapped_data("?darksheet", message.author)

        elif "?events" in message_lower:
            embed = get_event_week_data()

            await message.reply(mention_author=False, embed=embed)
            await update_wrapped_data("?events", message.author)

        elif "?wtcalc" in message_lower:
            text = "<:WT_Apple:1019750592001867867> **[World Tree Calculator](<https://docs.google.com/spreadsheets/d/1A-J5gifZtwgBL1_WzR9eXIM4InxccwyIc5f998ZPKXM/edit?gid=548764124#gid=548764124>)** <:WT_Apple:1019750592001867867>  /  *[[Alternative Calc in Browser]](https://dbg-calculator.vercel.app/pages/worldtree.html)*\n" \
                   "Use this to figure out where to invest your apples for the most optimal days of damage & Monarch's WT Planner to plan out your next World Tree Build! \n" \
                   "(short guide on how to use it here: https://discord.com/channels/570929677732937738/1191279847427817482/1458890737193193688) \n" \
                   "-# Don't forget you have to make a copy! If you're on phone, you have to download the Google Sheets app"

            await message.reply(text, mention_author=False)
            await update_wrapped_data("?wtcalc", message.author)

        elif "?halloween" in message_lower:
            await message.reply(
                "Halloween Event Boss Team: <:Hero_DarkMerlin:703020537089097789> <:Hero_Mikhail:703033570402238495> <:Hero_Max:703017718835838997> <:Hero_Dewitt:703020422005915658> <:Hero_Saul:1487964931335917628> <:Hero_Garp:1470568911358656678> (decent for all difficulties)\n" \
                "For Insane, 15* <:Hero_DarkMerlin:703020537089097789> is required\n\n" \
                "For more info regarding the event, check out the **[Halloween Event](<https://daysbygone.wiki.gg/wiki/Halloween_Event#>)** wiki page", mention_author=False)
            await update_wrapped_data("?halloween", message.author)

        elif "?mammoths" in message_lower:
            if message.author.id != 954082451762847746:
                await message.reply("https://tenor.com/view/woolly-mammoth-aio-ai-vi!deo-gif-2546557529878141509",
                                    mention_author=False)
                await update_wrapped_data("?mammoths", message.author)

        elif "?guide" in message_lower or "?rateup" in message_lower:
            pass

        elif "?reset" in message_lower:
            embed = build_reset_times_embed()

            await message.reply(embed=embed, mention_author=False)
            await update_wrapped_data("?reset", message.author)

        elif "?companion" in message_lower or "?homme" in message_lower:
            await message.reply("Hommee's DBG Companion: <https://dbg.alexgerson.com/>", mention_author=False)
            await update_wrapped_data("?companion", message.author)

        elif "?headers" in message_lower:
            await parse_all_headers(message)

        else:
            message.content = re.sub(r'(?:https?://|www\.)\S+', '', message.content)
            await parse_message(message)
            # print(response)

    @app_commands.command(name="add_abbreviation", description="Add an abbreviation for a longer page name")
    @app_commands.checks.has_any_role("test", "Wiki-helper", "FAQ-helper", "Moderator", "Admin")
    async def add_wiki_abbreviation(self, interaction: discord.Interaction, abbreviated: str, original_name: str,
                                    invisible: bool = True):
        embed = add_abbreviation(abbreviated, original_name)

        if invisible is True or interaction.channel.name not in ["bot", "bot-commands"]:
            await interaction.response.send_message(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed)

    @app_commands.command(name="remove_abbreviation", description="Remove an abbreviation for a longer page name")
    @app_commands.checks.has_any_role("test", "Wiki-helper", "FAQ-helper", "Moderator", "Admin")
    async def remove_wiki_abbreviation(self, interaction: discord.Interaction, abbreviated: str,
                                       invisible: bool = True):
        embed = remove_abbreviation(abbreviated)

        if invisible is True or interaction.channel.name not in ["bot", "bot-commands"]:
            await interaction.response.send_message(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed)

    @app_commands.command(name="list_abbreviations", description="List all abbreviations corresponding to page names")
    async def list_wiki_abbreviations(self, interaction: discord.Interaction, invisible: bool = True):
        embed = list_abbreviations()

        if invisible is True or interaction.channel.name not in ["bot", "bot-commands"]:
            await interaction.response.send_message(embed=embed, ephemeral=True)
        else:
            await interaction.response.send_message(embed=embed)

    @add_wiki_abbreviation.error
    async def add_wiki_abbreviation_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingAnyRole):
            await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
        else:
            raise error

    @remove_wiki_abbreviation.error
    async def remove_wiki_abbreviation_error(self, interaction: discord.Interaction,
                                             error: app_commands.AppCommandError):
        if isinstance(error, app_commands.MissingAnyRole):
            await interaction.response.send_message("You don't have permission to use this command.", ephemeral=True)
        else:
            raise error


async def setup(bot: commands.Bot) -> None:
    global bot_ref
    bot_ref = bot

    await bot.add_cog(WikiCommands(bot))

# print(parse_message("wow cool ?text and wowowoww cool ?stuff text ?skills but maybe ?daryon pros"))