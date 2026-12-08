from config import Config
from helper.database import digital_botz
from helper.utils import get_seconds, humanbytes
import os, sys, time, asyncio, logging, datetime, traceback
from pathlib import Path
from zoneinfo import ZoneInfo
from pyrogram.types import Message, LinkPreviewOptions
from pyrogram import Client, filters
from html import escape
from pyrogram.errors import (
    FloodWait,
    InputUserDeactivated,
    UserIsBlocked,
    PeerIdInvalid,
)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


@Client.on_message(filters.command("status") & filters.user(Config.ADMIN))
async def get_stats(bot, message):
    total_users = await digital_botz.total_users_count()
    if bot.premium:
        total_premium_users = await digital_botz.total_premium_users_count()
    else:
        total_premium_users = "Disabled ✅"
    uptime = time.strftime("%Hh%Mm%Ss", time.gmtime(time.time() - bot.uptime))
    start_t = time.time()
    rkn = await message.reply("<b>ᴘʀᴏᴄᴇssɪɴɢ.....</b>")
    end_t = time.time()
    time_taken_s = (end_t - start_t) * 1000
    await rkn.edit(
        text=f"<b>--Bᴏᴛ Sᴛᴀᴛᴜꜱ--</b> \n\n<b>⌚️ Bᴏᴛ Uᴩᴛɪᴍᴇ:</b> {uptime} \n<b>🐌 Cᴜʀʀᴇɴᴛ Pɪɴɢ:</b> <code>{time_taken_s:.3f} ᴍꜱ</code> \n<b>👭 Tᴏᴛᴀʟ Uꜱᴇʀꜱ:</b> <code>{total_users}</code>\n<b>💸 ᴛᴏᴛᴀʟ ᴘʀᴇᴍɪᴜᴍ ᴜsᴇʀs:</b> <code>{total_premium_users}</code>"
    )


@Client.on_message(filters.command("logs") & filters.user(Config.ADMIN))
async def log_file(b, m):
    try:
        await m.reply_document(Config.LOG_FILE)
    except Exception as e:
        await m.reply(str(e))


