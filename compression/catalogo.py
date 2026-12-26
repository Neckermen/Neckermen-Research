"""Programas de contexto do BSL5, sintetizados por pesquisa/sintese.py no corpus de desenvolvimento.

São parte pública do leitor, como a lista de modos do BSL2. O arquivo guarda só o número do
programa e os parâmetros entre chaves. A opção autossuficiente grava o programa por extenso.
A ordem é parte do formato: programas novos entram no fim.

Os contextos estão em ordem de importância por tempo gasto. `cortes` diz quantos contextos e
seletores usam os níveis leve e padrão. O nível máximo usa todos.
"""

import re
from functools import cache

PROGRAMAS = [
    dict(nome="texto", ctx=["q1+cls2+ord2", "q3+cls1+ind3,2", "pal0", "q1+cls4+ninho3", "ord1", "ord4", "ninho1", "campo+corrida+ind1,2+ind3,1", "q1+acima1+cls7+ord1", "byte2,6+casa+cls3", "q1+acima1+acima2", "ord10", "q1+ind2,1", "cls3+ind1,1+recuo2+regra1", "q6+ord1+pal0", "cls4+col+ninho3", "cls8+ord2", "q2+cls2", "ord1+pal2", "corrida+ninho2", "q1+ord1+ord3", "casa+ind2,1", "etiq1", "q6+ord1+pal3", "acima1+ord1", "q1+campo+corrida+ind3,1", "campoac2+col", "q6+byte9,0+byte9,4+casa", "ult+ord1+pal0", "ult+pal0+pal1", "ult+acima1+ind1,2+ord1", "ult+byte8,4+cls4+col+ninho3"], sel=["ord0", "cls2"], taxa=14, queda=4, duas=0, casa=(5, 20), cortes=((8, 2), (22, 2))),
    dict(nome="binario", ctx=["q1+ord2", "q1+byte8,0+pos8", "dif3,15+ord6+ord8+pos2", "q1+cls1+ind3,2", "q1+cls4+dif3,3", "ind1,2", "ord1", "q1+byte4,0", "ord6", "byte2,6+casa", "pos4", "q1+byte2,0+byte3,0", "q6+pal0", "q1+cls7", "corrida", "q1+ord3", "esp+lin4+casa", "q6+pal1", "q1+byte1,1+casa+pos2", "ult+cls6+corrida", "ult+ord2+pos4", "esp+byte2,0+byte3,0", "esp+byte4,0+pos4", "ult+cls4+col+ninho3"], sel=["ord0", "byte2,0", "corrida", "ord1/2", "byte4,0", "pos8"], taxa=16, queda=4, duas=0, casa=(4, 14), cortes=((8, 3), (20, 6))),
    dict(nome="pixel", ctx=["byte{2*S},6+byte{S},5", "q1+corrida+grad1,{S}", "esp+grad1,{B}", "esp+med{B},{S}+byte{S+B},0+pos{B}", "ord1", "q1+byte{2*S-B},0+grad{S},{S-B}", "q1+corrida+grad{B},{S}", "q1+grad1,{B}", "byte{S-2*B},0", "corrida+ord2", "q1+dif1,{S+1}+grad1,{S}+pos{B}", "casa+med{S},{S-B}", "esp+grad1,{S}+ord1", "q1+byte3,2+lin{B}", "q1+byte{S-B},0+media{B},{S}", "esp+lin{S}", "q2+byte8,0+pos8", "byte{2*S-B},0+byte{2*S},6"], sel=["ord0", "pos{B}/2", "regra1"], taxa=7, queda=5, duas=0, casa=(5, 20), cortes=((8, 3), (16, 3))),
    dict(nome="residuo", ctx=["byte{W},1+pos{W*C}", "byte{S},0+grad1,{S}", "byte2,2+byte3,1+esc{W},4+pos{W*C}", "dif{2*C},{S+2*C}+grad{C},{S}", "esp+byte{S},0+grad1,{S}", "ult+pos{W*C}", "q1+byte2,0+pos{W*C}", "q3+ord1+pos{W*C}", "q1+voto{C},{2*S}", "byte2,1+byte{S},0+pos{W}", "q1+byte{2*W},0+byte{S},0+grad1,{S}", "ord1"], sel=["ord0", "pos{W*C}/2"], taxa=6, queda=5, duas=0, casa=(5, 20), cortes=((4, 2), (5, 2))),
    dict(nome="registro", ctx=["byte1,0+pos{R}", "q1+byte{R},0+pos{R}", "byte3,0+pos{R}", "q1+byte1,6+byte2,6", "q1+byte{R},1+ord1", "q1+corrida+pos{R}+voto{R},{2*R}", "q1+byte{3*R},0+pos{R}", "q6+ind2,1+pos2", "ult+ord1+pos{R}", "q1+byte{R-1},2+byte{R},0+med1,{R}", "q1+lin{R}+ord1", "q1+byte{R},2+ord3", "q1+ord2+pos{R}", "q1+byte2,0", "byte{R},1", "ord1", "q1+grad1,{R}+pos{R}", "esp+voto{R},{R}+corrida", "corrida+ind2,1+pos{R}", "q1+ord3", "esp+voto{R},{2*R}+corrida"], sel=["ord0", "pos{R}/2"], taxa=9, queda=4, duas=1, casa=(8, 24), cortes=((6, 2), (18, 2))),
    dict(nome="maquina", ctx=["q1+ord1+ord2", "inst1", "cls1+pos4", "q7+casa+pos4", "q6+ord1", "inst4", "cls1+inst0", "q1+ord3", "q7+regra1", "cls5+cls8+ind2,1", "esp+lin4+pos8", "q3+ind2,1+pos2", "cls3+corrida", "q1+byte4,0+ord1", "q1+ord5", "byte2,0", "pal0", "q6+inst0", "ult+ord1+ord2+pos8", "cls6+cls7+corrida+inst4", "byte2,6+casa+cls3", "ind1,2", "q1+cls1+cls4+inst0", "q6+byte12,1+corrida", "ind3,2+pos2", "q1+ord1+pos4", "q7+corrida+ninho2", "q1+inst2", "esp+lin16+pos8", "ult+byte2,6+casa", "ult+byte2,0", "ult+corrida+ord2"], sel=["ord0", "inst0/2", "cls2/2", "corrida"], taxa=12, queda=4, duas=0, casa=(4, 14), cortes=((9, 3), (22, 4))),
    dict(nome="periodo", ctx=["q1+byte{2*S},0+casa+dif{2*C},{S+2*C}+grad{C},{2*S}", "esp+voto{2*C},{R}", "esp+moda{C},{S}", "ord1"], sel=["ord0", "regra1", "pos{C}"], taxa=32, queda=5, duas=0, casa=(5, 20), cortes=((4, 3), (3, 3))),
]  # fmt: skip
# Hipóteses que sobreviveram à refutação e ficaram fora dos programas. Só o codificador as usa.
DOADORES = [
    "grad{B},{S}", "byte{R},0+mag{W},1+pos{R}", "grad1,{B}", "pos{W*C}+pos{W}", "grad1,{S}+grad{S},{S-B}", "byte{S-B},0+grad{S},{S-B}", "grad1,{S}", "byte{S},0+ord1",
    "corrida+media{R},{2*R}+pos{R}", "byte{S-B},1+media{B},{S}", "byte{S},0+ind3,1", "byte{S},0", "grad1,{B}+pos{B}", "casa+pos{R}", "corrida+esc{W},3+pos{W*C}",
    "byte{R},1+ord2", "pos{B}", "grad1,{B}+grad1,{S}", "byte{S-B},5", "casa", "byte4,7+dif5,4", "byte3,4+ind1,1", "byte3,4+ind2,2", "cls4+dif7,9+ord1", "byte3,7+cls4",
    "dif6,12+lin8", "ind2,1", "byte1,6+byte2,6", "corrida+lin{R}+pos{R}", "grad1,{R}+pos{R}", "byte{S},0+casa", "byte{R},0+corrida+pos{R}", "byte{W},2+casa+pos{W*C}",
    "byte4,2+ord2+pos{R}", "byte{S},0+ord2", "byte{R},0", "byte{S},0+casa+grad{C},{S}", "byte{2*R},0", "byte{S},0+casa+dif{2*C},{S+2*C}+grad{C},{S}",
    "byte{2*R},0+casa+pos{C}", "byte{2*S},0+byte{R},1+casa", "casa+voto{C},{R}", "casa+voto{C},{S}", "byte{S},1+casa", "grad{2*C},{R}+pos{C}+voto{C},{R}",
    "esp+med{B},{S}+byte{S},0", "esp+lin{R}", "esp+byte{W},2+grad1,{S}", "esp+byte{W*C},0", "ord7", "ord8", "ord12", "pal0+pal1", "ord1+pal0+pal1", "acima1+acima2",
    "campo+chave", "chave+pal0", "cls5+col", "casa+ord2", "ind1,1+ord1", "ind2,2", "ind3,2", "pos2", "ord1+pos4", "ord1+pos8", "byte4,0+pos4", "byte8,0+pos8",
    "byte8,0+ord1", "byte3,0", "ord2+pos4", "ord2+pos2", "esp+casa", "esp+ind2,1+ord1", "esp+acima1+ord1", "linha", "col+inicio2", "ord1+ord3", "cls4+ninho3",
    "cls2+ord2", "ord1+pal3", "cls2", "cls1+ind3,2", "ord2", "cls4+dif3,3", "ord3", "byte4,0", "cls7", "byte2,0+byte3,0", "corrida+grad1,{S}", "byte{S-B},0+media{B},{S}",
    "byte3,6+casa+pos{B}", "esp+byte3,0+corrida", "pos{R}+voto{R},{R}", "ord4+pos{R}", "byte{R},0+pos{R}", "ord1+ord2", "inst2", "inst0", "ord5", "byte4,0+ord1",
    "esp+voto{C},{2*S}", "casa+pos4", "ord1+pal0", "byte12,1+corrida", "ind2,1+pos2", "campo+corrida+ind3,1", "ult+cls1+cls5+ind2,1", "byte9,0+byte9,4+casa",
    "acima1+cls7+ord1", "regra1", "byte{S-2*B},6+media{B},{S}", "byte{B},6+med{B},{S-B}+med{B},{S}+pos{B}", "byte{2*S},0+casa+dif{2*C},{S+2*C}+grad{C},{2*S}",
    "corrida+grad1,{S}+pos{B}", "byte{R-1},2+byte{R},0+med1,{R}", "byte{3*R},0+pos{R}", "ord2+pos{R}", "lin{R}+ord1", "corrida+grad{B},{S}", "media{S},{S-B}+pos{B}",
    "byte2,5+pos{B}", "byte1,0+pos{B}", "byte3,2+med{B},{S}", "byte{2*S-B},0+grad{S},{S-B}", "byte{S-2*B},0+pos{B}", "esp+lin{B}+pos{B}", "byte3,2+lin{B}",
    "byte1,6+corrida+grad1,{S}", "dif1,{S+1}+grad1,{S}+pos{B}", "byte{2*W},0+byte{S},0+grad1,{S}", "byte2,0+pos{W*C}", "ord1+pos{W*C}", "voto{C},{2*S}",
    "cls1+cls4+inst0", "pal1", "byte1,1+casa+pos2", "byte{R},1+ord1", "byte{R},2+ord3", "corrida+pos{R}+voto{R},{2*R}",
]  # fmt: skip
INDICE = {p["nome"]: i for i, p in enumerate(PROGRAMAS)}
LETRAS = "WCRBS"


