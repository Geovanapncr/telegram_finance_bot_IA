import logging
import re

from telegram import Update
from telegram.ext import ContextTypes

from .database import add_gasto, add_entrada, listar_gastos, apagar_gasto
from .alerts import verificar_alerta
from .reports import gerar_relatorio
from .config import IA_ATIVA

if IA_ATIVA:
    from . import ia

log = logging.getLogger(__name__)


# ---------------- REGISTRO (usado com e sem IA) ----------------
def registrar(tipo, valor, categoria, descricao=None):
    if tipo == "entrada":
        add_entrada(valor, categoria)
        return f"💰 Entrada registrada: R$ {valor:.2f} em {categoria}"

    add_gasto(valor, categoria)
    resposta = f"✅ Gasto registrado: R$ {valor:.2f} em {categoria}"
    if descricao:
        resposta += f" ({descricao})"

    alerta = verificar_alerta()
    if alerta:
        resposta += f"\n{alerta}"
    return resposta


def interpretar_regex(texto):
    # modo antigo: "35 mercado" ou "35,90 uber"
    match = re.search(r"(\d+(?:[.,]\d+)?)\s*(\w+)", texto.lower())
    if not match:
        return None
    return float(match.group(1).replace(",", ".")), match.group(2)


# ---------------- MENSAGENS DE TEXTO ----------------
async def mensagem(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = update.message.text

    if IA_ATIVA:
        try:
            await update.message.chat.send_action("typing")
            r = await ia.interpretar_mensagem(texto)

            if r.acao in ("gasto", "entrada") and r.valor:
                await update.message.reply_text(
                    registrar(r.acao, r.valor, r.categoria or "outros", r.descricao)
                )
                return

            if r.acao == "pergunta":
                await update.message.reply_text(await ia.responder_pergunta(texto))
                return

            await update.message.reply_text(
                "Não entendi 🤔 Tente algo como \"gastei 35 no mercado\", "
                "\"recebi 500 de freela\" ou \"quanto gastei com comida?\""
            )
            return
        except Exception:
            log.exception("Falha na IA, usando modo sem IA")

    # sem IA (ou se a API falhar): formato "valor categoria"
    resultado = interpretar_regex(texto)
    if resultado:
        valor, categoria = resultado
        await update.message.reply_text(registrar("gasto", valor, categoria))


# ---------------- COMANDOS ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = (
        "Oi! Eu registro seus gastos e entradas 💸\n\n"
        "Exemplos:\n"
        "• gastei 35,90 no ifood\n"
        "• uber 18\n"
        "• recebi 1200 de salário\n"
    )
    if IA_ATIVA:
        texto += "• quanto gastei com transporte esse mês?\n"
    texto += (
        "\nComandos:\n"
        "/relatorio – resumo do mês\n"
        "/listar – lista os gastos\n"
        "/apagar ID – apaga um gasto\n"
    )
    if IA_ATIVA:
        texto += "/analise – análise do ciclo com dicas (IA)\n"
    await update.message.reply_text(texto)


async def relatorio(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(gerar_relatorio())


async def analise(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not IA_ATIVA:
        await update.message.reply_text("A IA não está configurada. Adicione OPENAI_API_KEY no .env.")
        return
    try:
        await update.message.chat.send_action("typing")
        await update.message.reply_text(await ia.analisar_financas())
    except Exception:
        log.exception("Falha ao gerar análise")
        await update.message.reply_text("Não consegui falar com a IA agora. Tente de novo daqui a pouco.")


async def listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    gastos = listar_gastos()

    if not gastos:
        await update.message.reply_text("Nenhum gasto cadastrado.")
        return

    texto = "Seus gastos:\n\n"
    for g in gastos:
        texto += f"ID {g[0]} | R$ {g[1]:.2f} | {g[2]} | {g[3]}\n"

    texto += "\nPara apagar: /apagar ID"

    await update.message.reply_text(texto)


async def apagar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Use: /apagar ID")
        return

    try:
        gasto_id = int(context.args[0])
        apagar_gasto(gasto_id)
        await update.message.reply_text("Gasto apagado com sucesso.")
    except ValueError:
        await update.message.reply_text("ID inválido.")