@Client.on_message(filters.command("addpremium") & filters.user(Config.ADMIN))
async def add_premium(client, message):
    if not client.premium:
        return await message.reply_text("premium mode disabled ✅")
    if client.uploadlimit:
        if len(message.command) < 4:
            return await message.reply_text(
                "Usage : /addpremium user_id Plan_Type (e.g... <code>Pro</code>, <code>UltraPro</code>) time (e.g., '1 day for days', '1 hour for hours', or '1 min for minutes', or '1 month for months' or '1 year for year')"
            )
        user_id = int(message.command[1])
        plan_type = message.command[2]
        if plan_type not in ["Pro", "UltraPro"]:
            return await message.reply_text(
                "Invalid Plan Type. Please use 'Pro' or 'UltraPro'."
            )
        time_string = " ".join(message.command[3:])
        time_zone = datetime.datetime.now(ZoneInfo("Asia/Kolkata"))
        current_time = time_zone.strftime("%d-%m-%Y\n⏱️ ᴊᴏɪɴɪɴɢ ᴛɪᴍᴇ : %I:%M:%S %p")
        user = await client.get_users(user_id)
        if plan_type == "Pro":
            limit = 107374182400
            type = "Pro"
        elif plan_type == "UltraPro":
            limit = 1073741824000
            type = "UltraPro"

        seconds = await get_seconds(time_string)
        if seconds <= 0:
            return await message.reply_text(
                "Invalid time format. Please use <code>/addpremium user_id 1 year 1 month 1 day 1 min 10 s</code>"
            )
        expiry_time = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
        user_data = {"id": user_id, "expiry_time": expiry_time}
        await digital_botz.add_premium(user_id, user_data, limit, type)
        user_data = await digital_botz.get_user_data(user_id)
        limit = user_data.get("uploadlimit", 0)
        type = user_data.get("usertype", "Free")
        data = await digital_botz.get_user(user_id)
        expiry = data.get("expiry_time")
        expiry_str_in_ist = expiry.astimezone(ZoneInfo("Asia/Kolkata")).strftime(
            "%d-%m-%Y\n⏱️ ᴇxᴘɪʀʏ ᴛɪᴍᴇ : %I:%M:%S %p"
        )
        await message.reply_text(
            f"ᴘʀᴇᴍɪᴜᴍ ᴀᴅᴅᴇᴅ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ✅\n\n👤 ᴜꜱᴇʀ : {user.mention}\n⚡ ᴜꜱᴇʀ ɪᴅ : <code>{user_id}</code>\nᴘʟᴀɴ :- <code>{type}</code>\nᴅᴀɪʟʏ ᴜᴘʟᴏᴀᴅ ʟɪᴍɪᴛ :- <code>{humanbytes(limit)}</code>\n⏰ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ : <code>{escape(str(time_string))}</code>\n\n⏳ ᴊᴏɪɴɪɴɢ ᴅᴀᴛᴇ : {current_time}\n\n⌛️ ᴇxᴘɪʀʏ ᴅᴀᴛᴇ : {expiry_str_in_ist}",
            link_preview_options=LinkPreviewOptions(is_disabled=True),
        )
        await client.send_message(
            chat_id=user_id,
            text=f"👋 ʜᴇʏ {user.mention},\nᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴘᴜʀᴄʜᴀꜱɪɴɢ ᴘʀᴇᴍɪᴜᴍ.\nᴇɴᴊᴏʏ !! ✨🎉\n\n⏰ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ : <code>{escape(str(time_string))}</code>\nᴘʟᴀɴ :- <code>{type}</code>\nᴅᴀɪʟʏ ᴜᴘʟᴏᴀᴅ ʟɪᴍɪᴛ :- <code>{humanbytes(limit)}</code>\n⏳ ᴊᴏɪɴɪɴɢ ᴅᴀᴛᴇ : {current_time}\n\n⌛️ ᴇxᴘɪʀʏ ᴅᴀᴛᴇ : {expiry_str_in_ist}",
            link_preview_options=LinkPreviewOptions(is_disabled=True),
        )
    else:
        if len(message.command) < 3:
            return await message.reply_text(
                "Usage : /addpremium user_id time (e.g., '1 day for days', '1 hour for hours', or '1 min for minutes', or '1 month for months' or '1 year for year')"
            )
        user_id = int(message.command[1])
        time_string = " ".join(message.command[2:])
        time_zone = datetime.datetime.now(ZoneInfo("Asia/Kolkata"))
        current_time = time_zone.strftime("%d-%m-%Y\n⏱️ ᴊᴏɪɴɪɴɢ ᴛɪᴍᴇ : %I:%M:%S %p")
        user = await client.get_users(user_id)
        seconds = await get_seconds(time_string)
        if seconds <= 0:
            return await message.reply_text(
                "Invalid time format. Please use <code>/addpremium user_id 1 year 1 month 1 day 1 min 10 s</code>"
            )
        expiry_time = datetime.datetime.now() + datetime.timedelta(seconds=seconds)
        user_data = {"id": user_id, "expiry_time": expiry_time}
        await digital_botz.add_premium(user_id, user_data)
        data = await digital_botz.get_user(user_id)
        expiry = data.get("expiry_time")
        expiry_str_in_ist = expiry.astimezone(ZoneInfo("Asia/Kolkata")).strftime(
            "%d-%m-%Y\n⏱️ ᴇxᴘɪʀʏ ᴛɪᴍᴇ : %I:%M:%S %p"
        )
        await message.reply_text(
            f"ᴘʀᴇᴍɪᴜᴍ ᴀᴅᴅᴇᴅ ꜱᴜᴄᴄᴇꜱꜱꜰᴜʟʟʏ ✅\n\n👤 ᴜꜱᴇʀ : {user.mention}\n⚡ ᴜꜱᴇʀ ɪᴅ : <code>{user_id}</code>\n⏰ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ : <code>{escape(str(time_string))}</code>\n\n⏳ ᴊᴏɪɴɪɴɢ ᴅᴀᴛᴇ : {current_time}\n\n⌛️ ᴇxᴘɪʀʏ ᴅᴀᴛᴇ : {expiry_str_in_ist}",
            link_preview_options=LinkPreviewOptions(is_disabled=True),
        )
        await client.send_message(
            chat_id=user_id,
            text=f"👋 ʜᴇʏ {user.mention},\nᴛʜᴀɴᴋ ʏᴏᴜ ꜰᴏʀ ᴘᴜʀᴄʜᴀꜱɪɴɢ ᴘʀᴇᴍɪᴜᴍ.\nᴇɴᴊᴏʏ !! ✨🎉\n\n⏰ ᴘʀᴇᴍɪᴜᴍ ᴀᴄᴄᴇꜱꜱ : <code>{escape(str(time_string))}</code>\n⏳ ᴊᴏɪɴɪɴɢ ᴅᴀᴛᴇ : {current_time}\n\n⌛️ ᴇxᴘɪʀʏ ᴅᴀᴛᴇ : {expiry_str_in_ist}",
            link_preview_options=LinkPreviewOptions(is_disabled=True),
        )


