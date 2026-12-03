
import os
import random
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, ContextTypes
)

TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))

cards = {}
called = set()
winner = None


def new_card():
    columns = [
        random.sample(range(1, 16), 5),
        random.sample(range(16, 31), 5),
        random.sample(range(31, 46), 5),
        random.sample(range(46, 61), 5),
        random.sample(range(61, 76), 5)
    ]

    card = []
    for row in range(5):
        card.append([
            (letter, columns[col][row])
            for col, letter in enumerate("BINGO")
        ])

    card[2][2] = None
    return card


def has_bingo(card):
    def marked(cell):
        return cell is None or cell in called

    lines = card + [
        [card[r][c] for r in range(5)]
        for c in range(5)
    ]

    lines += [
        [card[i][i] for i in range(5)],
        [card[i][4-i] for i in range(5)]
    ]

    return any(all(marked(x) for x in line) for line in lines)


def show_card(card):
    lines = [" B    I    N    G    O"]
    for row in card:
        values = [
            "FREE" if x is None else str(x[1])
            for x in row
        ]
        lines.append(" ".join(f"{x:>4}" for x in values))
    return "<pre>" + "\n".join(lines) + "</pre>"


def is_admin(update):
    return update.effective_user.id == ADMIN_ID


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎱 Welcome to Bing Habi Hindu Bingo!\n\n"
        "/join - Join the game\n"
        "/card - View your Cartella\n"
        "/status - See called numbers\n"
        "/bingo - Check your Bingo"
    )


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if user.id not in cards:
        cards[user.id] = new_card()

    await update.message.reply_text(
        "🎉 Your Cartella is ready!\n" + 
        show_card(cards[user.id]),
        parse_mode="HTML"
    )


async def card(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in cards:
        await update.message.reply_text("Use /join first!")
        return

    await update.message.reply_text(
        show_card(cards[user_id]),
        parse_mode="HTML"
    )


async def draw(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global winner

    if not is_admin(update):
        await update.message.reply_text("Only the Admin can draw numbers.")
        return

    if winner:
        await update.message.reply_text("Game is finished. Use /newgame.")
        return

    remaining = [
        (letter, number)
        for letter, low, high in [
            ("B", 1, 15), ("I", 16, 30),
            ("N", 31, 45), ("G", 46, 60),
            ("O", 61, 75)
        ]
        for number in range(low, high + 1)
        if (letter, number) not in called
    ]

    if not remaining:
        await update.message.reply_text("All numbers have been called!")
        return

    number = random.choice(remaining)
    called.add(number)

    await update.message.reply_text(
        f"🎱 Number called: {number[0]}-{number[1]}"
    )

    for user_id, user_card in cards.items():
        if has_bingo(user_card):
            winner = user_id
            await update.message.reply_text(
                f"🏆 BINGO WINNER!\nPlayer ID: {user_id}"
            )
            break


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    numbers = sorted(called)
    result = ", ".join(f"{x[0]}-{x[1]}" for x in numbers)
    await update.message.reply_text(
        "🎱 Called numbers:\n" + (result or "No numbers called yet.")
    )


async def bingo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if user_id not in cards:
        await update.message.reply_text("Use /join first!")
        return

    if has_bingo(cards[user_id]):
        await update.message.reply_text("🏆 Bingo! You have a winning line!")
    else:
        await update.message.reply_text("Not yet! Keep playing 🎱")


async def newgame(update: Update, context: ContextTypes.DEFAULT_TYPE):
    global called, winner, cards

    if not is_admin(update):
        await update.message.reply_text("Admin only.")
        return

    called = set()
    winner = None
    cards = {}

    await update.message.reply_text(
        "🎉 New Bingo game started! Use /join to get a Cartella."
    )


def main():
    if not TOKEN or ADMIN_ID == 0:
        raise ValueError("BOT_TOKEN and ADMIN_ID must be configured.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("card", card))
    app.add_handler(CommandHandler("draw", draw))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("bingo", bingo))
    app.add_handler(CommandHandler("newgame", newgame))

    print("Bing Habi Hindu Bingo is running!")
    app.run_polling()


if __name__ == "__main__":
    main()
  
