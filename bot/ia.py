from typing import Literal, Optional

from openai import AsyncOpenAI
from pydantic import BaseModel, Field

from .config import OPENAI_API_KEY, OPENAI_MODEL, SALARIO, PORCENTAGEM_GUARDAR
from .utils import ciclo_atual
from .database import (
    total_gastos_ciclo,
    total_entradas_ciclo,
    total_mes,
    gastos_mes_anterior,
    gastos_por_categoria,
    ultimos_lancamentos,
)

client = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

CATEGORIAS = [
    "alimentacao", "mercado", "transporte", "moradia", "contas", "saude",
    "educacao", "lazer", "compras", "assinaturas", "salario", "freela", "outros",
]


class Interpretacao(BaseModel):
    acao: Literal["gasto", "entrada", "pergunta", "outro"] = Field(
        description="gasto = registrar despesa; entrada = registrar dinheiro recebido; "
                    "pergunta = dúvida sobre as finanças; outro = qualquer outra coisa"
    )
    valor: Optional[float] = Field(description="Valor em reais, se for gasto ou entrada")
    categoria: Optional[str] = Field(description="Uma das categorias da lista, se for gasto ou entrada")
    descricao: Optional[str] = Field(description="Descrição curta do lançamento (ex: 'ifood', 'uber')")


def montar_contexto():
    inicio, fim = ciclo_atual()
    guardar = SALARIO * PORCENTAGEM_GUARDAR / 100
    limite = SALARIO - guardar

    linhas = [
        f"Salário mensal: R$ {SALARIO:.2f}",
        f"Meta de guardar: {PORCENTAGEM_GUARDAR:.0f}% (R$ {guardar:.2f}) -> limite de gastos: R$ {limite:.2f}",
        f"Ciclo atual do cartão: {inicio} a {fim}",
        f"Total gasto no ciclo: R$ {total_gastos_ciclo():.2f}",
        f"Total de entradas no ciclo: R$ {total_entradas_ciclo():.2f}",
        f"Total gasto no mês atual: R$ {total_mes():.2f}",
        f"Total gasto no mês anterior: R$ {gastos_mes_anterior():.2f}",
        "",
        "Gastos do ciclo por categoria (categoria | total | qtd):",
    ]
    for cat, total, qtd in gastos_por_categoria(inicio, fim):
        linhas.append(f"- {cat} | R$ {total:.2f} | {qtd}")

    linhas += ["", "Últimos lançamentos (tipo | valor | categoria | data):"]
    for tipo, valor, cat, data in ultimos_lancamentos():
        linhas.append(f"- {tipo} | R$ {valor:.2f} | {cat} | {data}")

    return "\n".join(linhas)


async def interpretar_mensagem(texto: str) -> Interpretacao:
    resposta = await client.responses.parse(
        model=OPENAI_MODEL,
        instructions=(
            "Você interpreta mensagens de um bot pessoal de finanças em português do Brasil. "
            "Classifique a mensagem e extraia valor e categoria quando houver. "
            "Aceite valores como '35', '35,90', 'R$ 1.200', '50 conto', 'cem reais'. "
            f"Use sempre uma destas categorias: {', '.join(CATEGORIAS)}. "
            "Perguntas como 'quanto gastei com comida?' são acao='pergunta'."
        ),
        input=texto,
        text_format=Interpretacao,
    )
    return resposta.output_parsed


async def responder_pergunta(pergunta: str) -> str:
    resposta = await client.responses.create(
        model=OPENAI_MODEL,
        instructions=(
            "Você é a assistente financeira de um bot pessoal no Telegram. "
            "Responda em português do Brasil, de forma curta e direta (até 6 linhas), "
            "usando SOMENTE os dados abaixo. Se os dados não bastarem, diga isso. "
            "Não use markdown com asteriscos; emojis com moderação são bem-vindos.\n\n"
            f"DADOS:\n{montar_contexto()}"
        ),
        input=pergunta,
    )
    return resposta.output_text


async def analisar_financas() -> str:
    resposta = await client.responses.create(
        model=OPENAI_MODEL,
        instructions=(
            "Você é a assistente financeira de um bot pessoal no Telegram. "
            "Escreva em português do Brasil, sem markdown com asteriscos, até 15 linhas."
        ),
        input=(
            "Faça uma análise do meu ciclo atual com base nestes dados: "
            "1) como estou em relação ao limite, 2) onde estou gastando mais, "
            "3) comparação com o mês anterior, 4) três dicas práticas para economizar.\n\n"
            f"DADOS:\n{montar_contexto()}"
        ),
    )
    return resposta.output_text
