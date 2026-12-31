import re
import discord

def get_kuru_emote_and_description_by_index(index):
    if index == 1:
        return "<a:kurukuru:1113242215083421707> Reaction"
    elif index == 2:
        return "<a:kurukuru2:1139252590278889529> Reaction"
    elif index == 3:
        return "<a:kurukuru:1113242215083421707> Reply"
    elif index == 4:
        return "<a:kurukurubread:1583563456064393457> GIF Reply"
    elif index == 5:
        return "<a:dancy:1583562759071604786> Reply"
    elif index == 6:
        return "<a:dancy:1583562759071604786> GIF"
    elif index == 7:
        return "<a:dancy:1583562759071604786> Spam"
    elif index == 8:
        return "<a:dancy:1583562759071604786> Bread"

def get_emote_from_guild(guild: discord.Guild | None, pattern: str, to_match: list[str]) -> list[discord.Emoji | None]:
    if guild is None:
        return [None] * len(to_match)

    emoji_map = {}
    to_match = [name.replace(" ", "") for name in to_match]

    for emoji in guild.emojis:
        stripped, count = re.subn(pattern, "", emoji.name, flags=re.IGNORECASE)

        if count:
            emoji_map[stripped.strip("_").lower()] = emoji

    return [emoji_map.get(name.lower()) for name in to_match]

