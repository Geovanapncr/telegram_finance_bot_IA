import logging

from telegram.ext import ApplicationBuilder, MessageHandler, CommandHandler, filters

# Agendador de tarefa sincronizado ao telegram
from apscheduler.schedulers.asyncio import AsyncIOScheduler

# funções do bot do arquivo handler
from .handlers import listar, apagar, mensagem, relatorio, analise, start

# configurações de token
from .config import TOKEN, USER_ID, IA_ATIVA, OPENAI_MODEL

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logging.getLogger("httpx").setLevel(logging.WARNING)


def main():
    # builder pattern
    app = ApplicationBuilder().token(TOKEN).build()

    # só responde a você (evita que outras pessoas usem o bot e gastem seus créditos da OpenAI)
    so_eu = filters.User(user_id=USER_ID)

    # texto E NÃO comando
    app.add_handler(MessageHandler(so_eu & filters.TEXT & ~filters.COMMAND, mensagem))

    # execução de comandos
    app.add_handler(CommandHandler(["start", "ajuda"], start, filters=so_eu))
    app.add_handler(CommandHandler("relatorio", relatorio, filters=so_eu))
    app.add_handler(CommandHandler("listar", listar, filters=so_eu))
    app.add_handler(CommandHandler("apagar", apagar, filters=so_eu))
    app.add_handler(CommandHandler("analise", analise, filters=so_eu))

    # scheduler
    scheduler = AsyncIOScheduler()

    async def start_scheduler(app):
        # remove qualquer webhook antigo (evita conflito)
        await app.bot.delete_webhook(drop_pending_updates=True)
        scheduler.start()

    # executa após iniciar
    app.post_init = start_scheduler

    print(f"Bot rodando... IA: {'ativa (' + OPENAI_MODEL + ')' if IA_ATIVA else 'desativada'}")

    # polling mais seguro
    app.run_polling(
        drop_pending_updates=True
    )


if __name__ == "__main__":
    main()