@Client.on_message(filters.command("removepremium") & filters.user(Config.ADMIN))
async def remove_premium(bot, message):
    if not bot.premium:
        return await message.reply_text("premium mode disabled ✅")
    if len(message.command) == 2:
        user_id = int(message.command[1])  # Convert the user_id to integer
        user = await bot.get_users(user_id)
        if await digital_botz.has_premium_access(user_id):
            await digital_botz.remove_premium(user_id)
            await message.reply_text(
                f"ʜᴇʏ {user.mention}, ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ sᴜᴄᴄᴇssғᴜʟʟʏ ʀᴇᴍᴏᴠᴇᴅ."
            )
            await bot.send_message(
                chat_id=user_id,
                text=f"<b>ʜᴇʏ {user.mention},\n\n✨ ʏᴏᴜʀ ᴀᴄᴄᴏᴜɴᴛ ʜᴀs ʙᴇᴇɴ ʀᴇᴍᴏᴠᴇᴅ ᴛᴏ ᴏᴜʀ ᴘʀᴇᴍɪᴜᴍ ᴘʟᴀɴ\n\nᴄʜᴇᴄᴋ ʏᴏᴜʀ ᴘʟᴀɴ ʜᴇʀᴇ /myplan</b>",
            )
        else:
            await message.reply_text(
                "ᴜɴᴀʙʟᴇ ᴛᴏ ʀᴇᴍᴏᴠᴇ ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀ !\nᴀʀᴇ ʏᴏᴜ ꜱᴜʀᴇ, ɪᴛ ᴡᴀꜱ ᴀ ᴘʀᴇᴍɪᴜᴍ ᴜꜱᴇʀ ɪᴅ ?"
            )
    else:
        await message.reply_text("ᴜꜱᴀɢᴇ : /removepremium ᴜꜱᴇʀ ɪᴅ")


@Client.on_message(
    filters.private & filters.command("restart") & filters.user(Config.ADMIN)
)
async def restart_bot(b, m):
    rkn = await b.send_message(
        text="<b>🔄 ᴘʀᴏᴄᴇssᴇs sᴛᴏᴘᴘᴇᴅ. ʙᴏᴛ ɪs ʀᴇsᴛᴀʀᴛɪɴɢ.....</b>", chat_id=m.chat.id
    )
    failed = 0
    success = 0
    deactivated = 0
    blocked = 0
    start_time = time.time()
    total_users = await digital_botz.total_users_count()
    all_users = await digital_botz.get_all_users()
    async for user in all_users:
        try:
            restart_msg = f"ʜᴇʏ, {(await b.get_users(user['_id'])).mention}\n\n<b>🔄 ᴘʀᴏᴄᴇssᴇs sᴛᴏᴘᴘᴇᴅ. ʙᴏᴛ ɪs ʀᴇsᴛᴀʀᴛɪɴɢ.....\n\n✅️ ʙᴏᴛ ɪs ʀᴇsᴛᴀʀᴛᴇᴅ. ɴᴏᴡ ʏᴏᴜ ᴄᴀɴ ᴜsᴇ ᴍᴇ.</b>"
            await b.send_message(user["_id"], restart_msg)
            success += 1
        except InputUserDeactivated:
            deactivated += 1
            await digital_botz.delete_user(user["_id"])
        except UserIsBlocked:
            blocked += 1
            await digital_botz.delete_user(user["_id"])
        except FloodWait as e:
            await asyncio.sleep(e.seconds)
            failed += 1
        except PeerIdInvalid:
            failed += 1
            logger.warning("restart: peer not cached for %s, skipping", user["_id"])
        except Exception as e:
            failed += 1
            logger.warning("restart broadcast failed: %s", e)
        try:
            await rkn.edit(
                f"<u>ʀᴇsᴛᴀʀᴛ ɪɴ ᴩʀᴏɢʀᴇꜱꜱ:</u>\n\n• ᴛᴏᴛᴀʟ ᴜsᴇʀs: {total_users}\n• sᴜᴄᴄᴇssғᴜʟ: {success}\n• ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs: {blocked}\n• ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛs: {deactivated}\n• ᴜɴsᴜᴄᴄᴇssғᴜʟ: {failed}"
            )
        except FloodWait as e:
            await asyncio.sleep(e.seconds)
    completed_restart = datetime.timedelta(seconds=int(time.time() - start_time))
    await rkn.edit(
        f"ᴄᴏᴍᴘʟᴇᴛᴇᴅ ʀᴇsᴛᴀʀᴛ: {completed_restart}\n\n• ᴛᴏᴛᴀʟ ᴜsᴇʀs: {total_users}\n• sᴜᴄᴄᴇssғᴜʟ: {success}\n• ʙʟᴏᴄᴋᴇᴅ ᴜsᴇʀs: {blocked}\n• ᴅᴇʟᴇᴛᴇᴅ ᴀᴄᴄᴏᴜɴᴛs: {deactivated}\n• ᴜɴsᴜᴄᴄᴇssғᴜʟ: {failed}"
    )
    os.execl(sys.executable, sys.executable, *sys.argv)


