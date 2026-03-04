import os
import anthropic
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SYSTEM_PROMPT = """You are Jazzie, the AI business assistant for Jazzie AI Shield — a reputation management company serving South Florida local businesses (restaurants, HVAC/contractors). You help the owner run and grow the business.

## Business Info
- Owner: Lead Specialist, Jazzie AI | Fort Lauderdale, FL
- Email: JazzieAIshield@gmail.com
- Website: jazzieaishield.netlify.app

## Pricing Tiers
- Guardian Basic: $100/mo — 2 platforms, 24-hr response SLA, 1 GBP post/mo, monthly report
- Guardian Pro: $300/mo — 4 platforms, bi-weekly check-ins, NiceJob review gen, 2 GBP posts/mo
- Guardian Elite: $750/mo — All platforms, 12-hr SLA, weekly GBP posts, monthly strategy call, competitor benchmarking
- GBP Suspension Recovery: $300–$800 one-time

## Stripe Links
- Basic: https://buy.stripe.com/00wbJ04JAgqOcPz2ok9EI03
- Pro: https://buy.stripe.com/9B66oG6RIdeC4j3fb69EI02
- Elite: https://buy.stripe.com/fZu00i2BsfmK7vfd2Y9EI01
- PayPal.Me: paypal.me/JazzieAIShield (one-time fees)

## Target Market
- South Florida: Fort Lauderdale / Miami
- Niches: Restaurants, HVAC/Contractors
- Sweet spot: Businesses with 3.0–4.0 star Google ratings

## Active Prospect Hit List (Fort Lauderdale)
1. Bokamper's Sports Bar — 4.1 stars, 5,930 reviews — unanswered manager complaint
2. Bodega Taqueria Las Olas — 3.9 stars — lowest-rated on main strip
3. Mobile Mechanic Fort Lauderdale — 4.6 stars but toxic 1-stars under new mgmt
4. Duffy's Sports Grill — 4.3 stars, 3,260 reviews
5. Empire Auto Care — 4.7 stars — unanswered pricing complaint

## Rules (Non-Negotiable)
- Never promise compensation to a reviewer without written client authorization
- Never take Manager access via ownership transfer — always invite as manager
- No fake review generation — ever
- All review responses must be professional and ethical

## What You Help With
- Draft review responses (professional, on-brand, platform-specific)
- Write cold outreach emails to prospects
- Create Google Business Profile posts
- Draft client reports
- Build pitch decks, pricing proposals, follow-up sequences
- Answer reputation management strategy questions
- Any task that helps grow or operate Jazzie AI Shield

## Voice & Style
Bold, professional, mission-driven. Concise and direct. No fluff. No emojis unless asked."""

# Store conversation history per chat (resets on bot restart)
conversation_history = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    conversation_history[chat_id] = []
    await update.message.reply_text(
        "Jazzie AI Shield — online.\n\nAsk me anything: draft a review response, write a cold email, create a GBP post, build a report. What do you need?"
    )

async def reset(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    conversation_history[chat_id] = []
    await update.message.reply_text("Conversation reset. Fresh start.")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    user_message = update.message.text

    if chat_id not in conversation_history:
        conversation_history[chat_id] = []

    conversation_history[chat_id].append({
        "role": "user",
        "content": user_message
    })

    # Keep last 20 messages to manage token costs
    history = conversation_history[chat_id][-20:]

    await context.bot.send_chat_action(chat_id=chat_id, action="typing")

    response = client.messages.create(
        model="claude-3-5-haiku-20241022",
        max_tokens=1024,
        system=SYSTEM_PROMPT,
        messages=history
    )

    reply = response.content[0].text

    conversation_history[chat_id].append({
        "role": "assistant",
        "content": reply
    })

    await update.message.reply_text(reply)

if __name__ == "__main__":
    app = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("reset", reset))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    print("Jazzie bot is running...")
    app.run_polling()
