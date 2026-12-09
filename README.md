# Instagram Video Downloader

Aplicação Flask para tentar baixar vídeos de publicações e Reels públicos.

## Rodar localmente
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Abra http://localhost:10000

## Publicar
Envie estes arquivos para um repositório GitHub e conecte o repositório ao Render. O arquivo `render.yaml` descreve o serviço.

## Limitações
O Instagram pode bloquear ou alterar o acesso; não há garantia de funcionamento contínuo. Não suporta conteúdo privado/restrito. Use apenas conteúdo que você tenha autorização para baixar.
