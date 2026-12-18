# FEATURE: Buy Subscription - Razorpay auto-verify (falls back to manual UPI/admin)
from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup as IKM, InlineKeyboardButton as IKB
from config import PLANS, ADMIN_USERNAME, UPI_ID, plans_text
from services import payments
from services.logger import log


@Client.on_callback_query(filters.regex("^buy$"))
async def buy(c, q):
    rows = [[IKB(f"{d} Days – ₹{p}", callback_data=f"pay_{d}")] for d, p in sorted(PLANS.items())]
    rows.append([IKB("💬 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")])
    rows.append([IKB("⬅️ Back", callback_data="home")])
    await q.edit_message_text(plans_text() + "\n\n👇 Plan chuno:", reply_markup=IKM(rows))


@Client.on_callback_query(filters.regex(r"^pay_(\d+)$"))
async def pay(c, q):
    days = int(q.matches[0].group(1))
    if days not in PLANS:
        return await q.answer("Invalid plan", show_alert=True)
    price = PLANS[days]
    if payments.enabled():
        try:
            link_id, url = await payments.create_link(q.from_user.id, days, price)
        except Exception as e:
            await log(c, f"❌ Razorpay error: {e}")
            return await q.answer("Payment link nahi ban paya. Admin se contact karo.", show_alert=True)
        kb = IKM([[IKB(f"💳 Pay ₹{price}", url=url)],
                  [IKB("✅ I've Paid - Verify", callback_data=f"chk_{link_id}")],
                  [IKB("⬅️ Back", callback_data="buy")]])
        return await q.edit_message_text(
            f"💎 <b>{days} Days Premium – ₹{price}</b>\n\nPay karke <b>I've Paid</b> dabao. "
            "Premium turant activate ho jayega.", reply_markup=kb)
    upi = f"\nUPI: <code>{UPI_ID}</code>" if UPI_ID else ""
    kb = IKM([[IKB("💬 Contact Admin", url=f"https://t.me/{ADMIN_USERNAME}")],
              [IKB("⬅️ Back", callback_data="buy")]])
    await q.edit_message_text(f"💎 <b>{days} Days – ₹{price}</b>{upi}\n\nPayment karke screenshot admin ko bhejo.",
                              reply_markup=kb)


@Client.on_callback_query(filters.regex(r"^chk_(\w+)$"))
async def check(c, q):
    try:
        status, until = await payments.check_link(q.matches[0].group(1), q.from_user.id)
    except Exception:
        return await q.answer("Verify nahi ho paya, thodi der baad try karo.", show_alert=True)
    if status == "paid":
        await log(c, f"💰 Payment: {q.from_user.mention} (<code>{q.from_user.id}</code>)")
        return await q.edit_message_text(f"🎉 Payment mil gayi! Premium active till <code>{until:%d %b %Y}</code>")
    if status == "already":
        return await q.answer("Ye payment pehle hi apply ho chuki hai.", show_alert=True)
    if status == "invalid":
        return await q.answer("Invalid order.", show_alert=True)
    await q.answer("⏳ Payment abhi receive nahi hui. Pay karke dobara dabao.", show_alert=True)
