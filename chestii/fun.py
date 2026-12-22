from collections import Counter

import discord
import random
from discord.ext import commands
from discord import app_commands

from PIL import Image, ImageSequence
import asyncio
import json


from utils.wrapped_save import update_wrapped_data
from utils.wrapped_save import load_wrapped_data
from utils.emote_getter import get_kuru_emote_and_description_by_index

cooldown = False
leaderboard_spots = [":first_place:", ":second_place:", ":third_place:", ":four:", ":five:", ":six:", ":seven:", ":eight:", ":nine:", ":keycap_ten:"]
data = None

def load_yearly_wrapped_data():
    d = load_wrapped_data()["2026"]
    return d

def get_kuru_dict_key_by_value(value) -> str:
    if value == 1:
        return "kurureact1"
    elif value == 2:
        return "kurureact2"
    elif value == 3:
        return "kuruemote"
    elif value == 4:
        return "kurugif"
    elif value == 5:
        return "dancyreply"
    elif value == 6:
        return "dancygif"
    elif value == 7:
        return "dancyspam"
    else:
        return "dancybread"

def kurukuru_leaderboard(user: int, mode: int):
    with open('data.json', 'r') as json_file:
        data = json.load(json_file)
        kuru = get_kuru_dict_key_by_value(mode)
        global_output = ""
        self_output = ""

        if kuru is None:
            return 0

        lb_name = {
                    1: "Kurukuru Reaction #1",
                    2: "Kurukuru Reaction #2",
                    3: "Kurukuru Emote Reply #1",
                    4: "Kurukuru GIF Reply #1",
                    5: "Dancy Reply",
                    6: "Dancy GIF",
                    7: "Dancy Spam",
                    8: "Dancy Bread"
                   }

        embed = discord.Embed(title=f"{lb_name[mode]} Leaderboard <a:kafkakurukuru:1118233531110412461>", color=0x71368a)
        embed.add_field(name="__Kurukuru chances__",
                        value=f"On any message, you have:\n"
                              f"{get_kuru_emote_and_description_by_index(1)} - `1/1.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(2)} - `1/5` Chance (if you get the first one)\n"
                              f"{get_kuru_emote_and_description_by_index(3)} - `1/10.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(4)} - `1/100.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(5)} - `1/5.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(6)} - `1/50.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(7)} - `1/500.000` Chance\n"
                              f"{get_kuru_emote_and_description_by_index(8)} - `1/1.000.000` Chance\n"
                              f"", inline=False)

        sorted_data = sorted(data.items(), key=lambda x: x[1].get(kuru, 0), reverse=True)
        for i, (key, value) in enumerate(sorted_data):
            spot = f"#{i + 1}" if i >= 10 else leaderboard_spots[i]
            count = value.get(kuru, 0)

            if mode == 1 or mode == 2:
                if count == 1:
                    react = "Reaction"
                else:
                    react = "Reactions"
            else:
                if count == 1:
                    react = "Reply"
                else:
                    react = "Replies"

            if key == str(user):
                self_output = f"{spot} <@{key}> ({value['name']}) - {count} {react}"
                if i >= 10:
                    break
            if i < 10 and count != 0:
                global_output += f"{spot} <@{key}> ({value['name']}) - {count} {react}\n"

        embed.add_field(name="**TOP 10**", value=global_output, inline=False)
        if self_output:
            embed.add_field(name="You", value=self_output, inline=False)
        else:
            embed.add_field(name="You", value="Nothing here :(", inline=False)

        embed.set_footer(text="If you spot any issues with this bot, please ping '@_tyrael.'",
                         icon_url="https://cdn.discordapp.com/emojis/1139252590278889529.gif")

        return embed

