# 0xFlesch · blog

Estudo documentado em cibersegurança. Site estático feito com [Hugo](https://gohugo.io): sem painel, sem banco de dados, sem rastreadores e sem fontes de terceiros.

## Como publicar um post

Cada post é **uma pasta** dentro de `content/posts/`. Dentro dela vão o texto (`index.md`) e todos os arquivos do experimento.

```
content/posts/
└── 06-nome-do-post/
    ├── index.md        ← o texto
    ├── script.py       ← qualquer arquivo aqui aparece em "Arquivos",
    ├── captura.pcap       com tamanho e SHA-256, sem você fazer nada
    └── figura.png      ← imagens podem ser usadas no texto: ![descrição](figura.png)
```

1. Copie a pasta de um post existente (ou use o modelo em `archetypes/posts.md`) e renomeie.
2. Edite o cabeçalho do `index.md`:

   ```yaml
   ---
   title: "Título do post"
   date: 2027-01-10T10:00:00-03:00   # data de publicação
   registro: 6                        # número do registro (#06)
   trilhas: ["redes", "linux"]        # viram as páginas de trilha sozinhas
   trilhaSonora: "Música — Banda"     # a referência punk do post
   description: "Resumo de uma ou duas frases."
   ---
   ```

3. Escreva em Markdown. Para blocos de código, use crases triplas com a linguagem (`console`, `python`, `bash`, `c`, `text`...). Para dar nome ao bloco: ` ```python {title="minera.py"} `.
4. Envie para o GitHub. O site é gerado e publicado sozinho em cerca de um minuto.

Não precisa saber git para isso: no site do GitHub, abra a pasta `content/posts`, clique em **Add file → Upload files** e arraste a pasta do post.

### Extras

- **Aviso em destaque:** `{{</* aviso titulo="cuidado" */>}}texto{{</* /aviso */>}}`
- **Imagens lado a lado:** `{{</* imagens arquivos="a.png, b.png" alts="descrição a | descrição b" legenda="..." */>}}`
- **Link para outro post:** `[registro #03]({{</* relref "/posts/03-165-bytes" */>}})`
- **Atalho curto:** a linha `aliases: ["/06/"]` no cabeçalho faz `0xflesch.github.io/06` abrir o post. É o endereço que vai no Instagram.
- **Agendar:** coloque uma `date` no futuro. O post só aparece depois dessa data; o site se regenera todo dia às 09:00 (Brasília).
- **Rascunho:** `draft: true` no cabeçalho esconde o post do site publicado.

## Ver no seu computador

1. Instale o Hugo, versão 0.170 ou mais nova ([instruções oficiais](https://gohugo.io/installation/)):

   | Sistema | Comando |
   |---|---|
   | Windows | `winget install -e --id Hugo.Hugo` |
   | macOS | `brew install hugo` |
   | Linux | `sudo snap install hugo` ou `brew install hugo` |

   Confira com `hugo version`.

2. Na pasta do projeto (onde está o `hugo.toml`), rode:

   ```console
   $ hugo server
   ```

3. Abra `http://localhost:1313`. A página atualiza sozinha a cada arquivo salvo. `Ctrl+C` para parar.

- Para ver também rascunhos e posts agendados: `hugo server -D -F`.
- Para abrir no celular, na mesma rede Wi-Fi: `hugo server --bind 0.0.0.0 --baseURL http://IP-DO-COMPUTADOR:1313/`.

## Publicar no GitHub Pages (uma vez só)

1. Crie um repositório no GitHub e envie todos os arquivos deste projeto.
2. No repositório: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Pronto. A cada envio, o workflow em `.github/workflows/publicar.yml` gera e publica o site. O endereço aparece na aba **Actions** e em **Settings → Pages**.

Para usar um domínio próprio, configure em **Settings → Pages → Custom domain**.

## Estrutura

```
hugo.toml               configuração (título, descrição, links)
content/                os textos: posts/, sobre.md
layouts/                o tema (HTML)
assets/css/main.css     o visual: cores, fontes, sujeira
assets/js/main.js       o botão de copiar código (único JavaScript do site)
static/fonts/           Anton, Space Mono e Permanent Marker, servidas daqui mesmo
static/favicon.svg      o F de bits
```

## Licenças das fontes

Anton e Space Mono: SIL Open Font License 1.1. Permanent Marker: Apache License 2.0. Os textos das licenças estão em `static/fonts/`.
