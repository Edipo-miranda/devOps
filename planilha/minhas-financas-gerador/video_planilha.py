"""Vídeo vertical (1080x1920) da planilha de controle financeiro, sem o nome "Minhas Finanças".
Uso: python3 video_planilha.py <saida.mp4>"""
import os, sys, subprocess, shutil
from PIL import ImageDraw
SAIDA = sys.argv[1]
sys.argv = [sys.argv[0], '/tmp/_nao_usado_ml']
import imagens as I
import divulgacao as D
import mercadolivre  # troca a marca por "Planilha Financeira" e o topo do Painel sem o banner com o nome

TMP = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'video-planilha-tmp')
shutil.rmtree(TMP, ignore_errors=True); os.makedirs(TMP)
W, H = 1080, 1920
B, LIMA, CINZA, ESC = D.BRANCO, I.LIMA, D.CINZA, I.ESCURO

def base(glow=None):
    img = D.fundo(W, H, *(glow or ()))
    D.marca(ImageDraw.Draw(img), 70, 90, 52)
    return img

def cena(linhas, sub, fotos, glow=None, selos=(), larg=990):
    img = base(glow); d = ImageDraw.Draw(img)
    y = D.texto(d, (70, 210), linhas, 92)
    if sub:
        y = D.texto(d, (70, y + 8), [[(s, CINZA)] for s in sub], 42, 'semi', 1.25)
    fotos = fotos if isinstance(fotos, list) else [fotos]
    disp = H - (y + 50) - 120 - (110 if selos else 0)
    alt = sum(f.size[1] * larg / f.size[0] for f in fotos) + 30 * (len(fotos) - 1)
    lw = larg if alt <= disp else int(larg * (disp - 30 * (len(fotos) - 1)) / (alt - 30 * (len(fotos) - 1)))
    alt = sum(f.size[1] * lw / f.size[0] for f in fotos) + 30 * (len(fotos) - 1)
    yb = y + 50 + max(0, (disp - alt) / 2) - 30
    for f in fotos:
        _, yb = D.colar(img, f, (W - lw) / 2, yb + 30, w=lw)
    d = ImageDraw.Draw(img)
    if selos:
        f = I.fonte('bold', 34)
        tot = sum(d.textlength(s, font=f) + 52 for s in selos) + 18 * (len(selos) - 1)
        xx = (W - tot) / 2
        for s in selos:
            xx, _ = D.pilula(d, (xx, yb + 60), s, 34, fundo_=(44, 52, 96, 255), cor=B, pad=(26, 14)); xx += 18
    D.rodape(d, W, H - 20)
    return img

def intro():
    img = base(); d = ImageDraw.Draw(img)
    y = D.texto(d, (W / 2, 240), [[('Descubra quanto', B)], [('vai ', B), ('sobrar', LIMA)], [('no fim do mês.', B)]], 104, ancora='ma')
    base_y = D.notebook(img, D.C_TOPO, W / 2, y + 120, 960)
    d = ImageDraw.Draw(img)
    D.pilula(d, (W / 2, base_y + 70), 'PLANILHA 100% AUTOMÁTICA', 46, centro=True, pad=(46, 22))
    return img

def final():
    img = base(((236, 72, 153),)); d = ImageDraw.Draw(img)
    y = D.texto(d, (70, 230), [[('Tudo isso em', B)], [('uma planilha só', LIMA)]], 100)
    itens = ['Painel que muda com o mês', 'Sobra e gasto por dia', 'Cartões e parcelas', 'Contas fixas e previsão',
             'Orçamento 50/30/20', 'Caixinhas e dívidas', 'Nota de saúde de 0 a 100', 'Guias em PDF inclusos']
    y += 70
    for t in itens:
        D.check(d, 90, y, t, 46); y += 98
    D.pilula(d, (W / 2, y + 50), 'EXCEL · WINDOWS E MAC', 44, centro=True, pad=(48, 24))
    return img

