"""Núcleo do ARA 289 · Identidade Digital.

Compara a presença em vários canais (nome, handle, bio, avatar, cor)
com uma identidade canônica e mede a consistência — tudo local,
determinístico e com segredos mascarados.
"""
import difflib
import math
import re
import unicodedata


class ErroIdentidade(ValueError):
    pass


_STOP = {"de", "da", "do", "e", "em", "para", "com", "a", "o", "as", "os",
         "um", "uma", "no", "na", "que", "por", "ao", "seu", "sua"}


def mascarar_segredos(texto):
    texto = re.sub(
        r"\b(token|senha|password|api[_-]?key|secret|segredo)\s*[:=]\s*\S+",
        r"\1=••••", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\bBearer\s+[A-Za-z0-9._-]+", "Bearer ••••", texto,
                   flags=re.IGNORECASE)
    texto = re.sub(r"\b[A-Za-z0-9_-]{32,}\b", "••••", texto)
    return texto


def _normalizar(texto):
    sem_acento = unicodedata.normalize("NFD", texto.lower())
    sem_acento = "".join(c for c in sem_acento
                         if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", sem_acento).split()


def similaridade(a, b):
    """0..1 combinando razão de sequência e palavras em comum."""
    ta, tb = _normalizar(a), _normalizar(b)
    if not ta or not tb:
        return 0.0
    seq = difflib.SequenceMatcher(None, " ".join(ta), " ".join(tb)).ratio()
    jaccard = len(set(ta) & set(tb)) / len(set(ta) | set(tb))
    return round(0.6 * seq + 0.4 * jaccard, 4)


def palavras_chave(bio):
    return {p for p in _normalizar(bio) if p not in _STOP and len(p) > 2}


def _cor_rgb(cor):
    m = re.fullmatch(r"#([0-9a-fA-F]{6})", cor or "")
    if not m:
        return None
    h = m.group(1)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def distancia_cor(a, b):
    """0 (igual) .. 1 (oposta); None se alguma cor for inválida."""
    ca, cb = _cor_rgb(a), _cor_rgb(b)
    if ca is None or cb is None:
        return None
    dist = math.sqrt(sum((x - y) ** 2 for x, y in zip(ca, cb)))
    return round(dist / math.sqrt(3 * 255 ** 2), 4)


def _texto(dados, campo, onde, obrigatorio=True):
    valor = dados.get(campo, "")
    if not isinstance(valor, str) or (obrigatorio and not valor.strip()):
        raise ErroIdentidade(f"{onde}.{campo} (texto) é obrigatório")
    return mascarar_segredos(valor.strip())


def _perfil(dados, onde):
    if not isinstance(dados, dict):
        raise ErroIdentidade(f"{onde} precisa ser um objeto JSON")
    return {
        "nome": _texto(dados, "nome", onde),
        "handle": _texto(dados, "handle", onde).lstrip("@"),
        "bio": _texto(dados, "bio", onde, obrigatorio=False),
        "avatar": _texto(dados, "avatar", onde, obrigatorio=False),
        "cor": _texto(dados, "cor", onde, obrigatorio=False),
    }


def validar_entrada(dados):
    if not isinstance(dados, dict):
        raise ErroIdentidade("entrada precisa ser um objeto JSON")
    if "canonico" not in dados:
        raise ErroIdentidade("campo 'canonico' é obrigatório")
    canonico = _perfil(dados["canonico"], "canonico")
    canais_brutos = dados.get("canais")
    if not isinstance(canais_brutos, list) or not canais_brutos:
        raise ErroIdentidade("campo 'canais' precisa ser uma lista não vazia")
    canais = []
    for i, bruto in enumerate(canais_brutos):
        perfil = _perfil(bruto, f"canais[{i}]")
        perfil["canal"] = _texto(bruto, "canal", f"canais[{i}]")
        perfil["link"] = mascarar_segredos(str(bruto.get("link", "")).strip())
        canais.append(perfil)
    return {"canonico": canonico, "canais": canais}


def _pontuar_canal(canonico, canal):
    problemas = []
    sim_nome = similaridade(canonico["nome"], canal["nome"])
    sim_handle = similaridade(canonico["handle"], canal["handle"])
    chaves_canon = palavras_chave(canonico["bio"])
    chaves_canal = palavras_chave(canal["bio"])
    cobertura_bio = (len(chaves_canon & chaves_canal) / len(chaves_canon)
                     if chaves_canon else 1.0)
    mesmo_avatar = bool(canonico["avatar"]) and canonico["avatar"] == canal["avatar"]
    dist_cor = distancia_cor(canonico["cor"], canal["cor"])

    pontos = (30 * sim_nome + 30 * sim_handle + 20 * cobertura_bio
              + (10 if mesmo_avatar else 0)
              + (10 * (1 - dist_cor) if dist_cor is not None else 0))
    nota = round(pontos)

    if sim_nome < 0.8:
        problemas.append(
            f"nome diverge do canônico ('{canal['nome']}' × '{canonico['nome']}')")
    if sim_handle < 0.8:
        problemas.append(
            f"handle '@{canal['handle']}' difere de '@{canonico['handle']}'")
    faltando = sorted(chaves_canon - chaves_canal)
    if cobertura_bio < 0.5 and faltando:
        problemas.append("bio sem palavras-chave: " + ", ".join(faltando[:4]))
    if not mesmo_avatar:
        problemas.append("avatar diferente do canônico")
    if dist_cor is None:
        problemas.append("cor de marca ausente ou inválida (use #rrggbb)")
    elif dist_cor > 0.35:
        problemas.append(f"cor {canal['cor']} longe da marca {canonico['cor']}")
    if canal["link"].startswith("http://"):
        problemas.append("link em http:// — prefira https://")
    if "••••" in canal["bio"] or "••••" in canal["link"]:
        problemas.append("havia um segredo na bio/link e ele foi mascarado")

    return {
        "canal": canal["canal"],
        "nome": canal["nome"],
        "handle": canal["handle"],
        "nota": nota,
        "similaridade_nome": sim_nome,
        "similaridade_handle": sim_handle,
        "cobertura_bio": round(cobertura_bio, 4),
        "mesmo_avatar": mesmo_avatar,
        "problemas": problemas,
    }


def analisar(entrada):
    canonico = entrada["canonico"]
    canais = [_pontuar_canal(canonico, c) for c in entrada["canais"]]
    consistencia = round(sum(c["nota"] for c in canais) / len(canais))
    if consistencia >= 85:
        nivel = "Consistente"
    elif consistencia >= 65:
        nivel = "Quase lá"
    else:
        nivel = "Fragmentada"

    sugestoes = []
    fracos = [c for c in canais if c["nota"] < 70]
    if fracos:
        sugestoes.append(
            "Comece pelos canais mais fracos: "
            + ", ".join(f"{c['canal']} ({c['nota']})" for c in fracos) + ".")
    if any(not c["mesmo_avatar"] for c in canais):
        sugestoes.append("Use o mesmo avatar em todos os canais — é o "
                         "sinal visual mais rápido de reconhecimento.")
    if any(c["similaridade_handle"] < 0.8 for c in canais):
        sugestoes.append("Padronize o handle; se estiver ocupado num canal, "
                         "use um sufixo único e repetido nos demais.")
    if any(c["cobertura_bio"] < 0.5 for c in canais):
        sugestoes.append("Repita as palavras-chave da bio canônica em cada "
                         "canal, adaptando o tom sem trocar os termos.")
    if not sugestoes:
        sugestoes.append("Presença consistente: revise a cada troca de "
                         "foto, nome ou área de atuação.")

    return {
        "canonico": canonico,
        "total_canais": len(canais),
        "consistencia": consistencia,
        "nivel": nivel,
        "canais": canais,
        "sugestoes": sugestoes,
    }


def formatar(resultado):
    c = resultado["canonico"]
    linhas = [
        f"ARA 289 · Identidade Digital — {c['nome']} (@{c['handle']})",
        f"Consistência: {resultado['consistencia']}/100 · {resultado['nivel']} "
        f"· {resultado['total_canais']} canal(is)",
        "Canais:",
    ]
    for canal in resultado["canais"]:
        linhas.append(f"  - {canal['canal']}: {canal['nota']}/100 "
                      f"(@{canal['handle']})")
        for problema in canal["problemas"]:
            linhas.append(f"      ⚠ {problema}")
    linhas.append("Sugestões:")
    linhas.extend(f"  • {s}" for s in resultado["sugestoes"])
    return "\n".join(linhas)


def gerar_grafico(resultado):
    canais = resultado["canais"]
    altura = 120 + len(canais) * 56
    x0, x_max = 210, 640
    barras = []
    for i, canal in enumerate(canais):
        y = 92 + i * 56
        largura = max(4.0, (x_max - x0) * canal["nota"] / 100)
        nome = (canal["canal"].replace("&", "&amp;")
                .replace("<", "&lt;").replace(">", "&gt;"))
        barras.append(
            f'<text x="24" y="{y + 20}" fill="#e6def7" font-size="16">{nome}</text>\n'
            f'<rect x="{x0}" y="{y}" width="{x_max - x0}" height="26" rx="13" fill="#2a2140"/>\n'
            f'<rect x="{x0}" y="{y}" width="{largura:.1f}" height="26" rx="13" fill="url(#roxo)"/>\n'
            f'<text x="{x0 + largura + 12:.1f}" y="{y + 20}" fill="#b79cff" '
            f'font-size="16" font-weight="bold">{canal["nota"]}</text>')
    c = resultado["canonico"]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="760" height="{altura}" viewBox="0 0 760 {altura}" font-family="DejaVu Sans, sans-serif">
<defs><linearGradient id="roxo" x1="0" x2="1"><stop offset="0" stop-color="#6d3bd1"/><stop offset="1" stop-color="#b79cff"/></linearGradient></defs>
<rect width="760" height="{altura}" rx="18" fill="#171126"/>
<text x="24" y="40" fill="#b79cff" font-size="22" font-weight="bold">ARA 289 · consistência por canal</text>
<text x="24" y="64" fill="#9d8fc4" font-size="14">{c["nome"]} (@{c["handle"]}) · consistência {resultado["consistencia"]}/100 · {resultado["nivel"]}</text>
{chr(10).join(barras)}
</svg>
'''