@Client.on_message(
    filters.private & filters.command("ban") & filters.user(Config.ADMIN)
)
async def ban(c: Client, m: Message):
    if len(m.command) == 1:
        await m.reply_text(
            "Use this command to ban any user from the bot.\n\n"
            "Usage:\n\n"
            "<code>/ban user_id ban_duration ban_reason</code>\n\n"
            "Eg: <code>/ban 1234567 28 You misused me.</code>\n"
            "This will ban user with id <code>1234567</code> for <code>28</code> days for the reason <code>You misused me</code>."
        )
        return

    try:
        user_id = int(m.command[1])
        ban_duration = int(m.command[2])
        ban_reason = " ".join(m.command[3:])
        ban_log_text = f"Banning user {user_id} for {ban_duration} days for the reason {ban_reason}."
        try:
            await c.send_message(
                user_id,
                f"You are banned to use this bot for <b>{ban_duration}</b> day(s) for the reason <i>{escape(str(ban_reason))}</i> \n\n"
                f"<b>Message from the admin</b>",
            )
            ban_log_text += "\n\nUser notified successfully!"
        except Exception:
            logger.exception("failed to notify banned user %s", user_id)
            ban_log_text += f"\n\nUser notification failed! \n\n<code>{escape(traceback.format_exc())}</code>"

        await digital_botz.ban_user(user_id, ban_duration, ban_reason)
        await m.reply_text(ban_log_text)
    except Exception:
        logger.exception("ban command failed")
        await m.reply_text(
            f"Error occoured! Traceback given below\n\n<code>{escape(traceback.format_exc())}</code>"
        )


@Client.on_message(
    filters.private & filters.command("unban") & filters.user(Config.ADMIN)
)
async def unban(c: Client, m: Message):
    if len(m.command) == 1:
        await m.reply_text(
            "Use this command to unban any user.\n\n"
            "Usage:\n\n<code>/unban user_id</code>\n\n"
            "Eg: <code>/unban 1234567</code>\n"
            "This will unban user with id <code>1234567</code>."
        )
        return

    try:
        user_id = int(m.command[1])
        unban_log_text = f"Unbanning user {user_id}"
        try:
            await c.send_message(user_id, "Your ban was lifted!")
            unban_log_text += "\n\nUser notified successfully!"
        except Exception:
            logger.exception("failed to notify unbanned user %s", user_id)
            unban_log_text += f"\n\nUser notification failed! \n\n<code>{escape(traceback.format_exc())}</code>"
        await digital_botz.remove_ban(user_id)
        await m.reply_text(unban_log_text)
    except Exception:
        logger.exception("unban command failed")
        await m.reply_text(
            f"Error occurred! Traceback given below\n\n<code>{escape(traceback.format_exc())}</code>"
        )


