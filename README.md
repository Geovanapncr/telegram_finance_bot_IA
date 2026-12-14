# Telegram Finance Bot

Bot pessoal de controle financeiro desenvolvido em Python usando Telegram API, agora com IA (API da OpenAI / ChatGPT).

## Funções
- registrar gastos
- registrar entradas
- relatório mensal
- cálculo de ciclo de cartão
- alertas de saldo
- **IA:** registrar lançamentos escrevendo normalmente ("gastei 35,90 no ifood", "recebi 500 de freela")
- **IA:** perguntas livres sobre as finanças ("quanto gastei com transporte esse ciclo?")
- **IA:** `/analise` — análise do ciclo com comparação ao mês anterior e dicas

## Comandos
| Comando | O que faz |
|---|---|
| `/start` ou `/ajuda` | mostra exemplos e comandos |
| `/relatorio` | resumo do mês |
| `/listar` | lista os gastos com ID |
| `/apagar ID` | apaga um gasto |
| `/analise` | análise do ciclo feita pela IA |

## Como rodar
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # e preencha os valores
python -m bot.main
```

### Configurando a IA
1. Crie uma chave em https://platform.openai.com/api-keys (a API é cobrada por uso, separada da assinatura do ChatGPT).
2. Coloque em `OPENAI_API_KEY` no `.env`.
3. Opcional: troque o modelo em `OPENAI_MODEL` (padrão: `gpt-6-luna`, o mais barato).

Sem a chave, o bot continua funcionando no formato antigo (`35 mercado`). Se a API falhar, ele também cai para esse formato.

O bot só responde ao `USER_ID` configurado, para ninguém mais gastar seus créditos.

## Estrutura
```
bot/
├── main.py       # inicia o bot e registra os comandos
├── handlers.py   # respostas às mensagens e comandos
├── ia.py         # integração com a OpenAI
├── database.py   # SQLite (gastos e entradas)
├── reports.py    # relatório mensal
├── alerts.py     # alertas de limite
├── utils.py      # ciclo do cartão (dia de vencimento)
└── config.py     # lê as variáveis do .env
```

> O `.env` (tokens) e o `financeiro.db` (seus gastos) ficam fora do Git pelo `.gitignore`.

## Tecnologias
- Python
- SQLite
- python-telegram-bot
- APScheduler
- OpenAI API (Responses API + Structured Outputs)

## Autor
Geovana Panciera