def funni_gif(input):
    gif_path = "stab_empty.gif"
    gif = Image.open(gif_path)

    input_image = Image.open(input)
    input_image = input_image.convert("RGBA")

    new_size = (140, 140)
    input_image = input_image.resize(new_size)
    input_image = input_image.rotate(-25, expand=True)

    frames = []
    for frame_number, frame in enumerate(ImageSequence.Iterator(gif)):
        new_frame = frame.copy()
        stab_frame = Image.open(f'frames/frame_{frame_number}.png').convert("RGBA")
        middle_x = new_frame.width // 6
        middle_y = new_frame.height // 6

        if frame_number == 0:
            position = (middle_x - 12, middle_y - input_image.height // 6)
        elif frame_number == 2:
            position = (middle_x + 3, middle_y - input_image.height // 6)
        elif frame_number == 3:
            position = (middle_x + 13, middle_y - input_image.height // 6)
        elif frame_number in range(4, 10):
            position = (middle_x - 12, middle_y - input_image.height // 6)
        elif frame_number == 10:
            position = (middle_x + 12, middle_y - input_image.height // 6)
        elif frame_number == 11:
            position = (middle_x + 32, middle_y - input_image.height // 6)
        elif frame_number == 12:
            input_image = input_image.rotate(-10, expand=True)
            position = (middle_x, middle_y + (input_image.height // 6) - 20)
        elif frame_number == 43:
            input_image = input_image.rotate(20, expand=True)
            position = (middle_x - 15, middle_y + (input_image.height // 6) - 7)
        elif frame_number == 44:
            position = (middle_x - 35, middle_y + (input_image.height // 6) - 55)
        elif frame_number == 45:
            position = (middle_x - 45, middle_y + (input_image.height // 6) - 65)
        elif frame_number == 46:
            input_image.rotate(-5, expand=True)
            position = (middle_x - 52, middle_y - input_image.height // 6 - 22)
        elif frame_number == 47:
            input_image.rotate(5, expand=True)
            position = (middle_x - 62, middle_y - input_image.height // 6 - 32)
        elif frame_number in (48, 53):
            position = (middle_x - 62, middle_y - input_image.height // 6 - 32)

        new_frame.paste(input_image, position, input_image) if frame_number not in range(13, 43) else None
        new_frame.paste(stab_frame, (0, 0), stab_frame)
        frames.append(new_frame)

    for frame in frames:
        frame = frame.convert('P', palette=Image.ADAPTIVE)
    frames[1].save("output.gif", save_all=True, append_images=frames[1:], loop=gif.info['loop'], disposal=2)

def funni_pet(input):
    gif_path = "pet_template.gif"
    gif = Image.open(gif_path)

    input_image = Image.open(input)
    input_image = input_image.convert("RGBA")

    new_size = (128, 128)
    input_image = input_image.resize(new_size)
    original_width, original_height = input_image.size

    frames = []
    i = 1.1
    j = 1
    idk = 6
    for frame_number, frame in enumerate(ImageSequence.Iterator(gif)):
        new_frame = frame.copy()
        pet_frame = Image.open(f'pet_frames/frame_{frame_number + 1}.png').convert("RGBA")
        if frame_number <= 5:
            input_image = input_image.resize((int(original_width * i), int(original_height * j)))
            i += 0.03
            j -= 0.05
        else:
            i -= 0.05
            j += 0.05
            input_image = input_image.resize((int(original_width * (i * 0.96)), int(original_height * j)))
        idk += 1

        new_frame.paste(input_image, (20 + idk, 75 - idk), input_image)
        new_frame.paste(pet_frame, (0, 0), pet_frame)

        frames.append(new_frame)

    frames[1].save("output.gif", save_all=True, append_images=frames[1:], loop=gif.info['loop'], disposal=2, duration=30)

def outfit(helmet_rando, armor_rando, boots_rando, guild):
    player = Image.open("player default stance.png")
    background = Image.open("spring bg.png")
    # helmet_rando = randint(0, 32)
    # helmet_rando += 1 if helmet_rando == 14 else 0
    # armor_rando = randint(0, 21)
    # boots_rando = randint(0, 20)
    #
    helmet = Image.open(f"gear big/helmet_{helmet_rando}.png").convert("RGBA")
    armor = Image.open(f"gear big/armor_{armor_rando}.png").convert("RGBA")
    boots = Image.open(f"gear big/boots_{boots_rando}.png").convert("RGBA")
    za_hando = Image.open("player hand lol.png")
    za_legs = Image.open("za legs.png")

    if boots_rando or not boots_rando:
        if boots_rando in [11, 12, 14, 15]:
            player.paste(boots, (81, 181), boots)
            player.paste(boots, (126, 181), boots)
        elif boots_rando == 18:
            player.paste(boots, (78, 181), boots)
            player.paste(boots, (120, 181), boots)
        elif boots_rando == 19:
            player.paste(boots, (80, 171), boots)
            player.paste(boots, (128, 171), boots)
        elif boots_rando < 6:
            player.paste(boots, (83, 171), boots)
            player.paste(boots, (126, 171), boots)
        else:
            player.paste(boots, (78, 171), boots)
            player.paste(boots, (123, 171), boots)

    if armor_rando or not armor_rando:
        if armor_rando == 4:
            player.paste(armor, (40, 86), armor)
        elif armor_rando == 6:
            player.paste(armor, (80, 90), armor)
        elif armor_rando == 7:
            player.paste(armor, (86, 93), armor)
        elif armor_rando == 8:
            player.paste(armor, (77, 93), armor)
        elif armor_rando == 9:
            player.paste(armor, (58, 90), armor)
        elif armor_rando == 10:
            player.paste(armor, (78, 92), armor)
        elif armor_rando == 11:
            player.paste(armor, (80, 92), armor)
        elif armor_rando == 12:
            player.paste(armor, (43, 90), armor)
        elif armor_rando == 13:
            player.paste(armor, (57, 95), armor)
        elif armor_rando == 14:
            player.paste(armor, (46, 85), armor)
        elif armor_rando == 15:
            player.paste(armor, (82, 94), armor)
        elif armor_rando == 16:
            player.paste(armor, (78, 95), armor)
        elif armor_rando == 17:
            player.paste(armor, (64, 95), armor)
        elif armor_rando == 18:
            player.paste(armor, (63, 80), armor)
        elif armor_rando == 19:
            player.paste(armor, (82, 130), armor)
        elif armor_rando == 20:
            player.paste(armor, (10, 13), armor)
        elif armor_rando == 21:
            player.paste(armor, (78, 95), armor)
        else:
            player.paste(armor, (63, 90), armor)

    if helmet_rando or not helmet_rando:
        if helmet_rando == 0:
            player.paste(helmet, (77, 20), helmet)
        elif helmet_rando == 1:
            player.paste(helmet, (65, 3), helmet)
        elif helmet_rando == 2:
            player.paste(helmet, (65, 8), helmet)
        elif helmet_rando == 3:
            player.paste(helmet, (66, 3), helmet)
        elif helmet_rando == 4:
            player.paste(helmet, (76, 3), helmet)
        elif helmet_rando == 5:
            player.paste(helmet, (68, 40), helmet)
        elif helmet_rando == 6:
            player.paste(helmet, (73, 5), helmet)
        elif helmet_rando == 7:
            player.paste(helmet, (78, 70), helmet)
        elif helmet_rando == 8:
            player.paste(helmet, (58, 5), helmet)
        elif helmet_rando == 9:
            player.paste(helmet, (73, 13), helmet)
        elif helmet_rando == 10:
            player.paste(helmet, (68, 20), helmet)
        elif helmet_rando == 11:
            player.paste(helmet, (78, 55), helmet)
        elif helmet_rando == 12:
            player.paste(helmet, (72, -6), helmet)
        elif helmet_rando == 13:
            player.paste(helmet, (72, 18), helmet)
        elif helmet_rando == 15:
            player.paste(helmet, (115, 18), helmet)
        elif helmet_rando == 16:
            player.paste(helmet, (59, 13), helmet)
        elif helmet_rando == 17:
            player.paste(helmet, (55, 13), helmet)
        elif helmet_rando == 18:
            player.paste(helmet, (66, 18), helmet)
        elif helmet_rando == 19:
            player.paste(helmet, (74, 10), helmet)
        elif helmet_rando == 20:
            player.paste(helmet, (74, 10), helmet)
        elif helmet_rando == 21:
            player.paste(helmet, (74, 22), helmet)
        elif helmet_rando == 22:
            player.paste(helmet, (74, 17), helmet)
        elif helmet_rando == 23:
            player.paste(helmet, (63, 8), helmet)
        elif helmet_rando == 24:
            player.paste(helmet, (65, 22), helmet)
        elif helmet_rando == 25:
            player.paste(helmet, (67, 25), helmet)
        elif helmet_rando == 26:
            player.paste(helmet, (77, 6), helmet)
        elif helmet_rando == 27:
            player.paste(helmet, (81, 70), helmet)
        elif helmet_rando == 28:
            player.paste(helmet, (58, 18), helmet)
        elif helmet_rando == 29:
            player.paste(helmet, (94, 58), helmet)
        elif helmet_rando == 30:
            player.paste(helmet, (81, 50), helmet)
        elif helmet_rando == 31:
            player.paste(helmet, (81, 50), helmet)
        elif helmet_rando == 32:
            player.paste(helmet, (75, 10), helmet)

    if boots_rando == 100:
        player.paste(za_legs, (0, 0), za_legs)
    player.paste(za_hando, (0, 0), za_hando)
    if guild not in [897064561113456681, 993818190008287283]:
        background.paste(player, (-3, 10), player)
        background.resize((183, 170))
        background.save("defender drip.png")
    else:
        player.save("defender drip.png")    
    print('Done!')

def get_full_command_list(data) -> list:
    usage = Counter()

    for user in data.values():
        for cmd, cmd_data in user["commands"].items():
            usage[cmd] += cmd_data["total_cmd_uses"]

    return sorted(usage, key=lambda cmd: (-usage[cmd], cmd))

def get_nice_command_name(original):
    return ("/" + original.replace("_", " ")) if not original.startswith("?") else original


def sort_data_by_command(data, command: str):
    sorted_data = sorted(data.items(), key=lambda kv: kv[1]["commands"].get(command, {}).get("total_cmd_uses", 0), reverse=True)
    return sorted_data

def short_recap(user_id, year):
    global data

    print("Short recap:")
    if data is None:
        data = load_yearly_wrapped_data() # TODO: pass year here

    embed = discord.Embed(title=f"Short Recap", color=0x71368a)

    user_data = data[str(user_id)]
    sorted_cmds = sorted(user_data["commands"].items(), key=lambda kv: kv[1]["total_cmd_uses"], reverse=True)
    sorted_kurus = sorted(user_data["kurus"]["kuru_counts"].items(), key=lambda kv: kv[1], reverse=True)

    nice_top1_cmd = get_nice_command_name(sorted_cmds[0][0])
    nice_last1_cmd = get_nice_command_name(sorted_cmds[-1][0])

    sorted_non_0_kuru = [pair for pair in sorted_kurus if pair[1] != 0]
    nice_top_kuru = get_kuru_emote_and_description_by_index(int(sorted_kurus[0][0]))
    nice_last_kuru = get_kuru_emote_and_description_by_index(int(sorted_non_0_kuru[-1][0]))

    short_command_breakdown = (f"You used **{user_data["total_cmd_uses"]} commands** this year! Your **most used** command was `{nice_top1_cmd}` "
                      f"with **{sorted_cmds[0][1]["total_cmd_uses"]} uses**, and the **least used** command was `{nice_last1_cmd}` "
                      f"with **{sorted_cmds[-1][1]["total_cmd_uses"]} uses!**")

    short_kuru_breakdown = (f"You got **{user_data["total_kurus"]} kurukurus** this year! Your **most received** kurukuru was "
                            f"**{nice_top_kuru}** **({sorted_kurus[0][1]} times)**, and the **least received** kurukuru was **{nice_last_kuru}** "
                            f"**({sorted_non_0_kuru[-1][1]} times)!**")

    embed.add_field(name="Short Command Breakdown", value=short_command_breakdown, inline=False)
    embed.add_field(name="Short Kurukuru Breakdown", value=short_kuru_breakdown, inline=False)

    cmd_usage_data = ""
    sorted_user_cmds = sorted(user_data["commands"].items(), key=lambda kv: kv[1]["total_cmd_uses"], reverse=True)

    embed.add_field(name="Command usage data", value="", inline=False)

    for cmd, cmd_data in sorted_user_cmds:
        nice_name = get_nice_command_name(cmd)
        text = f"You used the `{nice_name}` command a total of **{cmd_data["total_cmd_uses"]} times!**\n"

        if len(cmd_usage_data) + len(text) > 1024:
            embed.add_field(name="", value=cmd_usage_data, inline=False)
            cmd_usage_data = ""

        cmd_usage_data += f"You used the `{nice_name}` command a total of **{cmd_data["total_cmd_uses"]} times!**\n"

    kuru_count_data = f"You got a total of **{user_data["total_kurus"]} kurukurus** this year, with the top 3 ones being:\n"
    for pair in sorted_kurus[:3]:
        kuru_count_data += f"**{get_kuru_emote_and_description_by_index(int(pair[0]))}**, with a count of **{pair[1]}**!\n"

    embed.add_field(name="Command usage data", value=cmd_usage_data[:1020], inline=False)
    if len(cmd_usage_data) > 1020:
        embed.add_field(name="", value=cmd_usage_data[1020:], inline=False)

    embed.add_field(name="Kurukuru count data", value=kuru_count_data, inline=False)

    return embed

_ranking_cache = {}

def command_uses(user, command: str) -> int:
    return user["commands"].get(command, {}).get("total_cmd_uses", 0)

def get_ranking(data, command: str):
    if command not in _ranking_cache:
        sorted_data = sort_data_by_command(data, command)
        positions = {uid: i for i, (uid, _) in enumerate(sorted_data)}
        total_uses = sum(command_uses(user, command) for _, user in sorted_data)
        _ranking_cache[command] = (sorted_data, positions, total_uses)

    return _ranking_cache[command]


def global_top10_for_commands(data, command: str, caller_id):
    sorted_data, positions, total_uses = get_ranking(data, command)

    embed = discord.Embed(title=f"Top 10 for the __{get_nice_command_name(command)}__ command!", color=0x71368a)
    embed.add_field(name=f"Total uses: {total_uses}", value="", inline=False)

    output = ""
    for i, (user_id, user_data) in enumerate(sorted_data[:10]):
        uses = command_uses(user_data, command)
        if uses == 0:
            break  # sorted, so everyone after this is also 0

        output += f"{leaderboard_spots[i]} <@{user_id}> ({user_data['username']}) - **{uses} uses**\n"

    embed.add_field(name="TOP 10", value=output or "Nobody yet!", inline=False)

    i = positions.get(str(caller_id))  # O(1) lookup, ids are strings in the data
    if i is None or command_uses(sorted_data[i][1], command) == 0:
        self_output = "Nothing here :("
    else:
        user_data = sorted_data[i][1]
        spot = leaderboard_spots[i] if i < 10 else f"#{i + 1}"
        self_output = f"{spot} <@{caller_id}> ({user_data['username']}) - **{command_uses(user_data, command)} uses**"

    embed.add_field(name="You", value=self_output, inline=False)

    return embed

def kuru_count(user, kuru_id) -> int:
    return user.get("kurus", {}).get("kuru_counts", {}).get(str(kuru_id), 0)

def global_top10_for_kurus(data, kuru_id, caller_id):
    kuru_id = str(kuru_id)

    sorted_data = sorted(data.items(), key=lambda kv: kuru_count(kv[1], kuru_id), reverse=True)
    total = sum(kuru_count(user, kuru_id) for _, user in sorted_data)

    nice_kuru = get_kuru_emote_and_description_by_index(int(kuru_id))
    embed = discord.Embed(title=f"Top 10 for {nice_kuru}!", color=0x71368a)
    embed.add_field(name=f"Total received: {total}", value="", inline=False)

    output = ""
    for i, (user_id, user_data) in enumerate(sorted_data[:10]):
        count = kuru_count(user_data, kuru_id)
        if count == 0:
            break

        output += f"{leaderboard_spots[i]} <@{user_id}> ({user_data['username']}) - **{count} times**\n"

    embed.add_field(name="TOP 10", value=output or "Nobody yet!", inline=False)

    # scan for the caller's position, stops as soon as it finds them
    i = next((i for i, (uid, _) in enumerate(sorted_data) if uid == str(caller_id)), None)

    if i is None or kuru_count(sorted_data[i][1], kuru_id) == 0:
        self_output = "Nothing here :("
    else:
        user_data = sorted_data[i][1]
        spot = leaderboard_spots[i] if i < 10 else f"#{i + 1}"
        self_output = f"{spot} <@{caller_id}> ({user_data['username']}) - **{kuru_count(user_data, kuru_id)} times**"

    embed.add_field(name="You", value=self_output, inline=False)

    return embed

# def global_top_recap(year):
#     global data
#
#     if data is None:
#         data = load_yearly_wrapped_data()()
#
#     global_data = data[str(year)]
#     sorted_command_list = get_full_command_list(global_data)
#     sorted_per_user = sorted(global_data, key=lambda uid: global_data[uid]["total_cmd_uses"] , reverse=True)
#
#     for command in sorted_command_list:
#         print(f"\nCommand: `{get_nice_command_name(command)}`", end='')
#         global_top10_for_commands(global_data, command)
#
#     print("\nTop uses per user:")
#     for i in range(0, 11):
#         print(f"{global_data[sorted_per_user[i]]["username"]}, total uses: {global_data[sorted_per_user[i]]["total_cmd_uses"]}")


class MoveButtons(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.kuru_mode = 1

    @discord.ui.button(label="React #1", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.blurple, custom_id="react1")
    async def kurukuru_react_1(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 1
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="React #2", emoji="<a:kurukuru2:1139252590278889529>", style=discord.ButtonStyle.blurple, custom_id="react2")
    async def kurukuru_react_2(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 2
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Reply #1", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.blurple, custom_id="reply1")
    async def kurukuru_reply(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 3
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="GIF #1", emoji="<a:kurukurubread:1583563456064393457>", style=discord.ButtonStyle.blurple, custom_id="gif1")
    async def kurukuru_gif(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 4
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Reply #2", emoji="<a:dancy:1583562759071604786>", style=discord.ButtonStyle.blurple, custom_id="reply2")
    async def dancy_reply(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 5
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="GIF #2", emoji="<a:dancy:1583562759071604786>", style=discord.ButtonStyle.blurple,
                       custom_id="gif2")
    async def dancy_gif(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 6
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Reply #3", emoji="<a:dancy:1583562759071604786>", style=discord.ButtonStyle.blurple,
                       custom_id="reply3")
    async def dancy_reply3(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 7
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Reply & GIF #1", emoji="<a:dancy:1583562759071604786>", style=discord.ButtonStyle.blurple,
                       custom_id="replygif")
    async def dancy_replygif(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.kuru_mode = 8
        embed = kurukuru_leaderboard(interaction.user.id, self.kuru_mode)

        await interaction.response.edit_message(embed=embed, view=self)

class WrappedCommandButtons(discord.ui.View):
    def __init__(self):
        global data
        super().__init__(timeout=None)

        if data is None:
            data = load_yearly_wrapped_data()

        self.command_list = get_full_command_list(data)
        self.max_cmd = len(self.command_list)
        self.current_cmd = 0

    @discord.ui.button(label="Previous", emoji="◀️", style=discord.ButtonStyle.red, custom_id="previouscmd")
    async def previous_cmd(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.current_cmd - 1 < 0:
            self.current_cmd = self.max_cmd - 1
        else:
            self.current_cmd = (max(0, self.current_cmd - 1)) % self.max_cmd

        embed = global_top10_for_commands(data, self.command_list[self.current_cmd], interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Next", emoji="▶️", style=discord.ButtonStyle.green, custom_id="nextcmd")
    async def next_cmd(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_cmd = (self.current_cmd + 1) % self.max_cmd

        embed = global_top10_for_commands(data, self.command_list[self.current_cmd], interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Short Recap", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.blurple, custom_id="short")
    async def short_recap(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = short_recap(interaction.user.id, "2026")

        await interaction.response.edit_message(embed=embed, view=InitialWrappedView())

    @discord.ui.button(label="Global Kurukuru Leaderboard", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.green, custom_id="globalkuru")
    async def global_kuru_leaderboard(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = global_top10_for_kurus(data, 1, interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=WrappedKuruButtons())

class WrappedKuruButtons(discord.ui.View):
    def __init__(self):
        global data
        super().__init__(timeout=None)

        if data is None:
            data = load_yearly_wrapped_data()

        self.command_list = get_full_command_list(data)
        self.max_kuru = 9
        self.current_kuru = 1

    @discord.ui.button(label="Previous", emoji="◀️", style=discord.ButtonStyle.red, custom_id="previouskuru")
    async def previous_kuru(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_kuru = (max(0, self.current_kuru - 1)) % self.max_kuru
        if self.current_kuru == 0:
            self.current_kuru = 4

        embed = global_top10_for_kurus(data, self.current_kuru, interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Next", emoji="▶️", style=discord.ButtonStyle.green, custom_id="nextkuru")
    async def next_kuru(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_kuru = max((max(0, self.current_kuru + 1)) % self.max_kuru, 1)

        embed = global_top10_for_kurus(data, self.current_kuru, interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="Short Recap", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.blurple, custom_id="short")
    async def short_recap(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = short_recap(interaction.user.id, "2026")

        await interaction.response.edit_message(embed=embed, view=InitialWrappedView())

    @discord.ui.button(label="Global Command Leaderboard", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.green, custom_id="globalcmd")
    async def global_cmd_leaderboard(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = global_top10_for_commands(data, self.command_list[0], interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=WrappedCommandButtons())


class InitialWrappedView(discord.ui.View):
    def __init__(self):
        global data
        super().__init__(timeout=None)

        if data is None:
            data = load_yearly_wrapped_data()

        self.command_list = get_full_command_list(data)

    @discord.ui.button(label="Global Command Leaderboard", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.green, custom_id="globalcmd")
    async def global_cmd_leaderboard(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = global_top10_for_commands(data, self.command_list[0], interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=WrappedCommandButtons())

    @discord.ui.button(label="Global Kurukuru Leaderboard", emoji="<a:kurukuru:1113242215083421707>", style=discord.ButtonStyle.green, custom_id="globalkuru")
    async def global_kuru_leaderboard(self, interaction: discord.Interaction, button: discord.ui.Button):
        embed = global_top10_for_kurus(data, 1, interaction.user.id)

        await interaction.response.edit_message(embed=embed, view=WrappedKuruButtons())

class Fun(commands.GroupCog, name="fun"):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        super().__init__()

    @app_commands.command(name="stab", description="Stab someone idk")
    @app_commands.checks.cooldown(1, 10.0, key=lambda i: i.guild_id)
    @app_commands.describe(invisible="Enabling this will only make the command visible for you (automatically off for #bot-commands")
    async def stab(self, interaction: discord.Interaction, user: discord.Member, invisible: bool = False) -> None:
        global cooldown
        global counter

        if user.id in [556836294710525952]:
            await interaction.response.send_message("Nice try", ephemeral=True)
            return
        elif user.id == 151495292418654210 and interaction.user.id not in [556836294710525952]:
            await interaction.response.send_message("<a:muffinlick2:1283857270995812454>")
            return
        elif user.id == 230678674435735552:
            await interaction.response.send_message("<a:vertgun:1201573150132019321>")
            return

        if interaction.channel.name in ["bot", "amogus-testing", "bot-commands"]:
            await interaction.response.defer()
        elif invisible is True:
            await interaction.response.defer(ephemeral=True)
        else:
            await interaction.response.defer()

        stab_chance = random.randint(1, 4)
        print("hah")
        if user.id == 1135983715646976111:
            await user.avatar.save('avatar.png')
            print("idk")
            print(stab_chance)
            if stab_chance == 4:
                funni_gif('avatar.png')
            else:
                funni_pet('avatar.png')
        else:
            await user.avatar.save('avatar.png')
            funni_gif('avatar.png')

        guild = self.bot.get_guild(993818190008287283)
        for emoji in guild.emojis:
            if emoji.name == "output":
                await emoji.delete()
                break

        with open("output.gif", "rb") as img:
            img_byte = img.read()
            await guild.create_custom_emoji(name="output", image=img_byte)
            await asyncio.sleep(2)

        for emoji in guild.emojis:
            if emoji.name == "output":
                emote = emoji
                break

        await interaction.followup.send(emote)

        await update_wrapped_data("stab", interaction.user)

    @app_commands.command(name="pet", description="Pet someone idk")
    @app_commands.checks.cooldown(1, 10.0, key=lambda i: i.guild_id)
    @app_commands.describe(invisible="Enabling this will only make the command visible for you (automatically off for #bot-commands")
    async def pet(self, interaction: discord.Interaction, user: discord.Member, invisible: bool = False) -> None:
        if interaction.channel.name in ["bot", "amogus-testing", "bot-commands"]:
            await interaction.response.defer()
        elif invisible is True:
            await interaction.response.defer(ephemeral=True)
        else:
            await interaction.response.defer()
        await user.avatar.save('avatar.png')
        funni_pet('avatar.png')

        guild = self.bot.get_guild(993818190008287283)
        for emoji in guild.emojis:
            if emoji.name == "output":
                await emoji.delete()
                break

        with open("output.gif", "rb") as img:
            img_byte = img.read()
            await guild.create_custom_emoji(name="output", image=img_byte)
            await asyncio.sleep(2)

        for emoji in guild.emojis:
            if emoji.name == "output":
                emote = emoji
                break

        await interaction.followup.send(emote)

        await update_wrapped_data("pet", interaction.user)

    @app_commands.command(name="defender_outfit", description="Visual representation of gear on Defender")
    @app_commands.describe(helmet="Pick the first option if the helmet you want is in the 2nd list, else pick one from here")
    @app_commands.describe(rest_of_the_helmets="Pick the first option if the helmet you want is in the first list, else pick one from here")
    @app_commands.describe(invisible="Enabling this will only make the command visible for you (automatically off for #bot-commands")
    @app_commands.choices(helmet=[
        discord.app_commands.Choice(name='Pick this if you already made your choice', value=69),
        discord.app_commands.Choice(name='3D Glasses', value=30),
        discord.app_commands.Choice(name='Brown Fedora', value=18),
        discord.app_commands.Choice(name='Bucket Helm', value=20),
        discord.app_commands.Choice(name='Cheap Headphones', value=5),
        discord.app_commands.Choice(name='Cozy Hat', value=8),
        discord.app_commands.Choice(name='Cowboy Hat', value=25),
        discord.app_commands.Choice(name='Crimson Beak', value=27),
        discord.app_commands.Choice(name='Crown', value=9),
        discord.app_commands.Choice(name='Cute Headphones', value=10),
        discord.app_commands.Choice(name='Fez', value=26),
        discord.app_commands.Choice(name='Graduation Cap', value=23),
        discord.app_commands.Choice(name='Great Helm', value=21),
        discord.app_commands.Choice(name='Hard Hat', value=19),
        discord.app_commands.Choice(name='Kingsguard Helm', value=22),
        discord.app_commands.Choice(name='Midas Helm', value=1),
        discord.app_commands.Choice(name='Mushroom Cap', value=16),
        discord.app_commands.Choice(name='Oni Mask', value=3),
        discord.app_commands.Choice(name='Panama Hat', value=24),
        discord.app_commands.Choice(name='Peaked Cap', value=13),
        discord.app_commands.Choice(name='Pointy Hat', value=12),
        discord.app_commands.Choice(name='Propeller Cap', value=4),
        discord.app_commands.Choice(name='Reading Glasses', value=11),
        discord.app_commands.Choice(name='Santa Hat', value=28),
        discord.app_commands.Choice(name='Steampunk Goggles', value=31),

    ],
        rest_of_the_helmets=[
        discord.app_commands.Choice(name='Pick this if you already made your choice', value=69),
        discord.app_commands.Choice(name='Steel Helm', value=0),
        discord.app_commands.Choice(name='Straw Hat', value=17),
        discord.app_commands.Choice(name='Strawberry Cone', value=15),
        discord.app_commands.Choice(name='Bucket Helm', value=20),
        discord.app_commands.Choice(name='Surgical Mask', value=7),
        discord.app_commands.Choice(name='Suspicious Goggles', value=29),
        discord.app_commands.Choice(name='Top Hat', value=6),
        discord.app_commands.Choice(name='Transparent Cap', value=100),
        discord.app_commands.Choice(name='Voidmask', value=2),
    ],
        chestplate=[
        discord.app_commands.Choice(name='Abyssal Armor', value=14),
        discord.app_commands.Choice(name='Apron', value=7),
        discord.app_commands.Choice(name='Away Jersey', value=16),
        discord.app_commands.Choice(name='Belt', value=19),
        discord.app_commands.Choice(name='Bronze Armor', value=1),
        discord.app_commands.Choice(name='Chainmail', value=15),
        discord.app_commands.Choice(name='Copper Armor', value=3),
        discord.app_commands.Choice(name='Emerald Armor', value=12),
        discord.app_commands.Choice(name='Forsaken Wings', value=20),
        discord.app_commands.Choice(name='Galaxy Armor', value=17),
        discord.app_commands.Choice(name='Home Jersey', value=21),
        discord.app_commands.Choice(name='Life Vest', value=8),
        discord.app_commands.Choice(name='Majestic Armor', value=4),
        discord.app_commands.Choice(name='Mithril Armor', value=0),
        discord.app_commands.Choice(name='Native Armor', value=5),
        discord.app_commands.Choice(name='Oriental Armor', value=2),
        discord.app_commands.Choice(name='Oxygen Tank', value=18),
        discord.app_commands.Choice(name='Red Scarf', value=10),
        discord.app_commands.Choice(name='Satchel', value=11),
        discord.app_commands.Choice(name='School Backpack', value=9),
        discord.app_commands.Choice(name='Shaolin Armor', value=6),
        discord.app_commands.Choice(name='Transparent Armor', value=100),
        discord.app_commands.Choice(name='Vestige Armor', value=13),
    ],
        boots=[
        discord.app_commands.Choice(name='Aquamarine Boots', value=20),
        discord.app_commands.Choice(name='Arctic Boots', value=3),
        discord.app_commands.Choice(name='Boots of Steel', value=1),
        discord.app_commands.Choice(name='Bronze Greaves', value=6),
        discord.app_commands.Choice(name='Dark Walkers', value=4),
        discord.app_commands.Choice(name='Divine Greaves', value=10),
        discord.app_commands.Choice(name='Flippers', value=18),
        discord.app_commands.Choice(name='Fuzzy Slides', value=15),
        discord.app_commands.Choice(name='Galaxy Greaves', value=17),
        discord.app_commands.Choice(name='Glass Shoes', value=5),
        discord.app_commands.Choice(name='Grandeur Greaves', value=8),
        discord.app_commands.Choice(name='Leather Boots', value=0),
        discord.app_commands.Choice(name='Midas Boots', value=2),
        discord.app_commands.Choice(name='Mithril Greaves', value=7),
        discord.app_commands.Choice(name='Oriental Greaves', value=16),
        discord.app_commands.Choice(name='Red Sneakers', value=12),
        discord.app_commands.Choice(name='Sandals', value=19),
        discord.app_commands.Choice(name='Slides', value=14),
        discord.app_commands.Choice(name='Socks', value=13),
        discord.app_commands.Choice(name='Transparent Boots', value=100),
        discord.app_commands.Choice(name='Voidtreads', value=9),
        discord.app_commands.Choice(name='White Sneakers', value=11),
    ])
    async def defefender(self, interaction: discord.Interaction, helmet: discord.app_commands.Choice[int], rest_of_the_helmets: discord.app_commands.Choice[int],
                         chestplate: discord.app_commands.Choice[int], boots: discord.app_commands.Choice[int], invisible: bool = True):
        helm_value = helmet.value
        if helmet.value == 69:
            helm_value = rest_of_the_helmets.value
        print(chestplate.value)
        outfit(helm_value, chestplate.value, boots.value, interaction.guild.id)
        if interaction.channel.name in ["bot", "amogus-testing", "bot-commands"]:
            await interaction.response.send_message(file=discord.File('defender drip.png'))
        elif invisible is True:
            await interaction.response.send_message(file=discord.File('defender drip.png'), ephemeral=True)
        else:
            await interaction.response.send_message(file=discord.File('defender drip.png'))
        await interaction.response.send_message(file=discord.File('defender drip.png'))

        await update_wrapped_data("defender_outfit", interaction.user)

    @app_commands.command(name="random_defender_outfit", description="Visual representation of random gear on Defender")
    @app_commands.describe(invisible="Enabling this will only make the command visible for you (automatically off for #bot-commands")
    async def random_defefefneder(self, interaction: discord.Interaction, invisible: bool = True):
        helmet_rando = random.randint(0, 33)
        if helmet_rando == 33:
            helmet_rando = 100
        helmet_rando += 1 if helmet_rando == 14 else 0
        armor_rando = random.randint(0, 22)
        if armor_rando == 22:
            armor_rando = 100
        boots_rando = random.randint(0, 21)
        if boots_rando == 21:
            boots_rando = 100
        outfit(helmet_rando, armor_rando, boots_rando, interaction.guild.id)

        if interaction.channel.name in ["bot", "amogus-testing", "bot-commands"]:
            await interaction.response.send_message(file=discord.File('defender drip.png'))
        elif invisible is True:
            await interaction.response.send_message(file=discord.File('defender drip.png'), ephemeral=True)
        else:
            await interaction.response.send_message(file=discord.File('defender drip.png'))
        await interaction.response.send_message(file=discord.File('defender drip.png'))

        await update_wrapped_data("random_defender_outfit", interaction.user)

    @app_commands.command(name="kurukuru_leaderboard", description="Leaderboard for the Kurukuru reactions/replies")
    @app_commands.describe(invisible="Enabling this will only make the command visible for you (automatically off for #bot-commands")
    async def kurukuru_leaderboard(self, interaction: discord.Interaction, invisible: bool = True):
        if interaction.guild.id in [570929677732937738, 993818190008287283]:
            embed = kurukuru_leaderboard(interaction.user.id, 1)
            view = MoveButtons()

            if interaction.channel.name in ["bot", "amogus-testing", "bot-commands"]:
                await interaction.response.send_message(embed=embed, view=view)
            elif invisible is True:
                await interaction.response.send_message(embed=embed, ephemeral=True, view=view)
            else:
                await interaction.response.send_message(embed=embed, view=view)
        else:
            await interaction.response.send_message("This only works in the official Days Bygone server.", ephemeral=True)

        await update_wrapped_data("kurukuru_leaderboard", interaction.user)

    @app_commands.command(name="wrapped", description="Shows your yearly breakdown for bot usage and kurukurus rolled")
    async def wrapped(self, interaction: discord.Interaction, invisible: bool = True):
        embed = short_recap(interaction.user.id, "2026")
        view = InitialWrappedView()

        if interaction.channel.name in ["bot", "amogus-testing", "bot-commands", "Silwuf Wrapped '26"]:
            await interaction.response.send_message(embed=embed, view=view)
        elif invisible is True:
            await interaction.response.send_message(embed=embed, ephemeral=True, view=view)
        else:
            await interaction.response.send_message(embed=embed, view=view)

        await update_wrapped_data("wrapped", interaction.user)

    @stab.error
    @pet.error
    async def on_pet_error(self, interaction: discord.Interaction, error: app_commands.AppCommandError):
        if isinstance(error, app_commands.CommandOnCooldown):
            await interaction.response.send_message(str(error), ephemeral=True)

async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(Fun(bot))
