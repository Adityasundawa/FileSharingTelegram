# (©)CodeXBotz

from datetime import datetime, date
import os
import asyncio
from pyrogram import Client, filters, __version__
from pyrogram.enums import ParseMode
from pyrogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from pyrogram.errors import FloodWait, UserIsBlocked, InputUserDeactivated

from bot import Bot
# <-- MODIFIKASI: Impor FORCE_SUB_CHANNEL, bukan hanya FORCE_MSG
from config import ADMINS, FORCE_SUB_CHANNEL, FORCE_MSG, START_MSG, CUSTOM_CAPTION, DISABLE_CHANNEL_BUTTON, PROTECT_CONTENT, VERIFY_DOMAIN, VERIFY_PREMIUM_DAYS, VERIFY_WAIT_SECONDS
from helper_func import subscribed, encode, decode, get_messages
from database.database import add_user, consume_verify_token, create_verify_token, decrease_daily_limit, del_user, expire_premium, find_user, full_userbase, grant_premium, present_user, reset_daily_limit, update_new_user


@Bot.on_message(filters.command('start') & filters.private & subscribed)
async def start_command(client: Client, message: Message):
    id = message.from_user.id
    username = message.from_user.username
    if not await present_user(id):
        try:
            await add_user(id, username)
        except:
            pass
    
    text = message.text
    if len(text) > 7:
        try:
            base64_string = text.split(" ", 1)[1]
        except:
            return

        if base64_string.startswith("verify_"):
            token = base64_string[len("verify_"):]
            if await consume_verify_token(token, id):
                await grant_premium(id)
                await message.reply(
                    f"✅ <b>Verifikasi berhasil!</b>\n\nKamu mendapat akses premium selama <b>{VERIFY_PREMIUM_DAYS} hari</b>.",
                    quote=True
                )
            else:
                await message.reply(
                    "❌ Link verifikasi tidak valid atau sudah kadaluarsa.\n\nSilakan minta link baru dari pesan sebelumnya.",
                    quote=True
                )
            return

        string = await decode(base64_string)
        argument = string.split("-")
        
        if len(argument) == 3:
            try:
                start = int(int(argument[1]) / abs(client.db_channel.id))
                end = int(int(argument[2]) / abs(client.db_channel.id))
            except:
                return
            if start <= end:
                ids = range(start, end + 1)
            else:
                ids = []
                i = start
                while True:
                    ids.append(i)
                    i -= 1
                    if i < end:
                        break
        elif len(argument) == 2:
            try:
                ids = [int(int(argument[1]) / abs(client.db_channel.id))]
            except:
                return
        else:
            await message.reply("Link tidak valid.")
            return

        temp_msg = await message.reply("Mohon tunggu sebentar...")
        
        # <-- PERBAIKAN 1: Inisialisasi variabel messages
        messages = None 

        try:
            res = await find_user(id)
            user_premium = res["user_premium"]
            premium_expiry = res["premium_expiry"]
            last_access_str = res["last_access"]
            last_access_date = datetime.strptime(last_access_str, '%Y-%m-%d').date()
            current_date = date.today()
            daily_limit = res["daily_limit"]
            new_user = res["new_user"]

            is_premium = False
            if user_premium == "yes":
                if not premium_expiry:
                    is_premium = True  # tidak ada tanggal expiry = premium permanen
                else:
                    expiry_date = datetime.strptime(premium_expiry, '%Y-%m-%d').date()
                    if current_date <= expiry_date:
                        is_premium = True
                    else:
                        await expire_premium(id)  # sudah lewat, turunkan ke non-premium

            if is_premium:
                messages = await get_messages(client, ids)
            else:
                if new_user == "yes":
                    messages = await get_messages(client, ids)
                    await update_new_user(id)
                else:
                    if last_access_date < current_date:
                        messages = await get_messages(client, ids)
                        await reset_daily_limit(id)
                    else:
                        if daily_limit <= 0:
                            button_rows = []
                            if VERIFY_DOMAIN:
                                verify_token = await create_verify_token(id)
                                verify_link = f"{VERIFY_DOMAIN}/?token={verify_token}&bot={client.username}&wait={VERIFY_WAIT_SECONDS}"
                                button_rows.append([InlineKeyboardButton("🔓 Verifikasi buat akses gratis", url=verify_link)])
                                limit_text = f'''Ups! Batas harian Anda sudah habis. \n\n Jangan khawatir, Anda bisa lanjut lagi Besok \n\n Atau verifikasi sebentar untuk dapat akses premium {VERIFY_PREMIUM_DAYS} hari gratis!\n\n KLIK LINK DIBAWAH INI UNTUK VERIFIKASI'''
                            else:
                                limit_text = '''Ups! Batas harian Anda sudah habis. \n\n Jangan khawatir, Anda bisa lanjut lagi Besok \n\n Silakan kembali besok atau upgrade ke premium sekarang untuk akses tanpa batas!.\n\n \n\n KLIK LINK DIBAWAH INI UNTUK BISA JADI PREMIUM '''
                            button_rows.append([InlineKeyboardButton("Premium Permanen Disini", url="https://numpang.xyz/D33IuW")])
                            buttons = InlineKeyboardMarkup(button_rows)
                            # <-- PERBAIKAN 2: Edit pesan, bukan kirim baru
                            await temp_msg.edit_text(
                                text=limit_text,
                                reply_markup=buttons
                            )
                            # <-- PERBAIKAN 3: Hentikan fungsi di sini!
                            return
                        else:
                            messages = await get_messages(client, ids)

        except Exception as e:
            await temp_msg.edit_text(f"Terjadi kesalahan: {str(e)}")
            return

        await temp_msg.delete()

        if messages:
            for msg in messages:
                if msg.video or msg.document or msg.photo:
                    await decrease_daily_limit(id)
                
                caption = ""
                if msg.caption:
                    caption = msg.caption.html
                
                if CUSTOM_CAPTION and msg.document:
                    caption = CUSTOM_CAPTION.format(
                        previouscaption=caption, filename=msg.document.file_name)

                reply_markup = None if DISABLE_CHANNEL_BUTTON else msg.reply_markup
                
                try:
                    await msg.copy(
                        chat_id=message.from_user.id, caption=caption, parse_mode=ParseMode.HTML,
                        reply_markup=reply_markup, protect_content=PROTECT_CONTENT
                    )
                    await asyncio.sleep(0.5)
                except FloodWait as e:
                    await asyncio.sleep(e.x)
                    await msg.copy(
                        chat_id=message.from_user.id, caption=caption, parse_mode=ParseMode.HTML,
                        reply_markup=reply_markup, protect_content=PROTECT_CONTENT
                    )
                except Exception:
                    pass
        return
    else:
        reply_markup = InlineKeyboardMarkup(
            [
                [
                    InlineKeyboardButton("😊 About Me", callback_data="about"),
                    InlineKeyboardButton("🔒 Close", callback_data="close")
                ]
            ]
        )
        await message.reply_text(
            text=START_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=reply_markup,
            disable_web_page_preview=True,
            quote=True
        )
        return

