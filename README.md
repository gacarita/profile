# Site pessoal: Gabriel A. Caritá

Página única, estática, só em inglês, abre no tema escuro (o botão de sol/lua troca para o claro e a escolha fica salva no navegador) e duas figuras animadas (canvas): Fig. 1, órbitas retrógradas ressonantes no referencial girante; Fig. 2, transferência LEO → órbita retrógrada com T/T_Lua = 1/2, em referencial inercial e girante (esboço de dois corpos).
Funciona no GitHub Pages sem nenhuma etapa de compilação.

## Arquivos

| Arquivo | O que é |
|---|---|
| `index.html` | a página (texto, estilo e scripts) |
| `publicacoes.js` | lista de publicações **gerada** pelo script; não editar à mão |
| `assets/gabriel.jpg` | foto (recorte de `~/Downloads/foto.jpeg`, 640×640, sem EXIF) |
| `assets/og.jpg` | imagem de pré-visualização para links compartilhados |
| `dados/dois.txt` | lista de DOIs das publicações (fonte da lista) |
| `dados/extras.json` | correções manuais e itens sem DOI no Crossref (ex.: arXiv) |
| `ferramentas/publicacoes.py` | busca os metadados no Crossref e grava `publicacoes.js` |

## Acrescentar uma publicação

1. Acrescente uma linha em `dados/dois.txt`, por exemplo
   `article 10.1007/s10569-027-xxxxx-x`
   (tipos: `article`, `chapter`, `preprint`, `abstract`; acrescente `erratum` no fim para errata/correções).
2. Rode `python3 ferramentas/publicacoes.py` (precisa de internet; só consulta o Crossref pelo DOI).
3. Se o título vier com algum defeito do Crossref, corrija em `dados/extras.json` → `correcoes`.

Contagens, filtros, destaque do nome e BibTeX são feitos automaticamente pela página.

## Perfis (ORCID, Scholar, Lattes, ResearchGate, GitHub) e CV em PDF

No fim de `index.html`, preencha o objeto `PERFIS`; os botões vazios ficam escondidos.
Para oferecer o CV, coloque `cv.pdf` na raiz e troque `TEM_CV_PDF = false` para `true`.

## Publicar no GitHub Pages

```bash
cd "~/Área de trabalho/site_gabriel"
git init -b main
git add .
git commit -m "Site pessoal"
# crie no GitHub um repositório chamado  <seu-usuario>.github.io  (público, vazio)
git remote add origin git@github.com:<seu-usuario>/<seu-usuario>.github.io.git
git push -u origin main
```

Em *Settings → Pages*, escolha *Deploy from a branch*, `main`, pasta `/ (root)`.
O site fica em `https://<seu-usuario>.github.io` em um ou dois minutos.
Se usar um repositório com outro nome, o endereço passa a ser `https://<seu-usuario>.github.io/<repositorio>/`.

Depois de saber o endereço final, troque `assets/og.jpg` em `og:image` (no `<head>`) pelo endereço completo
(`https://<seu-usuario>.github.io/assets/og.jpg`), para a imagem aparecer quando o link for compartilhado.
