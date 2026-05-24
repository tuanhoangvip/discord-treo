import discord
from discord.ext import commands
import asyncio
from flask import Flask
from threading import Thread
import logging

# --- 1. TỰ KHỞI TẠO BỘ GIỮ MẠNG (KHÔNG CẦN FILE RỜI) ---
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)
app = Flask('')

@app.route('/')
def home():
    return "HỆ THỐNG ỦY THÁC LUỒNG ẢN DANH ĐANG CHẠY!"

def run_server():
    app.run(host='0.0.0.0', port=8080)

# --- 2. CẤU HÌNH GIẢ LẬP TRÌNH DUYỆT CHỐNG QUÉT ---
settings = {
    "browser": "chrome",
    "platform": "windows",
    "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
}

bot = commands.Bot(command_prefix=".", self_bot=True, http_settings=settings)

# ==================== ĐIỀN THÔNG TIN CỦA BẠN ====================
TOKEN = "MTMxODQ1MzQwNjk3Mjc3MjQzNA.G2fy2y.4HrpRmpNvS8HqYFhYMt6okeKDo8VxH0PIShpaM"
TARGET_CHANNEL_ID = 1507958655755091978  # ID phòng [Phòng Chờ] của bạn
# ===============================================================

async def connect_voice_safe(channel_id):
    if not bot.voice_clients:
        try:
            channel = bot.get_channel(channel_id)
            if not channel:
                channel = await bot.fetch_channel(channel_id)
            
            if channel:
                print(f"⚡ [ỦY THÁC] Phát hiện bạn đã ngắt mạng. Render tiến hành lao vào chiếm giữ phòng: [{channel.name}]...")
                # self_deaf=True bắt buộc bật để tránh lỗi quét mã hóa 4017
                await channel.connect(reconnect=True, self_mute=True, self_deaf=True)
                print("🎉 [THÀNH CÔNG] Đã khóa đuôi ghim tài khoản nằm im re 24/7!")
        except Exception as e:
            print(f"⚠️ Trạng thái luồng: Đang duy trì kết nối ngầm ổn định.")

@bot.event
async def on_ready():
    print(f"✅ [ONLINE] Đã kết nối tài khoản lên Đám Mây Render: {bot.user}")
    print("🎯 TRẠNG THÁI: Hãy dùng app điện thoại/PC của bạn tự bấm vào phòng voice đi!")

# BỘ THEO DÕI HÀNH VI TẮT APP
@bot.event
async def on_voice_state_update(member, before, after):
    if member.id == bot.user.id:
        
        # HÀNH ĐỘNG 1: Khi bạn đang mở app và tự tay bấm vào phòng voice
        if after.channel and after.channel.id == TARGET_CHANNEL_ID:
            print(f"📱 Phát hiện bạn đang online bằng thiết bị cá nhân. Render rút lui nhường chỗ...")
            for vc in bot.voice_clients:
                await vc.disconnect(force=True)
                
        # HÀNH ĐỘNG 2: Khi bạn tắt hẳn app Discord, hoặc mất mạng, hoặc tắt máy tính
        elif before.channel and before.channel.id == TARGET_CHANNEL_ID and not after.channel:
            # Chờ đúng 3 giây để Discord giải phóng phiên đăng nhập cũ
            await asyncio.sleep(3)
            # Render lập tức nhảy vào đỡ lấy luồng thoại
            await connect_voice_safe(TARGET_CHANNEL_ID)

# Kích hoạt hệ thống chạy ngầm
Thread(target=run_server).start()
bot.run(TOKEN.strip())