# =========================================================================================================
#                   FUNGSI UNTUK FORCE SUBSCRIBE (YANG BELUM JOIN)
# =========================================================================================================

@Bot.on_message(filters.command('start') & filters.private)
async def not_joined(client: Client, message: Message):
    # <-- MODIFIKASI TOTAL DIMULAI DI SINI
    buttons = []
    # Lakukan perulangan untuk setiap channel di list FORCE_SUB_CHANNEL dari config.py
    for channel_id in FORCE_SUB_CHANNEL:
        try:
            # Dapatkan detail channel untuk mengambil judul dan membuat link invite
            chat = await client.get_chat(channel_id)
            invite_link = await client.export_chat_invite_link(channel_id)
            # Tambahkan tombol untuk setiap channel
            buttons.append(
                [InlineKeyboardButton(f"Join {chat.title}", url=invite_link)]
            )
        except Exception as e:
            print(f"Error saat membuat tombol untuk channel {channel_id}: {e}")
            # Jika bot tidak admin atau ID salah, channel ini akan dilewati
            pass

    # Tambahkan tombol "Try Again" seperti sebelumnya
    try:
        buttons.append(
            [
                InlineKeyboardButton(
                    text='🔄 Try Again',
                    url=f"https://t.me/{client.username}?start={message.command[1]}"
                )
            ]
        )
    except IndexError:
        # Jika /start biasa tanpa link, tidak perlu tombol Try Again dengan link
        pass
    
    # Kirim pesan dengan semua tombol yang sudah dibuat
    if buttons:
        await message.reply(
            text=FORCE_MSG.format(
                first=message.from_user.first_name,
                last=message.from_user.last_name,
                username=None if not message.from_user.username else '@' + message.from_user.username,
                mention=message.from_user.mention,
                id=message.from_user.id
            ),
            reply_markup=InlineKeyboardMarkup(buttons),
            quote=True,
            disable_web_page_preview=True
        )
    # <-- MODIFIKASI TOTAL BERAKHIR DI SINI

# Sisanya adalah kode admin, tidak perlu diubah.
# =========================================================================================================

@Bot.on_message(filters.command('users') & filters.private & filters.user(ADMINS))
async def get_users(client: Bot, message: Message):
    msg = await client.send_message(chat_id=message.chat.id, text="<i>Processing...</i>")
    users = await full_userbase()
    await msg.edit(f"<b>{len(users)}</b> users are using this bot")


@Bot.on_message(filters.private & filters.command('broadcast') & filters.user(ADMINS))
async def send_text(client: Bot, message: Message):
    if message.reply_to_message:
        query = await full_userbase()
        broadcast_msg = message.reply_to_message
        total = 0
        successful = 0
        blocked = 0
        deleted = 0
        unsuccessful = 0

        pls_wait = await message.reply("<i>Broadcasting Message.. This will Take Some Time</i>")
        for chat_id in query:
            try:
                await broadcast_msg.copy(chat_id)
                successful += 1
            except FloodWait as e:
                await asyncio.sleep(e.x)
                await broadcast_msg.copy(chat_id)
                successful += 1
            except UserIsBlocked:
                await del_user(chat_id)
                blocked += 1
            except InputUserDeactivated:
                await del_user(chat_id)
                deleted += 1
            except:
                unsuccessful += 1
                pass
            total += 1

        status = f"""<b><u>Broadcast Completed</u>

Total Users: <code>{total}</code>
Successful: <code>{successful}</code>
Blocked Users: <code>{blocked}</code>
Deleted Accounts: <code>{deleted}</code>
Unsuccessful: <code>{unsuccessful}</code></b>"""

        return await pls_wait.edit(status)

    else:
        msg = await message.reply("<code>Use this command as a reply to any telegram message.</code>")
        await asyncio.sleep(8)
        await msg.delete()