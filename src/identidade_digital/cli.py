"""CLI do ARA 289 · Identidade Digital."""
import json
import sys

from .core import (ErroIdentidade, analisar, formatar, gerar_grafico,
                   validar_entrada)
from .demo import executar_demo
from .server import PORTA_PADRAO, VERSAO, servir

AJUDA = f"""ARA 289 · Identidade Digital — nomes, avatares e presença consistente

Uso:
  ara289 demo                       demonstração determinística offline
  ara289 conferir <arquivo.json>    compara canais com a identidade canônica
  ara289 grafico <saida.svg>        grava o SVG (consistência por canal)
  ara289 serve [--porta N]          sobe a UI em 127.0.0.1:{PORTA_PADRAO}
  ara289 --version                  versão
  ara289 ajuda                      esta ajuda

Local e privado: nada sai da sua máquina; segredos são mascarados."""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    comando = argv[0] if argv else "ajuda"
    resto = argv[1:]
    try:
        if comando in ("ajuda", "--help", "-h"):
            print(AJUDA)
            return 0
        if comando in ("--version", "-v"):
            print(f"ara289 {VERSAO}")
            return 0
        if comando == "demo":
            print(formatar(executar_demo()))
            return 0
        if comando == "conferir":
            if not resto:
                raise ErroIdentidade("uso: ara289 conferir <arquivo.json>")
            try:
                with open(resto[0], encoding="utf-8") as arquivo:
                    dados = json.load(arquivo)
            except (OSError, ValueError):
                raise ErroIdentidade(
                    f"não consegui ler JSON válido de {resto[0]}")
            print(formatar(analisar(validar_entrada(dados))))
            return 0
        if comando == "grafico":
            if not resto:
                raise ErroIdentidade("uso: ara289 grafico <saida.svg>")
            with open(resto[0], "w", encoding="utf-8", newline="\n") as saida:
                saida.write(gerar_grafico(executar_demo()))
            return 0
        if comando == "serve":
            porta = PORTA_PADRAO
            if "--porta" in resto:
                indice = resto.index("--porta")
                try:
                    porta = int(resto[indice + 1])
                except (IndexError, ValueError):
                    raise ErroIdentidade("--porta precisa de um número")
                if not 1 <= porta <= 65535:
                    raise ErroIdentidade("--porta entre 1 e 65535")
            servir(porta)
            return 0
        print(f"comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
        return 2
    except ErroIdentidade as erro:
        print(f"erro: {erro}", file=sys.stderr)
        return 1