def instanciar(modelo, par):
    """Troca {W*C} pelo valor. Só aceita letras conhecidas, inteiros e + - * //."""

    def valor(m):
        if not re.fullmatch(r"[WCRBS0-9+\-*/]+", m[1]):
            raise ValueError("expressão de parâmetro")
        return str(max(1, eval(m[1], {"__builtins__": {}}, par)))

    return re.sub(r"\{(.*?)\}", valor, modelo)


@cache
def letras(i):
    """Parâmetros que o programa i consulta, na ordem em que são gravados."""
    t = " ".join((*PROGRAMAS[i]["ctx"], *PROGRAMAS[i]["sel"]))
    usados = set("".join(re.findall(r"\{(.*?)\}", t)))
    return tuple(c for c in LETRAS if c in usados)


def programa(i, nivel=2):
    """Contextos, seletores e ajustes do programa i no nível 0 (leve), 1 (padrão) ou 2 (máximo)."""
    p = {k: v for k, v in PROGRAMAS[i].items() if k not in ("nome", "cortes")}
    c, s = PROGRAMAS[i]["cortes"][nivel] if nivel < 2 else (None, None)
    return p | dict(ctx=p["ctx"][:c], sel=p["sel"][:s])


def contagens(i, nivel=2):
    return sum(not c.startswith(("esp+", "ult+")) for c in programa(i, nivel)["ctx"])
