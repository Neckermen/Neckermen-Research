"""Ponte com o núcleo nativo e montador da linguagem de contextos."""

import ctypes as C
import sys
from pathlib import Path

import numpy as np

OPS = {
    "ord": (0, 1), "byte": (1, 2), "pos": (2, 1), "pal": (3, 1), "cls": (4, 1), "col": (5, 0),
    "acima": (6, 1), "campo": (7, 0), "campoac": (8, 1), "ninho": (9, 1), "chave": (10, 0),
    "ind": (11, 2), "dif": (12, 2), "lin": (13, 1), "grad": (14, 2), "media": (15, 2),
    "mag": (16, 2), "corrida": (17, 0), "casa": (18, 0), "inicio": (19, 1), "esc": (20, 2),
    "inst": (21, 1), "linha": (22, 0), "voto": (23, 2), "regra": (24, 1), "esp": (25, 0), "med": (26, 2), "moda": (27, 2),
    "ult": (28, 0), "q": (29, 1), "recuo": (30, 1), "etiq": (31, 1),
}  # fmt: skip
NOMES = {v[0]: (k, v[1]) for k, v in OPS.items()}
CONTEXTOS = 40  # máximo de um programa


def carregar(caminho):
    """Abre o núcleo e declara as funções dele."""
    dll, P, T, U = C.CDLL(str(caminho)), C.c_void_p, C.c_size_t, C.c_uint32
    texto = (C.c_char_p, T)
    funcoes = {
        "comprimir": (*texto, *texto, P, P, P, T), "expandir": (*texto, *texto, P, P, P, T), "transformar": (*texto, *texto, C.c_int, P),
        "abrir_deflate": (P, T, U, U, T, P, T, P), "gerar_deflate": (*texto, *texto, T, P, T),
        "abrir_jpeg": (P, T, U, T, P, T, P), "fechar_jpeg": (*texto, *texto, U, P, T), "soltar": (P,), "simples": (C.c_int,),
        "repeticoes": (*texto, T, T, P, T),
    }  # fmt: skip
    for nome, args in funcoes.items():
        f = getattr(dll, "b5_" + nome)
        f.argtypes, f.restype = args, None if nome in ("soltar", "simples") else C.c_int64
    return dll


ARQUIVO = {"win32": "bsl5_nucleo.dll", "darwin": "libbsl5_nucleo.dylib"}.get(sys.platform, "libbsl5_nucleo.so")
CAMINHO = Path(__file__).with_name(ARQUIVO)
if not CAMINHO.exists():
    raise ImportError(f"falta {ARQUIVO}: compile o núcleo com build_bsl5.sh, ou build_bsl5.cmd no Windows")
lib = carregar(CAMINHO)

TRANSF = {"delta": 0, "dobra": 1, "planos": 2, "troca": 3, "xorp": 4, "x86": 5, "ols": 6, "girar": 7, "bits": 8, "png": 9, "linear": 10, "decimal": 11}


def var(n):
    out = bytearray()
    while n > 127:
        out.append(n & 127 | 128)
        n >>= 7
    out.append(n)
    return bytes(out)


def ler_var(b, p):
    n = s = 0
    while True:
        if p >= len(b) or s > 63:
            raise ValueError("número inválido")
        c = b[p]
        p += 1
        n |= (c & 127) << s
        s += 7
        if c < 128:
            return n, p


def _termo(texto):
    nome = texto.rstrip("0123456789,")
    args = [int(x) for x in texto[len(nome) :].split(",") if x]
    cod, n = OPS[nome]
    if nome == "byte" and len(args) == 1:
        args.append(0)
    if nome == "ind" and len(args) == 1:
        args.append(1)
    if len(args) != n:
        raise ValueError(f"argumentos de {texto!r}")
    return cod, args


def contextos(ctx):
    """'ord1+pos4' combina duas características em um só contexto."""
    out = bytearray()
    for c in ctx:
        termos = [_termo(t) for t in c.split("+")]
        for i, (cod, args) in enumerate(termos):
            out.append(cod | (128 if i + 1 < len(termos) else 0))
            for a in args:
                out += var(a)
    return bytes(out)


def seletores(sel):
    """Quantidade e códigos. 'pos4/2' tem um conjunto de pesos para cada metade do byte."""
    out = bytearray([len(sel)])
    for s in sel:
        dupla = s.endswith("/2")
        cod, args = _termo(s.removesuffix("/2"))
        out.append(cod | 128 * dupla)
        for a in args:
            out += var(a)
    return bytes(out)