orc = D.shot('orcamento'); ow, oh = orc.size
CENAS = [
    (intro, 4.0),
    (lambda: cena([[('Mude o ', B), ('mês', LIMA), (':', B)], [('tudo atualiza', B)]], ['Entradas, saídas e sobra na hora.'], [D.metade(D.C_KPIS, 0), D.metade(D.C_KPIS, 1)],
                  selos=('Sobra prevista', 'Gasto por dia')), 3.4),
    (lambda: cena([[('Para onde vai', B)], [('seu dinheiro', LIMA)]], None, D.metade(D.C_GRAF, 1), (LIMA, (20, 184, 166)), larg=900), 3.2),
    (lambda: cena([[('Sua ', B), ('nota', LIMA), (' de', B)], [('saúde financeira', B)]], ['De 0 a 100, com dica.'], D.metade(D.C_SAUDE, 1),
                  (LIMA, (245, 158, 11)), larg=900), 3.4),
    (lambda: cena([[('Calendário', LIMA), (' de', B)], [('gastos', B)]], ['O dia em que mais gastou.'], D.metade(D.C_SAUDE, 0),
                  (LIMA, (224, 102, 47)), larg=900), 3.2),
    (lambda: cena([[('Cartão ', B), ('sem', LIMA)], [('surpresa', LIMA)]], ['Parcelas na fatura certa.'], [D.T_CART, D.T_FAT],
                  (LIMA, (140, 120, 232)), ('Limite', 'Próximas faturas')), 3.4),
    (lambda: cena([[('Orçamento', B)], [('50/30/20', LIMA)]], ['Aviso quando passar do limite.'],
                  [orc.crop((0, int(oh * .2), int(ow * .68), int(oh * .42))), orc.crop((0, int(oh * .45), int(ow * .56), int(oh * .8)))],
                  (LIMA, (224, 102, 47))), 3.4),
    (lambda: cena([[('Caixinhas', LIMA), (' para', B)], [('seus objetivos', B)]], None, [D.metade(D.C_CX, 0), D.metade(D.C_CX, 1)], (LIMA, (54, 179, 126)),
                  ('Reserva', 'Viagem', 'IPVA')), 3.2),
    (lambda: cena([[('Saia das ', B), ('dívidas', LIMA)]], ['Qual pagar primeiro e quando acaba.'], [D.T_DIV.crop((0, 0, int(D.T_DIV.size[0] * .592), D.T_DIV.size[1])), D.T_DIV.crop((int(D.T_DIV.size[0] * .592), 0, D.T_DIV.size[0], D.T_DIV.size[1]))], (LIMA, (220, 38, 38))), 3.2),
    (lambda: cena([[('Gastando ', B), ('rápido', LIMA)], [('demais?', B)]], ['Ritmo do mês x ritmo ideal.'], D.metade(D.C_RITMO, 0),
                  (LIMA, (59, 130, 246)), larg=900), 3.2),
    (final, 4.4),
]
TRANS = ['fade', 'slideleft', 'slideup', 'slideleft', 'fade', 'slideleft', 'slideup', 'slideleft', 'fade', 'slideleft']
X = 0.5

segs = []
for i, (fn, dur) in enumerate(CENAS):
    png = f'{TMP}/c{i:02d}.png'
    fn().convert('RGB').save(png)
    mp4 = f'{TMP}/c{i:02d}.mp4'
    n = int(dur * 30)
    vf = (f"scale=2160:3840,zoompan=z='1+0.04*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={W}x{H}:fps=30,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', png, '-vf', vf, '-frames:v', str(n), '-c:v', 'libx264',
                    '-preset', 'medium', '-crf', '20', mp4], check=True)
    segs.append((mp4, dur))
cmd = ['ffmpeg', '-y', '-loglevel', 'error']
for m, _ in segs:
    cmd += ['-i', m]
filt, ant, t = [], '[0:v]', segs[0][1]
for i in range(1, len(segs)):
    off = t - X
    filt.append(f'{ant}[{i}:v]xfade=transition={TRANS[i - 1]}:duration={X}:offset={off:.2f}[v{i}]')
    ant, t = f'[v{i}]', off + segs[i][1]
cmd += ['-filter_complex', ';'.join(filt), '-map', ant, '-c:v', 'libx264', '-preset', 'medium', '-crf', '21',
        '-pix_fmt', 'yuv420p', '-movflags', '+faststart', '-r', '30', SAIDA]
subprocess.run(cmd, check=True)
print(SAIDA, round(t, 1), 's')
