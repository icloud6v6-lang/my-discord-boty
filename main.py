import discord
from discord import app_commands
from discord.ext import commands
import json
import os


SETTING_FILE = "settings.json"

class AnonymousBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)
        self.settings = self.load_settings()

    def load_settings(self):
        if os.path.exists(SETTING_FILE):
            with open(SETTING_FILE, 'r') as f:
                return json.load(f)
        return {}

    def save_settings(self):
        with open(SETTING_FILE, 'w') as f:
            json.dump(self.settings, f)

    async def setup_hook(self):
        await self.tree.sync()

bot = AnonymousBot()

@bot.tree.command(name="설정", description="익명 채널과 관리자 채널을 설정합니다.")
@app_commands.checks.has_permissions(administrator=True) # 관리자만 사용 가능
@app_commands.describe(공개채널="익명 메시지가 올라갈 채널", 관리자채널="로그가 남을 채널")
async def setup(interaction: discord.Interaction, 공개채널: discord.TextChannel, 관리자채널: discord.TextChannel):
    bot.settings[str(interaction.guild_id)] = {
        "public": 공개채널.id,
        "admin": 관리자채널.id
    }
    bot.save_settings()
    await interaction.response.send_message(
        f"✅ 설정 완료!\n공개 채널: {공개채널.mention}\n관리자 채널: {관리자채널.mention}", 
        ephemeral=True
    )

@bot.tree.command(name="제보", description="익명으로 메시지를 전송합니다.")
async def report(interaction: discord.Interaction, 내용: str):
    guild_settings = bot.settings.get(str(interaction.guild_id))
    
    if not guild_settings:
        return await interaction.response.send_message("❌ 먼저 `/설정` 명령어로 채널을 설정해주세요.", ephemeral=True)

    await interaction.response.defer(ephemeral=True)
    
    try:
        public_ch = await bot.fetch_channel(guild_settings["public"])
        admin_ch = await bot.fetch_channel(guild_settings["admin"])

        await public_ch.send(내용)

        embed = discord.Embed(title="📧 익명 메시지 접수", color=discord.Color.blue())
        embed.add_field(name="작성자", value=f"{interaction.user.mention} ({interaction.user.name})", inline=False)
        embed.add_field(name="내용", value=내용, inline=False)
        await admin_ch.send(embed=embed)

        await interaction.followup.send("성공적으로 전달되었습니다!", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"오류 발생: {e}", ephemeral=True)
bot.run('MTUwMTIyODIyMDIyNDI0NTgxMA.GKU26_.tbAUlLU_YCzStGCpAwpr2R15KsWBNPHqaI7i5A')
