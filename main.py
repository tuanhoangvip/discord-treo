import discord
from discord.ext import commands
import asyncio
import random
import os
from keep_alive import keep_alive

bot = commands.Bot(command_prefix=".", self_bot=True)

# ==================== CẤU HÌNH THÔNG TIN SỬ DỤNG ====================
# Điền Token, ID phòng và ID của bạn vào đây
TOKEN = "MTMxODQ1MzQwNjk3Mjc3MjQzNA.GVOWzJ.gIU9xJgmAyTqotf9CBPpYGysR6d4cvNmXVbzNU"
TARGET_CHANNEL_ID = 1507956148211286176  # ID phòng voice muốn treo
OWNER_ID = 1318453406972772434           # ID tài khoản của bạn để ra lệnh từ xa
# ====================================================================

current_vc = None
is_running = True

async def connect_voice(channel_id):
    global current_vc
    if not is_running:
        return
    try:
        channel = bot.get_channel(channel_id)
        if not channel:
            channel = await bot.fetch_channel(channel_id)
            
        if isinstance(channel, discord.VoiceChannel):
            print(f"⏳ [HỆ THỐNG] Đang kết nối vào phòng voice: [{channel.name}]...")
            
            # Kết nối với cơ chế tự động khôi phục tối ưu
            current_vc = await channel.connect(
                reconnect=True, 
                self_mute=False,  # Để False để gửi luồng thoại trống (tránh bị bot quét treo)
                self_deaf=True    # Tắt tai nghe để tiết kiệm tối đa mạng mạng của Cloud
            )
            print(f"🎉 [THÀNH CÔNG] Đã treo acc tại server: [{channel.guild.name}]")
            
            # Tạo luồng voice fake liên tục để Discord không tính bạn là "treo máy/AFK"
            current_vc.start_recording(discord.sinks.WaveSink(), lambda s, c: None)
        else:
            print("❌ [LỖI] ID này không phải là phòng voice!")
    except Exception as e:
        print(f"⚠️ [CẢNH BÁO] Lỗi kết nối, sẽ thử lại sau: {e}")

@bot.event
async def on_ready():
    print(f"🚀 [ULTIMATE] Đã kích hoạt tài khoản: {bot.user}")
    await connect_voice(TARGET_CHANNEL_ID)

# --- TÍNH NĂNG ANTI-KICK THÔNG MINH (TRÁNH PHÁT HIỆN BOT) ---
@bot.event
async def on_voice_state_update(member, before, after):
    global is_running
    if not is_running:
        return
        
    # Nếu chính bạn bị đá ra khỏi phòng thoại mục tiêu
    if member.id == bot.user.id and before.channel and not after.channel:
        if before.channel.id == TARGET_CHANNEL_ID:
            # Tạo độ trễ ngẫu nhiên từ 3-7 giây giống người thật đang bấm vào lại phòng
            delay = random.randint(3, 7)
            print(f"🚨 Phát hiện bị sút khỏi phòng! Sẽ tự động vào lại sau {delay} giây...")
            await asyncio.sleep(delay)
            await connect_voice(TARGET_CHANNEL_ID)

# --- BỘ ĐIỀU KHIỂN TỪ XA CHUYÊN NGHIỆP QUA ĐIỆN THOẠI ---
@bot.event
async def on_message(message):
    global TARGET_CHANNEL_ID, current_vc, is_running
    
    # Chỉ nhận lệnh từ chính bạn gõ ra
    if message.author.id != OWNER_ID:
        return

    # Lệnh đổi phòng nhanh: .move ID_PHÒNG
    if message.content.startswith(".move"):
        try:
            new_id = int(message.content.split(" ")[1])
            TARGET_CHANNEL_ID = new_id
            print(f"📲 Lệnh từ xa: Di chuyển sang phòng ID {new_id}")
            if current_vc and current_vc.is_connected():
                await current_vc.disconnect()
            await connect_voice(new_id)
            await message.channel.send("✅ Đã chuyển phòng treo!", delete_after=3)
        except:
            await message.channel.send("❌ Cú pháp sai. Ví dụ: `.move 123456789`", delete_after=3)

    # Lệnh tắt treo tạm thời: .exit
    elif message.content.startswith(".exit"):
        is_running = False
        if current_vc and current_vc.is_connected():
            await current_vc.disconnect()
        await message.channel.send("🛑 Đã dừng treo voice vĩnh viễn.", delete_after=3)
        print("🛑 Hệ thống treo đã dừng.")

# KHỞI CHẠY KHÔNG GIAN LÀM VIỆC VÀ BOT
keep_alive()
bot.run(TOKEN)
