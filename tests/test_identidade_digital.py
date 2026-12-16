import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from identidade_digital.core import (  # noqa: E402
    ErroIdentidade, analisar, distancia_cor, gerar_grafico,
    mascarar_segredos, similaridade, validar_entrada)
from identidade_digital.demo import ENTRADA_DEMO, executar_demo  # noqa: E402
from identidade_digital.server import criar_servidor  # noqa: E402
from identidade_digital.web import pagina_html  # noqa: E402

CANONICO = {"nome": "Luna Prado", "handle": "lunaprado",
            "bio": "designer editorial ilustradora",
            "avatar": "v3", "cor": "#7c4dff"}


def canal(**extra):
    base = {"canal": "teste", **CANONICO, "link": "https://exemplo.invalid"}
    base.update(extra)
    return base


class TestNucleo(unittest.TestCase):
    def test_similaridade_ignora_acento_e_caixa(self):
        self.assertEqual(similaridade("São Paulo", "sao paulo"), 1.0)
        self.assertLess(similaridade("Luna Prado", "Rui Tavares"), 0.4)

    def test_distancia_cor(self):
        self.assertEqual(distancia_cor("#7c4dff", "#7c4dff"), 0.0)
        self.assertGreater(distancia_cor("#000000", "#ffffff"), 0.99)
        self.assertIsNone(distancia_cor("roxo", "#ffffff"))

    def test_canal_identico_tira_cem(self):
        r = analisar(validar_entrada(
            {"canonico": CANONICO, "canais": [canal()]}))
        self.assertEqual(r["canais"][0]["nota"], 100)
        self.assertEqual(r["nivel"], "Consistente")
        self.assertEqual(r["canais"][0]["problemas"], [])

    def test_canal_divergente_acumula_problemas(self):
        r = analisar(validar_entrada({"canonico": CANONICO, "canais": [
            canal(nome="Outra Pessoa", handle="outro.handle",
                  bio="receitas de bolo", avatar="velho", cor="#00bfa5",
                  link="http://exemplo.invalid")]}))
        problemas = " ".join(r["canais"][0]["problemas"])
        for trecho in ("nome diverge", "handle", "palavras-chave",
                       "avatar diferente", "cor", "https"):
            self.assertIn(trecho, problemas)
        self.assertEqual(r["nivel"], "Fragmentada")

    def test_segredos_mascarados(self):
        self.assertEqual(mascarar_segredos("token=abc123"), "token=••••")
        entrada = validar_entrada({"canonico": CANONICO, "canais": [
            canal(bio="designer senha: hunter2")]})
        self.assertNotIn("hunter2", entrada["canais"][0]["bio"])

    def test_validacao(self):
        with self.assertRaises(ErroIdentidade):
            validar_entrada({"canais": [canal()]})
        with self.assertRaises(ErroIdentidade):
            validar_entrada({"canonico": CANONICO, "canais": []})
        with self.assertRaises(ErroIdentidade):
            validar_entrada("não é objeto")


class TestDemoGraficoPagina(unittest.TestCase):
    def test_demo_deterministica_e_sem_segredo(self):
        a, b = executar_demo(), executar_demo()
        self.assertEqual(a, b)
        self.assertEqual(a["total_canais"], len(ENTRADA_DEMO["canais"]))
        self.assertNotIn("exemplo-secreto-289", json.dumps(a))

    def test_grafico_deterministico(self):
        svg = gerar_grafico(executar_demo())
        self.assertEqual(svg, gerar_grafico(executar_demo()))
        self.assertTrue(svg.startswith("<svg"))

    def test_pagina_roxa_com_cartao(self):
        html = pagina_html(executar_demo())
        self.assertIn("Identidade Digital", html)
        self.assertIn("#b79cff", html)
        self.assertIn("cartao-id", html)


class TestServidor(unittest.TestCase):
    def test_health_demo_post_e_pagina(self):
        servidor = criar_servidor(0)
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        base = f"http://127.0.0.1:{porta}"
        try:
            with urllib.request.urlopen(base + "/api/health") as resp:
                health = json.load(resp)
            self.assertEqual(health["agente"], "ara289")
            self.assertEqual(health["porta"], 2890)
            with urllib.request.urlopen(base + "/api/demo") as resp:
                self.assertTrue(json.load(resp)["ok"])
            pedido = urllib.request.Request(
                base + "/api/conferir", method="POST",
                data=json.dumps({"canonico": CANONICO,
                                 "canais": [canal()]}).encode(),
                headers={"content-type": "application/json"})
            with urllib.request.urlopen(pedido) as resp:
                corpo = json.load(resp)
            self.assertEqual(corpo["resultado"]["consistencia"], 100)
            with urllib.request.urlopen(base + "/") as resp:
                self.assertIn("ARA 289", resp.read().decode())
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/nada")
            self.assertEqual(ctx.exception.code, 404)
        finally:
            servidor.shutdown()
            servidor.server_close()


if __name__ == "__main__":
    unittest.main()
