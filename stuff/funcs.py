import discord, difflib

from datetime import datetime

def container(ctx, title = None, desc = None, image = None, buttons = None):
    view = discord.ui.LayoutView()
    items = []

    if title:
        items.append(discord.ui.TextDisplay(title))
    if desc:
        items.append(discord.ui.TextDisplay(desc))

    if image:
        items.append(
            discord.ui.MediaGallery(
                discord.MediaGalleryItem(
                    media = image
                )
            )
        )

    if buttons:
        row = discord.ui.ActionRow()

        for url, label, emoji in buttons:
            row.add_item(
                discord.ui.Button(
                    style = discord.ButtonStyle.link,
                    url = url,
                    label = label,
                    emoji = discord.PartialEmoji.from_str(emoji)
                )
            )

        items.append(row)

    view.add_item(
        discord.ui.Container(
            *items
            # accent_color = c
        )
    )

    return view

def ts(t, style = "R"):
    return f"<t:{int(t)}:{style}>"

def fmt_time(seconds):
    intervals = (
        ("y", 31536000),
        ("mo", 2592000),
        ("d", 86400),
        ("h", 3600),
        ("m", 60),
        ("s", 1),
    )

    parts = []

    for name, amount in intervals:
        value, seconds = divmod(seconds, amount)

        if value:
            parts.append(f"{value}{name}")

    return " ".join(parts) or "0s"

def fmt_date(i):
    return datetime.fromtimestamp(i).strftime("%Y-%m-%d %H:%M")

async def joinpos(ctx, member: discord.Member):
    guild = ctx.guild
    if not guild:
        return 0

    if not guild.chunked:
        await guild.chunk()

    sorted_members = sorted(
        [m for m in guild.members if m.joined_at is not None],
        key = lambda m: m.joined_at
    )

    try:
        return sorted_members.index(member) + 1
    except ValueError:
        return 0

def list_roles(ctx, member: discord.Member):
    f_roles = [r for r in member.roles if not r.is_default()]
    f_roles.sort(key = lambda x: x.position, reverse = True)

    roles = " ".join([r.mention for r in f_roles]) or ""

    return roles

def list_perms(member: discord.Member):
    if member.guild_permissions.administrator:
        return ["Administrator"]

    return [
        perm.replace("_", " ").title()
        for perm, value in member.guild_permissions
        if value
    ]

def perm_check(role: discord.Role):
    p = (
        "administrator",
        "manage_guild",
        "manage_roles",
        "manage_channels",
        "kick_members",
        "ban_members",
        "moderate_members"
    )

    return any(getattr(role.permissions, flag, False) for flag in p)

def closest(t, p, n = 4, cutoff = 0.7):
    matches = difflib.get_close_matches(t, p, n = n, cutoff = cutoff)
    return ", ".join(f"**{item}**" for item in matches) if matches else None
