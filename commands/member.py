import discord

from discord.ext import commands

from stuff.funcs import container, joinpos, list_roles, ts, closest, fmt_date
from stuff.views import vPaginator, chunk_list
from setup.config import EMBED_COLOR

'''
    discord.Member ONLY works in servers
    discord.User is global
    discord.Member is more practical so only use discord.User in DMs and such

    member.name             username
    member.id
    member.discriminator    legacy user tag
    member.global_name      global disp name
    member.mention
    member.bot

    member.nick             server nickname
    member.display_name     ret nick if set, else global_name or name
    member.guild
    member.joined_at        datetime
    member.created_at       datetime
    member.premium_since    datetime, since they started boosting or none
    member.pending          has member passed server screening

    member.roles
    member.top_role
    member.color
    member.guild_permissions

    member.status
    member.raw_status
    member.desktop_status/mobile_status/web_status
    member.activities
    member.voice

    member.avatar
    member.guild_avatar
    member.display_avatar
'''

class Member(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.hybrid_command(name = "avatar")
    async def user_avatar(self, ctx: commands.Context, user: discord.Member | discord.User = None):
        user = user or ctx.author
        await ctx.send(view = container(ctx, image = user.display_avatar.url, buttons = [(user.display_avatar.url, None, "<:discord:1567438524108636241>")]))

    @commands.hybrid_command(name = "banner")
    async def user_banner(self, ctx: commands.Context, user: discord.Member | discord.User = None):
        user = user or ctx.author
        try:
            user = await self.bot.fetch_user(user.id)
        except discord.DiscordServerError:
            return await ctx.send("-# A Server Error occurred, try again later lol")
        except discord.NotFound:
            return await ctx.send("-# User was not Found")

        if not user.banner:
            return await ctx.send("-# User does not have a Banner")

        banner_url = user.banner.url
        await ctx.send(view = container(ctx, image = banner_url, buttons = [(banner_url, None, "<:discord:1567438524108636241>")]))

    @commands.hybrid_command(name = "status")
    async def user_status(self, ctx: commands.Context, user: discord.Member | discord.User = None):
        user = user or ctx.author
        member_status = getattr(user, "status", discord.Status.offline)
        activities = getattr(user, "activities", [])

        status_map = {
            discord.Status.online: "Online",
            discord.Status.idle: "Idle",
            discord.Status.dnd: "DND",
            discord.Status.do_not_disturb: "DND",
            discord.Status.offline: "Offline",
        }
        status = status_map.get(member_status, "Offline")
        stat = ""

        for act in activities:
            if isinstance(act, discord.CustomActivity):
                emoji_text = f"{act.emoji} " if act.emoji else ""
                status_text = act.state or ""
                if status_text or emoji_text:
                    stat = f"{emoji_text}**{status_text}**"
                break

        lines = []
        for act in activities:
            if isinstance(act, discord.CustomActivity):
                continue
            if isinstance(act, discord.Game):
                lines.append(f"-# Playing **{act.name}**")
            elif isinstance(act, discord.Streaming):
                lines.append(f"-# Streaming **{act.name}** ({act.platform or 'Twitch'})")
            elif isinstance(act, discord.Spotify):
                artists = ", ".join(act.artists) if hasattr(act, 'artists') else getattr(act, 'artist', 'Unknown Artist')
                lines.append(f"-# Listening to **{act.title}** by **{artists}**")
            elif isinstance(act, discord.Activity):
                if act.type == discord.ActivityType.watching:
                    lines.append(f"-# Watching **{act.name}**")
                elif act.type == discord.ActivityType.listening:
                    lines.append(f"-# Listening to **{act.name}**")
                elif act.type == discord.ActivityType.playing:
                    lines.append(f"-# Playing **{act.name}**")
                elif act.type == discord.ActivityType.competing:
                    lines.append(f"-# Competing in **{act.name}**")
                else:
                    lines.append(f"-# {act.type.name.replace('_', ' ').title()} **{act.name}**")

        s = f"-# {stat}, **{status}**" if stat else f"-# **{status}**"
        a = "\n".join(lines) if lines else ""

        await ctx.send(f"{s}\n{a}" if a else s)

    @commands.hybrid_command(name = "device")
    async def user_device(self, ctx: commands.Context, user: discord.Member | discord.User = None):
        user = user or ctx.author

        desktop = getattr(user, "desktop_status", discord.Status.offline)
        mobile = getattr(user, "mobile_status", discord.Status.offline)
        web = getattr(user, "web_status", discord.Status.offline)

        devices = [
            device for device, status in [
                ("Desktop", desktop),
                ("Mobile", mobile),
                ("Web", web)
            ]   if status != discord.Status.offline
        ]

        if not devices:
            await ctx.send(f"-# User is Offline")
        else:
            await ctx.send(f"-# User is using **{'**, **'.join(devices)}**")

    # server only commands
    @commands.hybrid_group(name = "member", invoke_without_command = True)
    @commands.guild_only()
    async def member(self, ctx: commands.Context, *, member: discord.Member = None):
        remaining = ctx.view.read_rest().strip()

        if remaining:
            fw = remaining.split()[0]
            sc = [cmd.name for cmd in self.member.commands]

            if fw not in sc:
                s = closest(fw, sc)
                return await ctx.send(f"-# Did you Mean: {s}" if s else "-# Subcommand not Found")

        ctx.view.undo()
        target_member = member or ctx.author

    @member.command(name = "info")
    @commands.guild_only()
    async def member_info(self, ctx: commands.Context, member: discord.Member = None):
        member = member or ctx.author

        e = discord.Embed(color = EMBED_COLOR)

        e.add_field(
            name = "Joined",
            value = f"> {ts(int(member.joined_at.timestamp()), 'D')} ({ts(int(member.joined_at.timestamp()), 'R')})",
            inline = False
        )

        e.add_field(
            name = "Created",
            value = f"> {ts(int(member.created_at.timestamp()), 'D')} ({ts(int(member.created_at.timestamp()), 'R')})",
            inline = False
        )

        rc = len(member.roles) - 1
        msg = f"-# {list_roles(ctx, member)}" if rc > 0 else "None"

        e.add_field(
            name = f"Roles ({len(member.roles) - 1})",
            value = msg,
            inline = False
        )

        e.set_author(
            icon_url = member.display_avatar.url,
            name = f"{member.global_name or member.display_name} ({member.name})",
            url = f"https://www.discord.com/users/{member.id}"
        )

        e.set_thumbnail(url = member.display_avatar.url)
        pos = await joinpos(ctx, member)
        p = f"{pos}" if pos > 0 else "**None**"
        e.set_footer(text = f"ID: {member.id} ∙ Join Pos: {(p)}")

        await ctx.send(embed = e)

    @member.command(name = "infop")
    @commands.guild_only()
    async def member_infop(self, ctx: commands.Context, member: discord.Member = None):
        member = member or ctx.author
        if member.guild_permissions.administrator:
            kp = "Administrator"
        else:
            dp = [
                ("Manage Server", member.guild_permissions.manage_guild),
                ("Manage Roles", member.guild_permissions.manage_roles),
                ("Manage Channels", member.guild_permissions.manage_channels),
                ("Ban Members", member.guild_permissions.ban_members),
                ("Kick Members", member.guild_permissions.kick_members),
            ]
            kp = ", ".join(name for name, val in dp if val) or None

        tr = member.top_role
        cstr = str(tr.color) if tr and tr.color.value != 0 else "Default"
        rfc = tr.name if tr else "None"

        msg = f"""
```
ID: {member.id}
Type: {'Bot' if member.bot else 'Member'}
Username: {member.name}{f' #{member.discriminator}' if member.bot and member.discriminator != '0' else ''}
{f'Display Name: {member.global_name}' if member.global_name else ''}
{f'Server Nick: {member.nick}' if member.nick else ''}
Created: {fmt_date(int(member.created_at.timestamp()))}

Guild ID: {member.guild.id}
Joined: {fmt_date(int(member.joined_at.timestamp()))}
{f'Boosting: True, Since: {fmt_date(int(member.premium_since.timestamp()))}' if member.premium_since else 'Boosting: False'}
Pending: {True if member.pending else False}

Roles: {', '.join([role.name for role in member.roles if not role.is_default()]) if len(member.roles) > 1 else 'None'}
Color: {cstr} from Role: {rfc}
Permissions: {kp}{' (Use .perms for all Perms)' if member.guild_permissions.administrator else ''}

Status: {member.status} (Use .status for more)
Voice: {member.voice.channel.name if member.voice and member.voice.channel else 'False'}
Avatar: {member.avatar.url if member.avatar else 'Default'}
{f'Guild Avatar: {member.guild_avatar.url}' if member.guild_avatar else ''}
```
        """.strip()
        await ctx.send(msg)

    @commands.hybrid_command(name = "boost")
    @commands.guild_only()
    async def user_boost(self, ctx: commands.Context, member: discord.Member = None):
        member = member or ctx.author

        if member.premium_since:
            await ctx.send(f"-# Boosting: **True**, Since: {ts(int(member.premium_since.timestamp()), 'D')} ({ts(int(member.premium_since.timestamp()), 'R')})")
        else:
            await ctx.send("-# Boosting: **False**")

    @commands.hybrid_command(name = "perms")
    @commands.guild_only()
    async def user_perms(self, ctx: commands.Context, member: discord.Member = None, channel: discord.abc.GuildChannel = None):
        member = member or ctx.author
        perms = channel.permissions_for(member) if channel else member.guild_permissions

        if perms.administrator:
            return await ctx.send(f"-# User has Administrator")

        p = [
            f"**{perm.replace('_', ' ').title()}**"
            for perm, value in perms
            if value
        ]

        if not p:
            return await ctx.send(f"-# User has no Perms")

        chunks = list(chunk_list(p, 10))
        total_pages = len(chunks)

        pages_data = []
        for i, chunk in enumerate(chunks, start = 1):
            items = [
                discord.ui.Section(
                    discord.ui.TextDisplay(f"## {member.display_name}'s permissions — {len(p)}"),
                    accessory=discord.ui.Thumbnail(member.display_avatar.url),
                ),
                discord.ui.Separator(),
                discord.ui.TextDisplay("\n".join(chunk)),
                discord.ui.Separator(),
                discord.ui.TextDisplay(f"-# Page {i}/{total_pages}"),
            ]
            pages_data.append(items)

        view = vPaginator(pages_data = pages_data, buttons = ["prev", "next", "search", "exit"])

        message = await ctx.send(view = view)
        view.message = message

async def setup(bot):
    await bot.add_cog(Member(bot))
