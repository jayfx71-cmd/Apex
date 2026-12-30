"""Sends SAMPLE messages to the channel so you can see how APEX VIP looks. Sample prices only, not real signals."""
import os, sys, time
import scalp_bot as sb

chat = os.environ.get("TELEGRAM_CHAT_ID", "")
if not chat:
    print("No chat id found. Check the TELEGRAM_CHAT_ID secret.")
    sys.exit(1)
sb.b.TG_CHAT = chat
send = sb._tg_send

def tr(n, side, entry, sl, tp, ratio, session="MORNING"):
    return {"n": n, "session": session, "side": side, "entry": entry, "sl": sl, "tp": tp, "ratio": ratio, "risk": abs(entry - sl)}

a = tr(1, "BUY", 2642.00, 2636.00, 2654.00, 2)
b2 = tr(2, "SELL", 2651.40, 2655.40, 2639.40, 3)
send("\U0001F9EA <b>TEST PREVIEW</b> \u2014 sample messages only, not real signals"); time.sleep(2)
send(sb.SESSION_TEXT["MORNING"][0]); time.sleep(2)
send("\u26A1 <b>New signal coming up...</b> get ready"); time.sleep(2)
sb._tg_photo(sb.make_scalp_image(a), sb.caption(a)); time.sleep(2)
send("\U0001F6E1 <b>Set BE now</b> \u00b7 BUY XAU/USD\nPrice has moved in your favour. Move your stop loss to your entry:\n<code>2642.00</code>\n\n\U0001F446 <i>Tap on the price number to copy</i>"); time.sleep(2)
send("\u23F0 <b>Close your open trade before the next signal</b>\n\U0001F514 <b>Close #1 BUY XAU/USD</b> now\nMarket price: <code>2648.30</code>\n\n\U0001F446 <i>Tap on the price number to copy</i>"); time.sleep(2)
sb._tg_photo(sb.make_scalp_image(b2), sb.caption(b2)); time.sleep(2)
w = [dict(a, result="TP", r=2.0), dict(b2, result="TP", r=3.0)]
send(sb.results_text(w)); time.sleep(2)
import apex_recap
sb._tg_photo(apex_recap.day_card("Sat 12 Dec", w, 1, 3, "recap.png"), ""); time.sleep(2)
send(sb.SESSION_TEXT["MORNING"][1])
print("Preview sent.")
