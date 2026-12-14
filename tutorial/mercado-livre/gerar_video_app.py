"""Vídeo vertical (1080x1920) do aplicativo de controle financeiro para anúncio.
Uso: python3 video_app.py <pasta_prints> <saida.mp4>"""
import os, sys, subprocess, shutil
from PIL import Image, ImageDraw
import imagens as I
import divulgacao as D
sys.argv = [sys.argv[0], sys.argv[1], '/tmp/_nao_usado'] + sys.argv[2:]
import app_ml as A

SRC, SAIDA = sys.argv[1], sys.argv[3]
TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video-app-tmp')
shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
W, H = 1080, 1920
B, LIMA, CINZA, ESC = D.BRANCO, I.LIMA, D.CINZA, I.ESCURO

def base(glow=None):
    img = D.fundo(W, H, *(glow or ()))
    D.marca(ImageDraw.Draw(img), 70, 90, 52)
    return img

def cena(linhas, sub, foto, glow=None, corte=(0, 1), tam=92):
    img = base(glow); d = ImageDraw.Draw(img)
    y = D.texto(d, (70, 210), linhas, tam)
    if sub:
        y = D.texto(d, (70, y + 8), [[(s, CINZA)] for s in sub], 42, 'semi', 1.25)
    alt = H - (y + 60) - 70
    razao = foto.size[0] / (foto.size[1] * (corte[1] - corte[0]))
    alt = min(alt, int(760 / razao))
    A.celular(img, foto, W / 2, y + 60, alt, corte)
    return img

def intro():
    img = base(); d = ImageDraw.Draw(img)
    D.texto(d, (W / 2, 230), [[('Seu dinheiro', B)], [('no controle,', LIMA)], [('no celular.', B)]], 108, ancora='ma')
    A.celular(img, A.tela('01-inicio.png'), 270, 860, 900)
    A.celular(img, A.tela('07-metas.png'), 810, 860, 900)
    A.celular(img, A.tela('12-painel.png'), 540, 760, 1060)
    return img

def falar():
    img = cena([[('Fale o gasto.', B)], [('O app ', B), ('lança', LIMA), ('.', B)]], ['Sem digitar valor e categoria.'],
               A.falar_tela(), (LIMA, (124, 92, 255)), (0.2, 1))
    d = ImageDraw.Draw(img)
    t = '“gastei 50 no mercado no cartão”'
    f = I.fonte('bold', 40)
    tw = d.textlength(t, font=f)
    x, y = (W - tw - 70) / 2, 560
    d.rounded_rectangle((x, y, x + tw + 70, y + 96), radius=40, fill=(255, 255, 255, 255))
    d.polygon([(x + tw - 10, y + 94), (x + tw + 30, y + 94), (x + tw + 40, y + 130)], fill=(255, 255, 255, 255))
    d.text((x + 35, y + 48), t, font=f, fill=ESC, anchor='lm')
    return img

def final():
    img = base(((236, 72, 153),)); d = ImageDraw.Draw(img)
    y = D.texto(d, (70, 230), [[('Tudo isso em', B)], [('um app só', LIMA)]], 104)
    itens = ['Sobra do mês e gasto por dia', 'Lançar falando ou digitando', 'Cartões, faturas e parcelas', 'Contas fixas e avisos',
             'Orçamento por categoria', 'Caixinhas, planos e dívidas', 'Painel e relatório em PDF', 'Instala na tela do celular']
    y += 70
    for t in itens:
        D.check(d, 90, y, t, 46); y += 98
    D.pilula(d, (W / 2, y + 60), 'CELULAR E COMPUTADOR', 44, centro=True, pad=(48, 24))
    return img

CENAS = [
    (intro, 4.0),
    (lambda: cena([[('Saiba quanto', B)], [('pode gastar', LIMA), (' hoje', B)]], ['Sobra prevista e gasto por dia.'], A.tela('01-inicio.png')), 3.4),
    (falar, 3.6),
    (lambda: cena([[('Lance em ', B), ('segundos', LIMA)]], ['Gasto, recebimento, parcelas.'], A.lancar_tela(), (LIMA, (59, 130, 246)), (0.04, 1)), 3.2),
    (lambda: cena([[('Extrato', LIMA), (' completo', B)]], ['Busca, filtros e contas fixas.'], A.tela('05-extrato.png'), (LIMA, (20, 184, 166))), 3.2),
    (lambda: cena([[('Cartão ', B), ('sem susto', LIMA)]], ['Fatura do mês e parcelas.'], A.cartoes(), (LIMA, (140, 120, 232))), 3.2),
    (lambda: cena([[('Para onde vai', B)], [('seu dinheiro', LIMA)]], None, A.tela('12-painel.png'), (LIMA, (20, 184, 166))), 3.2),
    (lambda: cena([[('Orçamento', LIMA), (' por', B)], [('categoria', B)]], None, A.orcamento_tela(), (LIMA, (224, 102, 47))), 3.2),
    (lambda: cena([[('Livre das ', B), ('dívidas', LIMA)]], ['Descubra o seu Dia da Liberdade.'], A.tela('08-dividas.png'), (LIMA, (220, 38, 38))), 3.2),
    (lambda: cena([[('Caixinhas', LIMA), (' e', B)], [('planos', B)]], None, A.tela('10-planos.png'), (LIMA, (54, 179, 126))), 3.2),
    (lambda: cena([[('Relatório em ', B), ('PDF', LIMA)]], ['Com gráficos e análise.'], A.tela('20-relatorio-pronto.png'), (LIMA, (236, 72, 153))), 3.2),
    (lambda: cena([[('Avisos', LIMA), (' de conta', B)], [('a vencer', B)]], None, A.avisos_tela(), (LIMA, (245, 158, 11))), 3.2),
    (final, 4.4),
]
TRANS = ['fade', 'slideleft', 'slideup', 'slideleft', 'fade', 'slideleft', 'slideup', 'slideleft', 'fade', 'slideleft', 'slideup', 'fade']
X = 0.5

segs = []
for i, (fn, dur) in enumerate(CENAS):
    png = f'{TMP}/c{i:02d}.png'
    fn().convert('RGB').save(png)
    mp4 = f'{TMP}/c{i:02d}.mp4'
    n = int(dur * 30)
    vf = (f"scale=2160:3840,zoompan=z='1+0.045*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,"
          f"format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', png, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264',
                    '-preset', 'medium', '-crf', '20', mp4], check=True)
    segs.append((mp4, dur))
    print('cena', i)

# junta com transições
cmd = ['ffmpeg', '-y', '-loglevel', 'error']
for m, _ in segs:
    cmd += ['-i', m]
filt, ant, t = [], '[0:v]', segs[0][1]
for i in range(1, len(segs)):
    off = t - X
    out = f'[v{i}]'
    filt.append(f'{ant}[{i}:v]xfade=transition={TRANS[i - 1]}:duration={X}:offset={off:.2f}{out}')
    ant, t = out, off + segs[i][1]
cmd += ['-filter_complex', ';'.join(filt), '-map', ant, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-r', '30', SAIDA]
subprocess.run(cmd, check=True)
print(SAIDA, round(t, 1), 's')
