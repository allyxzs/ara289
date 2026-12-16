# ARA 289 · Identidade Digital

![Demonstração do ARA 289](assets/demo.gif)

<p align="center"><img src="assets/logo.svg" width="120" alt="Logo do ARA 289: cartão de identidade roxo de vidro"></p>

> **Nomes, avatares e presença consistente** — quem te encontra num
> canal reconhece você nos outros?

O ARA 289 compara a sua presença em vários canais com uma **identidade
canônica** (o cartão de referência: nome, handle, bio, avatar e cor de
marca) e mede a consistência de cada canal, **100% local e privado** —
nenhum perfil real é consultado; você informa os dados e tudo é
analisado na sua máquina.

## O que ele faz

- **Nota por canal (0–100)** — nome (30) e handle (30) por similaridade
  de texto sem acento/caixa, cobertura das palavras-chave da bio (20),
  mesmo avatar (10) e proximidade da cor de marca (10).
- **Consistência geral** — média dos canais, com nível *Consistente*
  (≥85), *Quase lá* (≥65) ou *Fragmentada*.
- **Problemas nomeados** — nome divergente, handle diferente, bio sem
  as palavras-chave, avatar trocado, cor longe da marca, link em
  `http://` e segredo encontrado (e mascarado) na bio/link.
- **Sugestões práticas** — por onde começar, padronização de handle e
  avatar único como sinal de reconhecimento.
- **Segredos mascarados** — `token=…`, `senha: …`, `Bearer …` viram
  `••••` em qualquer saída.

## Demonstração

Canais fictícios, offline e determinísticos (`./bin/ara289 demo`):

```text
ARA 289 · Identidade Digital — Luna Prado (@lunaprado.design)
Consistência: 72/100 · Quase lá · 4 canal(is)
Canais:
  - rede social (fictícia): 100/100 (@lunaprado.design)
  - portfólio (fictício): 72/100 (@lunaprado)
      ⚠ handle '@lunaprado' difere de '@lunaprado.design'
      ⚠ bio sem palavras-chave: designer, ilustradora, paulo, sao
  - newsletter (fictícia): 25/100 (@bastidoresdaluna)
      ⚠ nome diverge do canônico ('Luna P. — bastidores' × 'Luna Prado')
      ⚠ handle '@bastidoresdaluna' difere de '@lunaprado.design'
      ⚠ bio sem palavras-chave: designer, editorial, ilustradora, paulo
      ⚠ avatar diferente do canônico
      ⚠ cor #00bfa5 longe da marca #7c4dff
      ⚠ link em http:// — prefira https://
      ⚠ havia um segredo na bio/link e ele foi mascarado
  - comunidade (fictícia): 92/100 (@lunaprado.design)
```

![Print da interface roxo vidro com cartão de identidade](assets/print.png)

![Gráfico de consistência por canal gerado pelo próprio código](assets/grafico.svg)

## Como rodar

Só Python 3.10+ da biblioteca padrão, zero dependências.

```sh
./bin/ara289 demo                          # demonstração offline
./bin/ara289 conferir exemplo/perfis.json  # compara canais do arquivo
./bin/ara289 grafico assets/grafico.svg    # SVG determinístico
./bin/ara289 serve                         # UI em http://127.0.0.1:2890/
./bin/ara289 --version
```

A entrada é um JSON com `canonico` e `canais`
(`canal`, `nome`, `handle`, `bio`, `avatar`, `cor`, `link`) — veja
[`exemplo/perfis.json`](exemplo/perfis.json). O campo `avatar` é um
identificador/hash da imagem: igual = mesma foto.

## API local

Servidor só em `127.0.0.1:2890`, sem rede externa:

| Rota | Descrição |
| --- | --- |
| `GET /` | cartão de identidade roxo vidro + grade de canais |
| `GET /api/health` | `{"ok":true,"agente":"ara289","porta":2890,…}` |
| `GET /api/demo` | resultado da demonstração em JSON |
| `POST /api/conferir` | corpo = JSON canônico + canais → resultado |

## Testes

```sh
make test    # python3 -m unittest discover -s tests -v
make check   # testes + gráfico byte a byte + demo + exemplo
```

Cobrem similaridade, distância de cor, canal idêntico/divergente,
mascaramento, validação, determinismo da demo/gráfico, página e
servidor (health, demo, POST, 404).

## Privacidade

Nada sai da sua máquina: sem CDN, sem telemetria, sem consultar
plataforma alguma. Os perfis que você colar são analisados em memória
e segredos neles são mascarados antes de qualquer exibição.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [`LICENSE`](LICENSE).