def montar(ctx, sel=("ord0", "ord1", "casa"), taxa=16, queda=5, casa=(5, 20), tab=18, emenda=(0, b""), duas=0, sel_pronto=b""):
    """Programa completo. A emenda traz contextos extras, já codificados, e a quantidade deles."""
    out = bytes([len(ctx) + emenda[0]]) + contextos(ctx) + emenda[1] + (sel_pronto or seletores(sel))
    return out + bytes((taxa, queda | 8 * duas, (casa[0] - 3) | ((casa[1] - 8) // 2) << 4, tab))


def contam(ctx):
    """Quantos contextos guardam contagens. As regras e os `ult` não usam a tabela grande."""
    return sum(not c.startswith(("esp+", "ult+")) for c in ctx)


FOLGA = {"leve": 24, "padrao": 12, "maximo": 6}
SALTO = {"leve": 1, "padrao": 4, "maximo": 6}  # certeza pedida para saltar trechos repetidos, de 1 a 7


def tabela(n, nc, perfil="padrao"):
    """Byte final do programa: log2 das linhas de 64 bytes para n bytes e nc contextos com contagens,
    e a certeza dos saltos. Tabela grande perde menos contextos e espera mais pela memória, e saltar
    com pouca certeza é mais rápido e comprime menos: o perfil escolhe o lado."""
    return max(7, min(21, max(512, n * nc // FOLGA[perfil]).bit_length())) | SALTO[perfil] << 5


def _espaco(n):
    """Memória reservada sem ser zerada: só as páginas usadas custam tempo.

    Devolve o dono, que quem chama mantém vivo enquanto usa o endereço."""
    a = np.empty(max(n, 1) + 16, "u1")
    return a, a.ctypes.data


def _em(b, p):
    """Endereço do byte p, para ler a partir dele sem copiar o resto."""
    return C.cast(C.c_char_p(b), C.c_void_p).value + p


class Modelo:
    """Modelo parado no fim de um trecho. Outros trechos continuam dele, em paralelo se quiserem."""

    def __init__(self):
        self.p = C.c_void_p()

    def __del__(self):
        lib.b5_soltar(self.p)


def comprimir(dados, prog, cap=None, mae=None, guardar=None):
    """Código aritmético, ou None se passar de `cap`. `mae` é o Modelo de onde continuar e vale pelo
    programa. `guardar` é um Modelo vazio que recebe o estado final."""
    cap = len(dados) + 64 if cap is None else cap
    dono, out = _espaco(cap)
    r = lib.b5_comprimir(dados, len(dados), prog, len(prog), mae and mae.p, guardar and C.byref(guardar.p), out, cap)
    if r == -2:
        return None
    if r < 0:
        raise ValueError(f"núcleo recusou ({r})")
    return C.string_at(out, r)


def expandir(cod, prog, n, mae=None, guardar=None):
    dono, out = _espaco(n)
    r = lib.b5_expandir(cod, len(cod), prog, len(prog), mae and mae.p, guardar and C.byref(guardar.p), out, n)
    if r != n:
        raise ValueError(f"núcleo recusou ({r})")
    return C.string_at(out, n)


def montar_t(passos):
    """'delta 2 1' -> bytes. 'ols w tipo canais esq lag lag ...' conta as distâncias sozinho."""
    out = bytearray([len(passos)])
    for p in passos:
        nome, *args = p.split()
        args = [int(a) for a in args]
        if nome == "ols":
            args[4:4] = [len(args) - 4]
        if nome == "linear":  # linear w passo c a1 a2 ...
            args = [*args[:2], len(args) - 3, *(p for v in args[2:] for p in (v & 0xFFFFFFFF, v >> 32))]
        out.append(TRANSF[nome])
        for a in args:
            out += var(a)
    return bytes(out)


def transformar(dados, prog, inverso=False):
    if prog == b"\0" or not dados:
        return dados
    dono, out = _espaco(len(dados))
    r = lib.b5_transformar(dados, len(dados), prog, len(prog), int(inverso), out)
    if r != len(dados):
        raise ValueError(f"transformação recusada ({r})")
    return C.string_at(out, r)


def repeticoes(dados, minimo, longe):
    """Trechos (início, tamanho, distância) de pelo menos `minimo` bytes que repetem outros a mais de `longe`."""
    cap = len(dados) // minimo + 1
    out = np.empty((cap, 3), "u8")
    r = lib.b5_repeticoes(dados, len(dados), minimo, longe, out.ctypes.data, cap)
    if r < 0:
        raise ValueError(f"núcleo recusou ({r})")
    return out[:r].tolist()


FLUXO = 1 << 26  # maior fluxo procurado dentro de um arquivo


def abrir_deflate(dados, ini=0, janela=15, dica=0, limite=1 << 26, linhas=1):
    """Fluxo que começa em `ini`: texto, receita e bytes consumidos, ou None se o gerador for desconhecido."""
    n = min(len(dados) - ini, FLUXO)
    cap = min(limite, 1032 * n + 64) + n * 3 + 4096
    (dono, out), info = _espaco(cap), (C.c_uint64 * 3)()
    if n <= 0 or lib.b5_abrir_deflate(_em(dados, ini), n, janela, dica, linhas, out, cap, info):
        return None
    t, r, fim = info
    return C.string_at(out, t), C.string_at(out + t, r), fim


def gerar_deflate(texto, receita, linhas=1):
    """O fluxo original. Quase sempre é menor que o texto. Um código ruim de propósito pode dobrá-lo."""
    for cap in (len(texto) * 9 // 8 + 4096, 2 * len(texto) + 400 * len(receita) + 4096):
        dono, out = _espaco(cap)
        r = lib.b5_gerar_deflate(texto, len(texto), receita, len(receita), linhas, out, cap)
        if r != -2:
            break
    if r < 0:
        raise ValueError(f"receita recusada ({r})")
    return C.string_at(out, r)


def abrir_jpeg(dados, ini=0, linhas=1, faixa=1 << 15):
    """Imagem que começa em `ini`: cabeçalho, coeficientes modelados e bytes consumidos, ou None.

    Imagens grandes são divididas em faixas de pelo menos `faixa` blocos; zero nunca divide."""
    n = min(len(dados) - ini, FLUXO)
    cap = 2 * n + 4096
    (dono, out), info = _espaco(cap), (C.c_uint64 * 3)()
    if lib.b5_abrir_jpeg(_em(dados, ini), n, linhas, faixa, out, cap, info):
        return None
    c, x, fim = info
    return C.string_at(out, c), C.string_at(out + c, x), fim


def fechar_jpeg(cab, coef, n, linhas=1):
    dono, out = _espaco(n)
    r = lib.b5_fechar_jpeg(cab, len(cab), coef, len(coef), linhas, out, n)
    if r != n:
        raise ValueError(f"imagem recusada ({r})")
    return C.string_at(out, r)