@Client.on_message(
    filters.private & filters.command("banned") & filters.user(Config.ADMIN)
)
async def _banned_users(_, m: Message):
    all_banned_users = await digital_botz.get_all_banned_users()
    banned_usr_count = 0
    text = ""
    async for banned_user in all_banned_users:
        user_id = banned_user[
            "_id"
        ]  # col docs key on _id; 'id' only exists in the premium collection
        ban_duration = banned_user["ban_status"]["ban_duration"]
        banned_on = banned_user["ban_status"]["banned_on"]
        ban_reason = banned_user["ban_status"]["ban_reason"]
        banned_usr_count += 1
        text += (
            f"> <b>user_id</b>: <code>{user_id}</code>, <b>Ban Duration</b>: <code>{ban_duration}</code>, "
            f"<b>Banned on</b>: <code>{banned_on}</code>, <b>Reason</b>: <code>{escape(str(ban_reason))}</code>\n\n"
        )
    reply_text = f"Total banned user(s): <code>{banned_usr_count}</code>\n\n{text}"
    if len(reply_text) > 4096:
        Path("banned-users.txt").write_text(reply_text, encoding="utf-8")
        await m.reply_document("banned-users.txt")
        Path("banned-users.txt").unlink(missing_ok=True)
        return
    await m.reply_text(reply_text)


@Client.on_message(
    filters.command("broadcast") & filters.user(Config.ADMIN) & filters.reply
)
async def broadcast_handler(bot: Client, m: Message):
    await bot.send_message(
        Config.LOG_CHANNEL,
        f"{m.from_user.mention} or {m.from_user.id} Iꜱ ꜱᴛᴀʀᴛᴇᴅ ᴛʜᴇ Bʀᴏᴀᴅᴄᴀꜱᴛ......",
    )
    all_users = await digital_botz.get_all_users()
    broadcast_msg = m.reply_to_message
    sts_msg = await m.reply_text("Bʀᴏᴀᴅᴄᴀꜱᴛ Sᴛᴀʀᴛᴇᴅ..!")
    done = 0
    failed = 0
    success = 0
    start_time = time.time()
    total_users = await digital_botz.total_users_count()
    async for user in all_users:
        sts = await send_msg(user["_id"], broadcast_msg)
        if sts == 200:
            success += 1
        else:
            failed += 1
        if sts == 400:
            await digital_botz.delete_user(user["_id"])
        done += 1
        if not done % 20:
            await sts_msg.edit(
                f"Bʀᴏᴀᴅᴄᴀꜱᴛ Iɴ Pʀᴏɢʀᴇꜱꜱ: \nTᴏᴛᴀʟ Uꜱᴇʀꜱ {total_users} \nCᴏᴍᴩʟᴇᴛᴇᴅ: {done} / {total_users}\nSᴜᴄᴄᴇꜱꜱ: {success}\nFᴀɪʟᴇᴅ: {failed}"
            )
    completed_in = datetime.timedelta(seconds=int(time.time() - start_time))
    await sts_msg.edit(
        f"Bʀᴏᴀᴅᴄᴀꜱᴛ Cᴏᴍᴩʟᴇᴛᴇᴅ: \nCᴏᴍᴩʟᴇᴛᴇᴅ Iɴ <code>{completed_in}</code>.\n\nTᴏᴛᴀʟ Uꜱᴇʀꜱ {total_users}\nCᴏᴍᴩʟᴇᴛᴇᴅ: {done} / {total_users}\nSᴜᴄᴄᴇꜱꜱ: {success}\nFᴀɪʟᴇᴅ: {failed}"
    )


async def send_msg(user_id, message):
    try:
        await message.copy(chat_id=int(user_id))
        return 200
    except FloodWait as e:
        await asyncio.sleep(e.seconds)
        return await send_msg(user_id, message)
    except InputUserDeactivated:
        logger.info(f"{user_id} : Dᴇᴀᴄᴛɪᴠᴀᴛᴇᴅ")
        return 400
    except UserIsBlocked:
        logger.info(f"{user_id} : Bʟᴏᴄᴋᴇᴅ Tʜᴇ Bᴏᴛ")
        return 400
    except PeerIdInvalid:
        logger.info(f"{user_id} : Uꜱᴇʀ Iᴅ Iɴᴠᴀʟɪᴅ")
        return 400
    except Exception as e:
        logger.error(f"{user_id} : {e}")
        return 500
