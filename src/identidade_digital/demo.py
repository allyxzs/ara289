"""Demonstração determinística offline — canais fictícios fixos."""
from .core import analisar, validar_entrada

ENTRADA_DEMO = {
    "canonico": {
        "nome": "Luna Prado",
        "handle": "lunaprado.design",
        "bio": "designer editorial e ilustradora em São Paulo",
        "avatar": "avatar-luna-v3",
        "cor": "#7c4dff",
    },
    "canais": [
        {"canal": "rede social (fictícia)", "nome": "Luna Prado",
         "handle": "lunaprado.design",
         "bio": "designer editorial · ilustradora · São Paulo",
         "avatar": "avatar-luna-v3", "cor": "#7c4dff",
         "link": "https://exemplo.invalid/luna"},
        {"canal": "portfólio (fictício)", "nome": "Luna Prado",
         "handle": "lunaprado",
         "bio": "portfólio de design editorial e ilustração",
         "avatar": "avatar-luna-v3", "cor": "#8a5cff",
         "link": "https://exemplo.invalid/portfolio"},
        {"canal": "newsletter (fictícia)", "nome": "Luna P. — bastidores",
         "handle": "bastidoresdaluna",
         "bio": "cartas semanais sobre processo criativo. token=exemplo-secreto-289",
         "avatar": "avatar-antigo", "cor": "#00bfa5",
         "link": "http://exemplo.invalid/news"},
        {"canal": "comunidade (fictícia)", "nome": "Luna Prado",
         "handle": "lunaprado.design",
         "bio": "designer editorial e ilustradora",
         "avatar": "avatar-luna-v3", "cor": "#7c4dff",
         "link": "https://exemplo.invalid/comunidade"},
    ],
}


def executar_demo():
    return analisar(validar_entrada(ENTRADA_DEMO))
