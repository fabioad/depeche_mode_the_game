#!/usr/bin/env python3
"""gerar.py - pede ao Nano Banana (OpenRouter) uma imagem/folha nova.

Uso:
  python3 gerar.py <saida> <prompt.txt> [--aspecto 4:1] [--tamanho 2K] [ref1 ref2 ...]

Conversa com openrouter/google/gemini-3.1-flash-image mandando o texto e as
imagens de referencia em base64, e grava a imagem devolvida.
"""
import base64
import json
import os
import sys
import time
import urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
MODELO = 'google/gemini-3.1-flash-image'
URL = 'https://openrouter.ai/api/v1/chat/completions'


def data_url(caminho):
    ext = os.path.splitext(caminho)[1].lower().lstrip('.')
    if ext == 'jpg':
        ext = 'jpeg'
    b = base64.b64encode(open(caminho, 'rb').read()).decode()
    return f'data:image/{ext};base64,{b}'


def gera(prompt, refs, saida, proporcao='1:1', tamanho='1K', tentativas=2):
    chave = os.environ['OPENROUTER_API_KEY']
    conteudo = [{'type': 'text', 'text': prompt}]
    for r in refs:
        conteudo.append({'type': 'image_url', 'image_url': {'url': data_url(r)}})
    corpo = {
        'model': MODELO,
        'messages': [{'role': 'user', 'content': conteudo}],
        'modalities': ['image', 'text'],
        'image_config': {'aspect_ratio': proporcao, 'image_size': tamanho},
    }
    req = urllib.request.Request(URL, data=json.dumps(corpo).encode(), headers={
        'Authorization': f'Bearer {chave}',
        'Content-Type': 'application/json',
        'HTTP-Referer': 'https://depechemode.game',
        'X-Title': 'Depeche Mode The Game - sprites',
    })
    ultimo = None
    for k in range(tentativas):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                resp = json.load(r)
            break
        except urllib.error.HTTPError as e:
            ultimo = f'HTTP {e.code}: {e.read().decode(errors="replace")[:800]}'
        except Exception as e:      # timeout, conexao caiu
            ultimo = f'{type(e).__name__}: {e}'
        if k + 1 < tentativas:
            time.sleep(4)
    else:
        raise SystemExit(ultimo)
    if 'error' in resp:
        raise SystemExit(f"erro OpenRouter: {resp['error']}")
    msg = resp['choices'][0]['message']
    imgs = msg.get('images') or []
    if not imgs:
        raise SystemExit('resposta sem imagem: ' + json.dumps(resp)[:600])
    url = imgs[0]['image_url']['url']
    if url.startswith('data:'):
        dados = base64.b64decode(url.split(',', 1)[1])
    else:
        with urllib.request.urlopen(url, timeout=300) as r:
            dados = r.read()
    os.makedirs(os.path.dirname(os.path.abspath(saida)), exist_ok=True)
    open(saida, 'wb').write(dados)
    uso = resp.get('usage', {})
    print('gravado', saida, len(dados), 'bytes | uso:', json.dumps(uso)[:300])
    return saida


if __name__ == '__main__':
    args = sys.argv[1:]
    if len(args) < 2:
        raise SystemExit(__doc__)
    saida, prompt_txt = args[0], args[1]
    proporcao, tamanho = '1:1', '1K'
    refs = []
    i = 2
    while i < len(args):
        if args[i] == '--aspecto':
            proporcao = args[i + 1]
            i += 2
        elif args[i] == '--tamanho':
            tamanho = args[i + 1]
            i += 2
        else:
            refs.append(args[i])
            i += 1
    refs = [os.path.join(AQUI, 'fontes', r) if not os.path.isabs(r) else r for r in refs]
    gera(open(prompt_txt).read(), refs, saida, proporcao, tamanho)
