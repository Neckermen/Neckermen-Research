"""BSL5 experimental: descrição por programas. Lê também BSL2, BSL3 e BSL4.

O arquivo é uma árvore de nós. Cada nó diz como gerar um trecho de bytes:

  0 CRU      os próprios bytes
  1 MODELO   transformações + programa de contextos + código aritmético
  2 ROTEIRO  fluxos deflate e imagens JPEG abertos, cabeçalhos de tar, sons e imagens cruas, cópias
             distantes e as instruções para remontar o original
  3 LEGADO   registros BSL4, usados no perfil rápido
  4 PARTES   nós em sequência
  5 PNG      tipos de filtro e pontos de uma imagem
  6 EMENDA   como o 1, com ajustes e contextos extras achados para este arquivo
  7 MAE      um nó 1 ou 6 cujo modelo, já treinado, serve de partida aos herdeiros
  8 HERDEIRO trecho codificado a partir do modelo de uma MAE anterior destas partes

Tudo que o leitor precisa está no arquivo ou no catálogo público de catalogo.py.
"""

import argparse
import io
import json
import math
import os
import re
import stat
import struct
import tempfile
import zlib
from bisect import bisect_right
from collections import Counter, namedtuple
from concurrent.futures import ThreadPoolExecutor
from functools import cache, partial
from hashlib import sha256
from itertools import islice, takewhile
from pathlib import Path

import catalogo as cat
import nucleo as N
import numpy as np
from nucleo import ler_var, var
from predictors import peaks

MAGIA = b"BSL5"
CRU, MODELO, ROTEIRO, LEGADO, PARTES, PNG, EMENDA, MAE, HERDEIRO = range(9)
RESUMO = 16  # bytes de SHA-256 guardados
LIMITE = 1 << 30
LINHAS = 8
PERFIS = ("rapido", "leve", "padrao", "maximo")
NIVEL = {"leve": 0, "padrao": 1, "maximo": 2}  # quanto de cada programa do catálogo o perfil usa
TEXTOS = 1 << 32  # teto dos textos abertos de contêineres
# Arquivos com mais de duas fatias são divididos. A primeira ensina o modelo, e as outras, que crescem
# para serem no máximo TRECHOS, continuam dele em paralelo.
FATIA = {"leve": 1 << 20, "padrao": 1 << 21, "maximo": 1 << 23}
TRECHOS = 8  # fixo: os bytes gravados não dependem do número de linhas
BANCA = 1 << 19  # maior trecho em que o perfil máximo experimenta cada emenda
PARTIR = 0.03  # ganho estimado que justifica codificar o arquivo de novo com um modelo por regime
PESADO = 1 << 18  # fluxo comprimido que vale a pena dividir entre linhas
REPETE = 1 << 10  # menor repetição distante que vira cópia
LONGE = 1 << 20  # as mais próximas costumam cair na mesma fatia, e o modelo as vê
MINIMO, GRUPO = 256, 4096  # menor imagem ou som retirado do meio de outros dados, e menor grupo deles
PEQUENA = 1 << 15  # imagens PNG comprimidas em menos que isso dividem um modelo com as parecidas
FAIXA = {"leve": 1 << 15, "padrao": 1 << 15, "maximo": 0}  # o mesmo para blocos de JPEG; zero nunca divide


class Equipe(ThreadPoolExecutor):
    """Linhas de execução das tarefas do núcleo, que soltam o Python enquanto calculam."""

    def __init__(self, linhas):
        super().__init__(linhas)
        self.linhas = linhas


@cache
def antigos():
    """Leitores BSL2, BSL3 e BSL4. Precisam da libzstd, que os outros perfis do BSL5 dispensam."""
    try:
        import bsl_max
    except OSError as e:
        raise ValueError("libzstd não encontrada: sem ela não há perfil rápido nem leitura de BSL2, BSL3 e BSL4") from e
    return bsl_max


class Diario(list):
    """Registro das decisões, para auditoria. Não é gravado no arquivo."""

    def nota(self, **k):
        self.append(k)


# ---------------------------------------------------------------- nós


def no_cru(b):
    return bytes([CRU]) + var(len(b)) + b


def cabeca(i, nivel, par, tab):
    """Programa do catálogo no arquivo: número e nível em um byte, parâmetros e tamanho da tabela."""
    return bytes([1 + 3 * i + nivel]) + b"".join(var(par[c]) for c in cat.letras(i)) + bytes([tab])


def no_modelo(orig, transf, cab, cod):
    """`cab` vem de cabeca() ou, no modo autossuficiente, é zero e o programa por extenso."""
    return bytes([MODELO]) + var(orig) + transf + cab + var(len(cod)) + cod


def programa(i, par, tab, nivel=1, emenda=(0, b""), sel=b"", **ajustes):
    """Programa i do catálogo, cortado no nível pedido, com os ajustes e extras de uma emenda."""
    p = cat.programa(i, nivel) | ajustes
    ctx, s = [cat.instanciar(c, par) for c in p.pop("ctx")], [cat.instanciar(c, par) for c in p.pop("sel")]
    return N.montar(ctx, s, tab=tab, emenda=emenda, sel_pronto=sel, **p)


def no_emenda(orig, transf, cab, cod, emenda, sel, ajustes):
    """Como o modelo, com taxa, esquecimento, seletores e contextos extras deste arquivo."""
    x = bytes([ajustes["taxa"], ajustes["queda"] | ajustes["duas"] << 3]) + var(len(sel)) + sel + bytes([emenda[0]]) + var(len(emenda[1])) + emenda[1]
    return bytes([EMENDA]) + var(orig) + transf + cab + x + var(len(cod)) + cod


def _pular_transf(b, p):
    """Fim do programa de transformações que começa em p."""
    n = b[p]
    p += 1
    args = {0: 2, 1: 1, 2: 1, 3: 1, 4: 2, 5: 1, 7: 2, 8: 1, 9: 2, 11: 2}
    for _ in range(n):
        op = b[p]
        p += 1
        if op == 6:
            for _ in range(4):
                _, p = ler_var(b, p)
            k, p = ler_var(b, p)
        elif op == 10:
            for _ in range(2):
                _, p = ler_var(b, p)
            k, p = ler_var(b, p)
            k = 2 * k + 2
        elif op in args:
            k = args[op]
        else:
            raise ValueError("transformação desconhecida")
        for _ in range(k):
            _, p = ler_var(b, p)
    return p


def _legado_ler(x, n):
    src, out, bsl4 = io.BytesIO(x), [], antigos()
    while n:
        tag, tam = bsl4.RECORD.unpack(bsl4.read_exact(src, bsl4.RECORD.size))
        largo = min(bsl4.MACRO if tag & bsl4.WIDE else bsl4.MICRO, n)
        if not 0 < tam <= largo:
            raise ValueError("registro inválido")
        out.append(bsl4._unpack(tag, bsl4.read_exact(src, tam), largo, False))
        if len(out[-1]) != largo:
            raise ValueError("registro inválido")
        n -= largo
    if src.read(1):
        raise ValueError("sobras no trecho legado")
    return b"".join(out)


def _trecho(b, p):
    """Bytes precedidos do tamanho."""
    m, p = ler_var(b, p)
    if p + m > len(b):
        raise ValueError("arquivo truncado")
    return b[p : p + m], p + m


def _somar(contas, **k):
    if contas is not None:
        for nome, v in k.items():
            contas[nome] = contas.get(nome, 0) + v


def _herdar(tarefa, modelo, transf, cod, n):
    """A mãe entrou antes na fila, então já está em execução: esperar por ela não trava as linhas."""
    tarefa.result()
    return N.transformar(N.expandir(cod, b"", n, modelo), transf, True)


def ler_no(b, p, limite, ex, nivel=0, contas=None, maes=None):
    """Lê o nó em p. Devolve tamanho de saída, função que entrega os bytes e fim do nó.

    As folhas são independentes e já ficam em execução. Os nós compostos só juntam no fim.
    `contas` acumula os bytes de programas e de resíduos. O que sobra é estrutura. `maes` é a lista em
    que os nós MAE deixam os modelos para os herdeiros seguintes do mesmo nó de partes.
    """
    if nivel > 12:
        raise ValueError("nós aninhados demais")
    tipo = b[p]
    p += 1
    if tipo == PARTES:
        k, p = ler_var(b, p)
        fs, total, maes = [], 0, []
        for _ in range(k):
            n, f, p = ler_no(b, p, limite - total, ex, nivel + 1, contas, maes)
            total += n
            fs.append(f)
        return total, lambda: b"".join(f() for f in fs), p
    guardar = None
    if tipo == MAE:
        tipo, guardar, p = b[p], N.Modelo(), p + 1
        if maes is None or tipo not in (MODELO, EMENDA):
            raise ValueError("mãe fora de lugar")
    n, p = ler_var(b, p)
    if n > limite:
        raise ValueError("saída acima do limite: aumente --limite se confia no arquivo")
    if tipo == CRU:
        if p + n > len(b):
            raise ValueError("arquivo truncado")
        _somar(contas, residuos=n)
        return n, lambda: b[p : p + n], p + n
    if tipo in (MODELO, EMENDA):
        ini, q = p, _pular_transf(b, p)
        transf, i, p = b[p:q], b[q] - 1, q + 1
        if i < 0 and tipo == MODELO:
            prog, p = _trecho(b, p)
        else:
            i, nivel = divmod(i, 3)
            if not 0 <= i < len(cat.PROGRAMAS):
                raise ValueError("programa desconhecido")
            par = {}
            for c in cat.letras(i):
                par[c], p = ler_var(b, p)
            tab, p = b[p], p + 1
            if tipo == MODELO:
                prog = programa(i, par, tab, nivel)
            else:
                ajustes = dict(taxa=b[p], queda=b[p + 1] & 7, duas=b[p + 1] >> 3)
                sel, p = _trecho(b, p + 2)
                k = b[p]
                extras, p = _trecho(b, p + 1)
                prog = programa(i, par, tab, nivel, (k, extras), sel, **ajustes)
        _somar(contas, programas=p - ini)
        cod, p = _trecho(b, p)
        _somar(contas, residuos=len(cod))
        tarefa = ex.submit(lambda: N.transformar(N.expandir(cod, prog, n, guardar=guardar), transf, True))
        if guardar:
            maes.append((tarefa, guardar, transf))
        return n, tarefa.result, p
    if tipo == HERDEIRO:
        atras, p = ler_var(b, p)
        if atras >= len(maes or ()):
            raise ValueError("herdeiro sem mãe")
        cod, p = _trecho(b, p)
        _somar(contas, residuos=len(cod))
        return n, ex.submit(_herdar, *maes[-1 - atras], cod, n).result, p
    if tipo == LEGADO:
        x, p = _trecho(b, p)
        _somar(contas, residuos=len(x))
        return n, ex.submit(_legado_ler, x, n).result, p
    if tipo == ROTEIRO:
        ini = p
        _, rot, p = ler_no(b, p, 4 * n + (1 << 16), ex, nivel + 1)
        _somar(contas, receitas=p - ini)
        k, p = ler_var(b, p)
        fluxos, livre = [], min(1100 * n + (1 << 16), TEXTOS)  # o deflate não passa de 1032 para 1
        for _ in range(k):
            m, f, p = ler_no(b, p, livre, ex, nivel + 1, contas)
            livre -= m
            fluxos.append(f)

        def juntar():
            out = remontar(rot(), [f() for f in fluxos], n, ex)
            if len(out) != n:
                raise ValueError("roteiro incoerente")
            return out

        return n, juntar, p
    if tipo == PNG:
        bp, p = ler_var(b, p)
        passo, p = ler_var(b, p)
        a, f, p = ler_no(b, p, n, ex, nivel + 1, contas)
        c, g, p = ler_no(b, p, n, ex, nivel + 1, contas)
        if a + c != n:
            raise ValueError("imagem incoerente")
        return n, lambda: N.transformar(f() + g(), N.montar_t([f"png {bp} {passo}"]), True), p
    raise ValueError("nó desconhecido")


# ---------------------------------------------------------------- roteiro: separar e remontar


def _idat(b, p):
    """Sequência de blocos IDAT a partir do tamanho do primeiro: dados, fim e tamanhos."""
    dados, tams = [], []
    while p + 12 <= len(b) and b[p + 4 : p + 8] == b"IDAT":
        n = int.from_bytes(b[p : p + 4], "big")
        x = b[p + 8 : p + 8 + n]
        if len(x) != n or zlib.crc32(b"IDAT" + x) != int.from_bytes(b[p + 8 + n : p + 12 + n], "big"):
            break
        dados.append(x)
        tams.append(n)
        p += 12 + n
    return b"".join(dados), p, tams


def _fim_idat(b, p):
    while b[p + 4 : p + 8] == b"IDAT":
        p += 12 + int.from_bytes(b[p : p + 4], "big")
    return p


def _fim_jpeg(b, p):
    """Fim da imagem que começa em p, pelos tamanhos dos segmentos, ou o próprio p."""
    q = p + 2
    while b[q : q + 1] == b"\xff" and q + 4 <= len(b):
        m = b[q + 1]
        if m == 0xD9:
            return q + 2
        q += 2 if 0xD0 <= m <= 0xD7 else 2 + int.from_bytes(b[q + 2 : q + 4], "big")
        if m == 0xDA:
            fim = re.compile(rb"\xff[^\x00\xd0-\xd7\xff]").search(b, q)
            if not fim:
                break
            q = fim.start()
    return p


def localizar(b, so_jpeg=False):
    """Início provável de imagens JPEG e fluxos deflate: (posição, tipo, janela, fim previsto).

    O fim só serve para escolher o que abrir adiantado. Sem previsão, é o próprio início."""
    achados = [(m.start(), "jpeg", 0, _fim_jpeg(b, m.start())) for m in re.finditer(rb"\xff\xd8\xff[\xc0-\xfe]", b)]
    if so_jpeg:
        return achados
    for m in re.finditer(rb"PK\x03\x04.{4}\x08\x00", b, re.S):
        p = m.start()
        if p + 30 <= len(b):
            q = p + 30 + int.from_bytes(b[p + 26 : p + 28], "little") + int.from_bytes(b[p + 28 : p + 30], "little")
            achados.append((q, "deflate", 15, q + int.from_bytes(b[p + 18 : p + 22], "little")))
    for m in re.finditer(rb"IDAT[\x08\x18\x28\x38\x48\x58\x68\x78]", b):
        p = m.start() - 4
        achados.append((p, "png", (m[0][4] >> 4) + 8, _fim_idat(b, p)))
    for m in re.finditer(rb"\x1f\x8b\x08[\x00\x08]", b):
        p = m.start() + 10
        if m[0][3] == 8:
            p = b.find(b"\0", p) + 1
        achados.append((p, "deflate", 15, p))
    for m in re.finditer(rb"[\x68\x78][\x01\x5e\x9c\xda]", b):
        if (m[0][0] << 8 | m[0][1]) % 31 == 0:
            achados.append((m.start() + 2, "deflate", (m[0][0] >> 4) + 8, m.start() + 2))
    return sorted(set(t for t in achados if 0 <= t[0] < len(b)))


def _abrir(b, achado, dica, linhas, faixa):
    """Tenta abrir um fluxo. Devolve bytes usados, instrução, texto, receita e dica da próxima, ou None."""
    ini, tipo, janela, _ = achado
    if tipo == "jpeg":
        r = N.abrir_jpeg(b, ini, linhas, faixa)
        # O cabeçalho vai para o resto, que o modelo geral ainda reduz: basta não crescer.
        return r and len(r[1]) + len(r[0]) // 2 < r[2] and (r[2], b"\3" + var(r[2]), r[1], r[0], dica)
    if tipo == "png":
        z, fim, tams = _idat(b, ini)
        if len(z) < 32:
            return None
        r = N.abrir_deflate(z, 2, janela, dica, linhas=linhas)
        if not r or r[2] + 6 != len(z) or z[-4:] != zlib.adler32(r[0]).to_bytes(4, "big"):
            return None
        igual = len(tams) > 1 and len(set(tams[:-1])) == 1 and 0 < tams[-1] <= tams[0]
        forma = var(0) if len(tams) == 1 else var(1) + var(tams[0]) if igual else var(len(tams)) + b"".join(map(var, tams))
        return fim - ini, b"\2" + z[:2] + forma, r[0], r[1], r[1][0] + 1
    r = N.abrir_deflate(b, ini, janela, dica, linhas=linhas)
    return r and (r[2], b"\1", r[0], r[1], r[1][0] + 1)


# Um pedaço do arquivo que não vai para o resto: onde começa e termina, a instrução antes e depois do número
# do grupo, o texto que vai para o grupo, o que deixa no resto e a dica de agrupamento.
Passo = namedtuple("Passo", "ini fim antes depois texto sobra dica")


def _tar(b):
    """Cabeçalhos de arquivos tar, com os zeros que completam o membro anterior: (início, tipo, 0, fim)."""
    out, livre = [], 0
    for m in re.finditer(rb"ustar[\0 ]", b):
        h = m.start() - 257
        if h < livre:
            continue
        r, v = h, []
        while (n := _membro(b, h)) is not None:
            v.append((r, "tar", 0, h + 512))
            r = h + 512 + n
            h = r + -n % 512
            if b[r:h].strip(b"\0"):
                r = h
        if v and b[h : h + 512] == bytes(512):
            v.append((r, "tar", 0, h + 512))
        if len(v) >= 4:
            out += v
            livre = v[-1][3]
    return out


def _membro(b, h):
    """Bytes que seguem o cabeçalho de tar em h, ou None se não há um ali."""
    x = b[h : h + 512]
    if x[257:262] != b"ustar" or len(x) < 512:
        return None
    try:
        if int(x[148:156].strip(b"\0 "), 8) != sum(x) - sum(x[148:156]) + 256:
            return None
        n = int.from_bytes(x[125:136], "big") if x[124] & 128 else int(x[124:136].strip(b"\0 ") or b"0", 8)
    except ValueError:
        return None
    return 0 if x[156:157] in b"123456" else n


def separar(b, ex, faixa, so_jpeg=False, vista=8, copias=(), soltos=True):
    """Tira do arquivo o que se descreve melhor à parte. Devolve passos, instrução final e resto, ou None.

    Os passos são fluxos que se refazem byte a byte, cabeçalhos de tar, sons e imagens cruas, se `soltos`, e
    `copias` de trechos distantes. Os
    próximos `vista` fluxos são abertos em paralelo, pulando os que ficam dentro de outro. A dica que cada
    um recebe só depende da ordem dos anteriores, e não do relógio nem do número de linhas: o resultado é
    sempre o mesmo.
    """
    achados, feitos = localizar(b, so_jpeg), {}
    if not so_jpeg:
        achados = sorted(achados + _tar(b) + (trechos(b) if soltos else []), key=lambda t: (t[0], t[1], t[3]))
    pesados = ate = 0  # os que se dividem por dentro repartem as linhas entre si
    for ini, tipo, _, fim in achados:
        if ini >= ate:
            pesados += tipo == "jpeg" or fim - ini >= PESADO
            ate = max(ini, fim)
    dentro = max(1, ex.linhas // max(1, min(vista, pesados)))
    comecos, usados = [c[0] for c in copias], {}

    def repetido(t):
        """Bytes do candidato que já estão, inteiros, em uma cópia. None se é preciso abri-lo."""
        c = bisect_right(comecos, t[0]) - 1
        if c < 0 or t[1] == "tar":
            return None
        a, n, d = copias[c]
        if t[1] == "trecho":
            return t[3] - t[0] if t[3] <= a + n else None
        u = usados.get(t[0] - d, 0)
        return u if max(t[3], t[0] + u) <= a + n and t[0] < a + n else None

    passos, p, dica, aberto, base = [], 0, 0, 0, None
    for k, t in enumerate(achados):
        ini, tipo, *_, fim = t
        if ini < p:
            continue
        if tipo == "tar":
            inst = 4 if base is not None and (base - ini) % 512 == fim - 512 - ini else 5
            if inst == 5 and ini + 512 != fim:
                continue
            base = fim if inst == 5 else base
            passos.append(Passo(ini, fim, bytes([inst]), b"", b[fim - 512 : fim], b"", "tar"))
            p = fim
            continue
        u = repetido(t)
        if u is not None:
            usados[ini] = u
            p = ini + u
            continue
        if tipo == "trecho":
            passos.append(Passo(ini, fim, b"\x08" + var(fim - ini), b"", b[ini:fim], b"", t[2]))
            p = fim
            continue
        n, ate = 0, p
        for j in range(k, len(achados)):
            if n == vista:
                break
            t = achados[j]
            if t[1] == "tar" or j > k and (t[0] < ate or repetido(t) is not None):
                continue
            if t[1] == "trecho":
                ate = t[3]
                continue
            n, ate = n + 1, max(t[0], t[3])
            if j not in feitos:
                feitos[j] = ex.submit(_abrir, b, t, dica, dentro, faixa)
        r = feitos.pop(k).result()
        if not r or aberto + len(r[2]) > TEXTOS // 2:
            continue
        usados[ini], inst, t, rec, dica = r
        aberto += len(t)
        p = ini + usados[ini]
        jpeg = tipo == "jpeg"
        grupo = "jpeg" if jpeg else _dica_png(b, ini) if tipo == "png" else None
        passos.append(Passo(ini, p, inst + var(len(t)), var(len(rec)) + (b"" if jpeg else rec), t, rec if jpeg else b"", grupo))
    for f in feitos.values():
        f.cancel()
    # Das cópias, vale o que não caiu dentro de um passo.
    furos, k = [], 0
    for a, n, d in copias:
        z = a + n
        while k < len(passos) and passos[k].fim <= a:
            k += 1
        for q in [*takewhile(lambda q: q.ini < z, islice(passos, k, None)), None]:
            n = (q.ini if q else z) - a
            if n > 0 and not eh_texto(b[a : a + min(n, 4096)]):
                n -= n % 48  # não desalinha registros, amostras nem pontos
            if n >= REPETE // 2:
                furos.append((a, n, d))
            a = max(a, q.fim) if q else z
    passos = sorted(passos + [Passo(a, a + n, b"\6" + var(n) + var(d), b"", None, b"", None) for a, n, d in furos])
    x, calculado = b, False
    if not so_jpeg:
        fluxos = {q.ini: _resumo(q.fim, q.texto) for q in passos if q.antes[0] == 1}
        imagens = {q.ini: q.fim for q in passos if q.antes[0] == 2}
        cabs = [(q.ini, q.fim - 512) for q in passos if q.dica == "tar"]
        prontos = [(q.ini, q.fim - 512 * (q.dica == "tar")) for q in passos]
        x = descontar(b, fluxos, imagens, cabs, furos, prontos, 1 if passos else 24)
        calculado = x is not None
        x = x or b
    if not passos and not calculado:
        return None
    resto, p = [], 0
    for q in passos:
        resto += [x[p : q.ini], q.sobra]
        p = q.fim
    resto.append(x[p:])
    if x is not b:
        passos = [q._replace(texto=x[q.fim - 512 : q.fim]) if q.dica == "tar" else q for q in passos]
    return passos, b"\7" if calculado else b"\0", b"".join(resto)


def roteiro(passos, donos, fim, n):
    """Instruções para remontar o arquivo de n bytes. `donos` traz o grupo de cada passo que tem texto."""
    rot, p, donos = bytearray(), 0, iter(donos)
    for q in passos:
        rot += var(q.ini - p) + q.antes + (b"" if q.texto is None else var(next(donos))) + q.depois
        p = q.fim
    return bytes(rot + var(n - p) + fim)


def _dica_png(b, ini):
    q = b.rfind(b"IHDR", max(0, ini - 65536), ini)
    if q < 0:
        return None
    larg, _, bits, cor, _, _, entre = struct.unpack(">IIBBBBB", b[q + 4 : q + 17])
    canais = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(cor, 0)
    if entre or not canais or not 0 < larg <= 1 << 20:
        return None
    return max(1, canais * bits // 8), (larg * canais * bits + 7) // 8 + 1, bits * canais


# ---------------------------------------------------------------- campos calculáveis
# CRC, somas, tamanhos e posições que um contêiner repete sobre si mesmo. O arquivo guarda só a diferença
# para o valor calculado, quase sempre zero. O leitor acha os campos pelas mesmas assinaturas e os completa
# na ordem em que os bytes de que dependem ficam prontos.


def _resumo(fim, t):
    return fim, zlib.crc32(t), zlib.adler32(t), len(t)


def _campos(x, fluxos, imagens, cabs):
    """Campos calculáveis: (posição em que se pode calcular, desempate, função dos bytes certos).

    A função devolve lugar e valor. `x` pode estar com os campos por completar: assinaturas, nomes e os
    tamanhos usados aqui não mudam."""
    out, locais, usados = [], {}, set()
    base, novo, verba = 0, True, 8 * len(x)

    def le(p, n):
        return int.from_bytes(x[p : p + n], "little")

    def por(pronto, funcao, *args, ordem=1):
        out.append((pronto, ordem, partial(funcao, *args)))

    for m in list(re.finditer(rb"PK\x03\x04|PK\x01\x02|\x89PNG\r\n\x1a\n", x)):
        h, tipo = m.start(), m[0][2]
        if tipo == 3 and h + 30 <= len(x):  # membro de um zip
            if novo:
                base, novo = h, False
            modo, metodo, nome = le(h + 6, 2), le(h + 8, 2), bytes(x[h + 30 : h + 30 + le(h + 26, 2)])
            q = h + 30 + le(h + 26, 2) + le(h + 28, 2)
            valor = None
            if metodo == 8 and q in fluxos:
                usados.add(q)
                e, crc, _, n = fluxos[q]
                valor = struct.pack("<III", crc, e - q & 0xFFFFFFFF, n & 0xFFFFFFFF)
                if not modo & 8:
                    por(e, _fixo, h + 14, valor)
                # Os números podem vir depois dos dados, com ou sem assinatura e com 4 ou 8 bytes cada tamanho.
                else:
                    p = e + 4 * (x[e : e + 4] == b"PK\7\x08")
                    for y in (valor, struct.pack("<IQQ", crc, e - q, n)):
                        if x[p + len(y) : p + len(y) + 2] == b"PK":
                            por(e, _fixo, p, y)
                            break
            elif metodo == 0 and not modo & 8:
                n = le(h + 18, 4)
                if 0 < n <= min(verba, len(x) - q):
                    verba -= n
                    por(q + n, _guardado, h, q, n)
            locais[nome] = h, valor
        elif tipo == 1 and h + 46 <= len(x):  # diretório do zip, que repete os números de cada membro
            novo = True
            nome = bytes(x[h + 46 : h + 46 + le(h + 28, 2)])
            if nome in locais:
                por(h, _diretorio, h, *locais[nome], base)
        elif m[0][0] == 0x89:  # blocos de um PNG
            p = h + 8
            while p + 12 <= len(x):
                if p in imagens:
                    p = imagens[p]
                    continue
                n = int.from_bytes(x[p : p + 4], "big")
                e = p + 8 + n
                if e + 4 > len(x) or n > verba or not x[p + 4 : p + 8].isalpha():
                    break
                verba -= n
                por(e, _bloco, p + 4, e)
                if x[p + 4 : p + 8] == b"IEND":
                    break
                p = e + 4
    for q, (e, crc, adler, n) in fluxos.items():
        if q in usados:
            continue
        g = x.rfind(b"\x1f\x8b\x08", max(0, q - 300), max(0, q - 7))
        if g >= 0 and (x[g + 3] == 0 and g + 10 == q or x[g + 3] == 8 and x.find(b"\0", g + 10) == q - 1):
            por(e, _fixo, e, struct.pack("<II", crc, n & 0xFFFFFFFF))
        elif q >= 2 and x[q - 2] & 15 == 8 and not x[q - 1] & 32 and (x[q - 2] << 8 | x[q - 1]) % 31 == 0:
            por(e, _fixo, e, adler.to_bytes(4, "big"))
    for i, (_, h) in enumerate(cabs):
        if x[h + 257 : h + 262] == b"ustar":
            fim = cabs[i + 1][0] if i + 1 < len(cabs) else h + 512
            if fim - h - 512 < 1 << 33 and i + 1 < len(cabs):
                por(fim, _fixo, h + 124, b"%011o" % (fim - h - 512))
            por(fim, _soma, h, ordem=2)
    return out


def _fixo(p, valor, y):
    return [(p, valor)]


def _guardado(h, q, n, y):
    """Membro de zip sem compressão."""
    with memoryview(y) as v:
        return [(h + 14, struct.pack("<I", zlib.crc32(v[q : q + n]))), (h + 22, struct.pack("<I", n))]


def _diretorio(h, local, valor, base, y):
    return [(h + 16, valor or bytes(y[local + 14 : local + 26])), (h + 42, struct.pack("<I", local - base & 0xFFFFFFFF))]


def _bloco(p, e, y):
    with memoryview(y) as v:
        return [(e, zlib.crc32(v[p:e]).to_bytes(4, "big"))]


def _soma(h, y):
    return [(h + 148, b"%06o" % (sum(y[h : h + 512]) - sum(y[h + 148 : h + 156]) + 256))]


def _aplicar(x, lugares, prontos):
    """Soma módulo 2 dos valores aos campos, menos aos que passam do fim ou tocam um trecho de `prontos`."""
    for p, v in lugares:
        z = p + len(v)
        k = bisect_right(prontos, (z - 1, len(x))) - 1
        if z <= len(x) and (k < 0 or prontos[k][1] <= p):
            x[p:z] = bytes(i ^ j for i, j in zip(x[p:z], v))


def completar(x, furos, campos, prontos):
    """Preenche as cópias e os campos, cada um quando os bytes de que depende estão certos.

    `prontos` são os trechos (início, fim) que o roteiro refaz sem o resto: fluxos, cópias e enchimentos."""
    for _, ordem, f in sorted([(f[0], 0, f) for f in furos] + campos, key=lambda t: t[:2]):
        if ordem:
            _aplicar(x, f(x), prontos)
            continue
        a, n, d = f
        for i in range(a, a + n, d):
            k = min(d, a + n - i)
            x[i : i + k] = x[i - d : i - d + k]


def descontar(b, fluxos, imagens, cabs, furos, prontos, minimo):
    """O arquivo com os campos trocados pela diferença, ou None se não compensa."""
    x = bytearray(b) if furos else b
    for a, n, _ in furos:
        x[a : a + n] = bytes(n)
    campos = _campos(x, fluxos, imagens, cabs)
    if not campos:
        return None
    y = bytearray(x)
    for *_, f in campos:
        _aplicar(y, f(b), prontos)
    if y.count(0) - x.count(0) < minimo:
        return None
    # O leitor só tem `y`. Uma assinatura formada por acaso dentro de um campo mudaria a lista dele.
    x = bytearray(y)
    completar(x, furos, _campos(x, fluxos, imagens, cabs), prontos)
    return bytes(y) if x == b else None


def _refazer(op, usado, t, rec, cab, tams, linhas):
    """Um fluxo de volta à forma original."""
    if op == 3:
        return N.fechar_jpeg(rec, t, usado, linhas)
    z = N.gerar_deflate(t, rec, linhas)
    if op == 1:
        return z
    z = cab + z + zlib.adler32(t).to_bytes(4, "big")
    if len(tams) < 2:
        passo = tams[0] if tams else len(z)
        tams = [min(passo, len(z) - i) for i in range(0, len(z), passo)]
    if sum(tams) != len(z):
        raise ValueError("blocos de tamanho inesperado")
    pedacos, i = [], 0
    for v in tams:
        pedacos.append(z[i : i + v])
        i += v
    return b"".join(len(x).to_bytes(4, "big") + b"IDAT" + x + zlib.crc32(b"IDAT" + x).to_bytes(4, "big") for x in pedacos)


def remontar(rot, fluxos, limite, ex):
    """Fluxo 0 é o resto. Os textos vêm concatenados nos demais, na ordem do roteiro."""
    resto, textos = fluxos[0], fluxos[1:]
    pos = [0] * len(textos)
    itens, p, q, copiado = [], 0, 0, 0
    while True:
        n, p = ler_var(rot, p)
        itens.append(resto[q : q + n])
        q += n
        op = rot[p]
        p += 1
        if op in (0, 7):
            break
        if op == 6:
            n, p = ler_var(rot, p)
            d, p = ler_var(rot, p)
            copiado += n
            if copiado > limite or not d:
                raise ValueError("cópia inválida")
            itens.append((op, n, d))
            continue
        cab, tams, usado, nt = b"", [], 0, 512
        if op == 2:
            cab, p = rot[p : p + 2], p + 2
            k, p = ler_var(rot, p)
            for _ in range(k):
                v, p = ler_var(rot, p)
                tams.append(v)
            if k == 1 and not tams[0]:
                raise ValueError("bloco vazio")
        elif op == 3:
            usado, p = ler_var(rot, p)
            if usado > limite:
                raise ValueError("roteiro excede o limite")
        elif op not in (1, 4, 5, 8):
            raise ValueError("instrução desconhecida")
        if op < 4 or op == 8:
            nt, p = ler_var(rot, p)
        g, p = ler_var(rot, p)
        t = textos[g][pos[g] : pos[g] + nt]
        pos[g] += nt
        if op > 3:
            itens.append((op, t))
            continue
        nr, p = ler_var(rot, p)
        if op == 3:  # o cabeçalho da imagem está no resto
            rec, q = resto[q : q + nr], q + nr
        else:
            rec, p = rot[p : p + nr], p + nr
        itens.append((op, usado, t, rec, cab, tams))
    if q != len(resto) or p != len(rot) or any(i != len(t) for i, t in zip(pos, textos)):
        raise ValueError("roteiro com sobras")
    dentro = max(1, ex.linhas // max(1, sum(x[0] == 3 or len(x[2]) >= 2 * PESADO for x in itens if type(x) is tuple and x[0] < 4)))
    itens = [(x[0], ex.submit(_refazer, *x, dentro), x[2]) if type(x) is tuple and x[0] < 4 else x for x in itens]
    out, n, base = [], 0, None
    abertos, imagens, cabs, furos, prontos = {}, {}, [], [], []
    for x in itens:
        if type(x) is not tuple:
            y = x
        elif x[0] == 6:
            if x[2] > n:
                raise ValueError("cópia de antes do começo")
            furos.append((n, x[1], x[2]))
            prontos.append((n, n + x[1]))
            y = bytes(x[1])
        elif x[0] == 8:
            y = x[1]
            prontos.append((n, n + len(y)))
        elif x[0] > 3:  # os cabeçalhos de um tar ficam a múltiplos de 512 bytes do primeiro
            base = n if x[0] == 5 else base
            if base is None:
                raise ValueError("tar sem começo")
            cabs.append((n, n + (base - n) % 512))
            prontos.append(cabs[-1])
            y = bytes((base - n) % 512) + x[1]
        else:
            y = x[1].result()
            prontos.append((n, n + len(y)))
            if x[0] == 1:
                abertos[n] = n + len(y), x[2]
            elif x[0] == 2:
                imagens[n] = n + len(y)
        out.append(y)
        n += len(y)
        if n > limite:
            raise ValueError("roteiro excede o limite")
    out = b"".join(out)
    if op == 0 and not furos:
        return out
    out = bytearray(out)
    completar(out, furos, _campos(out, {q: _resumo(*t) for q, t in abertos.items()}, imagens, cabs) if op == 7 else [], prontos)
    return bytes(out)


# ---------------------------------------------------------------- escolha do modelo


def entropia(x):
    c = np.bincount(x, minlength=256)
    c = c[c > 0]
    return float(-(c * np.log2(c / len(x))).sum() / max(1, len(x)))


def eh_texto(b):
    a = np.frombuffer(b[:65536], "u1")
    if not len(a):
        return False
    c = np.bincount(a, minlength=256)
    ruins = c[:9].sum() + c[14:32].sum() + c[127]
    return ruins * 50 < len(a) and c[32:127].sum() * 10 > len(a) * 3


def periodos(b, k=3):
    """Registros prováveis: excesso de igualdade à distância r. Herdado dos picos do lab16/17."""
    a = np.frombuffer(b[: 1 << 16], "u1")
    if len(a) < 256:
        return []
    base = float((np.bincount(a, minlength=256) / len(a)) @ (np.bincount(a, minlength=256) / len(a)))
    lags = [*range(1, min(65, len(a) // 4)), *peaks(b[: 1 << 16], False, 4), *peaks(b[: 1 << 16], True, 4)]
    pont = {}
    for r in dict.fromkeys(lags):
        if 1 < r < len(a) // 3:
            pont[r] = float((a[r:] == a[:-r]).mean()) - base
    out = []
    for r, v in sorted(pont.items(), key=lambda t: (-round(t[1], 3), t[0])):
        if v > 0.02 and not any(r % s == 0 and pont[s] > v * 0.85 for s in out):
            out.append(r)
        if len(out) == k:
            break
    return out


def linha_de(b, tipo="u1"):
    """Canais e comprimento das linhas de uma imagem crua ou de uma grade de números, ou None.

    A semelhança entre valores cai com a distância e volta a subir quando se chega ao ponto de cima. Um
    múltiplo da linha sobe quase igual, então vale o menor divisor que ainda sobe. Em uma cena inclinada
    o ponto mais parecido fica ao lado. O salto do fim de uma linha para o começo da outra desfaz a dúvida:
    ele só cai sempre na mesma coluna quando o comprimento é o certo.
    """
    w = int(tipo[-1])
    a = np.frombuffer(b[: len(b) // w * w], tipo)
    with np.errstate(all="ignore"):
        a = a[max(0, len(a) - (1 << 17)) // 2 :][: 1 << 17].astype("f8")
    n = len(a)
    if n < 1024 or not np.abs(a).max() < 1e60:
        return None
    if w > 1:  # cabeçalhos e sentinelas, lidos como números, encobririam o resto
        p, q = np.percentile(a, (1, 99))
        a = a.clip(2 * p - q, 2 * q - p)
    f = np.fft.rfft(a - a.mean(), 1 << (2 * n - 1).bit_length())
    r = np.fft.irfft(f.real**2 + f.imag**2)[: n // 3]
    if r[0] <= 0:
        return None
    r = r[1:] / r[0] * n / (n - np.arange(1, len(r)))  # r[d - 1] é a semelhança à distância d
    sobe = r - np.minimum.accumulate(r)
    s = int(sobe[31:].argmax()) + 32
    s = next(s // q for q in range(16, 0, -1) if s % q == 0 and s // q >= 32 and sobe[s // q - 1] >= 0.95 * sobe[s - 1])
    if sobe[s - 1] <= 0.5:
        return None
    c = int(r[:8].argmax()) + 1
    d = np.abs(a[c:] - a[:-c])
    d = np.minimum(d, 4 * d.mean())

    def alinhado(q):
        return d[: len(d) // q * q].reshape(-1, q).mean(0).max()

    q = max((q for q in range(s - 6 * c, s + 6 * c + 1, c) if q > 2 * c), key=alinhado)
    return c, q if alinhado(q) > 1.1 * alinhado(s) else s


def deslocados(b):
    """Padrões que voltam somados a uma constante: distâncias R e S, em uma ou duas pistas.

    R vem do começo do trecho e S do fim, para cobrir mudança de regime. A força é a fração de
    diferenças iguais à mais comum.
    """
    b = b[: 1 << 16]
    if len(b) < 2048:
        return []

    def modal(x, d):
        a = np.frombuffer(x, "u1")
        return float(np.bincount(a[d:] - a[:-d], minlength=256).max()) / (len(a) - d) if 0 < d < len(a) else 0.0

    def melhor(x):
        c = peaks(x, True, 2) + peaks(x, False, 1)
        f, d = max(((modal(x, d), -d) for d in c), default=(0.0, -1))
        # Um múltiplo do período acerta igual e demora mais a começar.
        return next((modal(x, -d // q), -d // q) for q in range(16, 0, -1) if -d % q == 0 and modal(x, -d // q) >= 0.9 * f)

    def juntar(x, y):
        """Duas leituras viram R e S. A mais fraca cede quando a outra explica o mesmo trecho."""
        (fr, r), (fs, s) = melhor(x), melhor(y)
        if modal(y, r) >= fs * 0.95:
            fs, s = modal(y, r), r
        if modal(x, s) >= fr * 0.95:
            fr, r = modal(x, s), s
        return fr, r, fs, s

    meio = len(b) // 2
    fr, r, fs, s = juntar(b[:meio], b[meio:])
    gr, p, gs, q = juntar(b[::2], b[1::2])
    # Duas pistas só quando cada uma, sozinha, é bem mais regular que o conjunto.
    if min(gr, gs) > 0.15 and gr + gs > 1.25 * (fr + fs):
        return [dict(C=2, R=2 * p, S=2 * q)]
    if max(fr, fs) <= 0.15:
        return []
    if min(fr, fs) <= 0.15:
        r = s = r if fr > fs else s
    return [dict(C=1, R=r, S=s)]


def _bytes_residuo(x, w, c, ordem):
    """Estimativa barata do custo por diferenças: entropia por plano, em bits por byte."""
    d = x[: len(x) // c * c].reshape(-1, c)
    for _ in range(ordem):
        d = np.diff(d, axis=0)
    z = ((d << 1) ^ (0 - (d >> (8 * w - 1)))).astype(f"<u{w}")
    p = z.reshape(-1).view("u1").reshape(-1, w)
    return sum(entropia(p[:, i]) for i in range(w)) / w


def numericos(b, k):
    """Leituras numéricas mais promissoras do trecho: (largura, canais, ordem inversa, diferenças)."""
    a = np.frombuffer(b[: (len(b) & ~127)][:1 << 16], "u1")
    if len(a) < 1024:
        return []
    ref = entropia(a)
    notas = []
    for w, canais in ((1, (1, 2, 3, 4)), (2, (1, 2, 3, 4, 6, 8)), (4, (1, 2, 3, 4)), (8, (1, 2, 3, 4))):
        for be in (0, 1) if w > 1 else (0,):
            x = a.view(f"{'>' if be else '<'}u{w}").astype(f"<u{w}")
            for c in canais:
                for ordem in (1, 2):
                    e = _bytes_residuo(x, w, c, ordem)
                    if e < ref - 0.15:
                        notas.append((e + 0.02 * c + 0.01 * ordem, w, c, be, ordem))
    return [n[1:] for n in sorted(notas)[:k]]


def resolver(linhas, m):
    """Solução de um sistema linear módulo 2^m, ou None. Cada linha traz os coeficientes e o valor."""
    mod, k = 1 << m, len(linhas[0]) - 1
    linhas, pivos = [list(x) for x in linhas], []
    for _ in range(k):
        # O pivô é o coeficiente com menos fatores 2, que divide todos os outros.
        val = [((x[j] & -x[j]).bit_length() or 99, i, j) for i, x in enumerate(linhas) for j in range(k) if x[j]]
        if not val:
            break
        v, i, j = min(val)
        p = linhas.pop(i)
        inv = pow(p[j] >> (v - 1), -1, mod)
        p = [x * inv % mod for x in p]
        for x in linhas:
            f = x[j] >> (v - 1)
            if f:
                x[:] = [(a - f * b) % mod for a, b in zip(x, p)]
        pivos.append((v - 1, j, p))
    if any(x[k] for x in linhas):
        return None
    sol = [0] * k
    for v, j, p in reversed(pivos):
        r = (p[k] - sum(p[q] * sol[q] for q in range(k) if q != j)) % mod
        if r & ((1 << v) - 1):
            return None
        sol[j] = r >> v
    return sol


def recorrencias(b, k=1):
    """Geradores lineares módulo 2^(8w): rampas, polinômios, congruenciais, somas de vizinhos.

    Resolve o sistema em poucas palavras e confere em milhares de outras. Aceita defeitos.
    """
    out = []
    for w in (1, 2, 4, 8):
        for be in (0, 1) if w > 1 else (0,):
            n = min(len(b) // w, 1 << 13)
            if n < 64:
                continue
            x = np.frombuffer(b[: n * w], f"{'>' if be else '<'}u{w}").astype("u8")
            mascara = np.uint64((1 << (8 * w)) - 1)
            for s in (1, 2, 3, 4):
                for ordem in (1, 2, 3):
                    achou = 0
                    for ini in (n // 2, n // 5, 4 * n // 5, n // 3):
                        i = range(max(ini, ordem * s), max(ini, ordem * s) + ordem + 4)
                        if i[-1] >= n:
                            continue
                        sol = resolver([[1, *(int(x[j - q * s]) for q in range(1, ordem + 1)), int(x[j])] for j in i], 8 * w)
                        if sol is None or not any(sol[1:]):
                            continue
                        c, *a = sol
                        p = np.full(n - ordem * s, c, "u8")
                        for q, v in enumerate(a, 1):
                            p += np.uint64(v) * x[(ordem - q) * s : n - q * s]
                        achou = float((p & mascara == x[ordem * s :]).mean())
                        if achou > 0.3:
                            t = (("troca %d" % w,) if be else ()) + (f"linear {w} {s} {c} " + " ".join(map(str, a)), f"dobra {w}", f"troca {w}")
                            out.append((round(-achou, 3), ordem * s * w, w * s, t if w > 1 else t[:-1], dict(W=w, C=s, S=w * s)))
                            break
                    if achou > 0.3:
                        break
    unicos = []
    for *_, t, par in sorted(out, key=lambda o: o[:3]):
        if len(unicos) < k:
            unicos.append((t, par))
    return unicos


def decimais(b):
    """Pontos flutuantes que são decimais curtos: passos que os levam a inteiros, ou nada."""
    for w in (8, 4):
        for be in (0, 1):
            with np.errstate(all="ignore"):
                a = np.frombuffer(b[: (len(b) & ~7)][:1 << 14], f"{'>' if be else '<'}f{w}").astype("f8")
                a = a[np.isfinite(a) & (np.abs(a) < 1e9) & (np.abs(a) > 1e-6)]
                if len(a) * w * 5 < min(len(b), 1 << 14) or len(a) < 64:
                    continue
                for d in range(9 if w == 8 else 5):
                    k = np.round(a * 10.0**d)
                    q = (k / 10.0**d).astype(f"f{w}")
                    if ((q == a) & (np.abs(k) < (1 << (51 if w == 8 else 22)))).mean() > 0.6:
                        return ((f"troca {w}",) if be else ()) + (f"decimal {w} {d}",)
    return ()


def vizinhos(c, s):
    """Distâncias até os vizinhos já conhecidos em uma grade de c canais e linhas de s valores."""
    v = [c, s, s - c, s + c, 2 * c, 2 * s, *range(1, c), *(i * c for i in range(3, 13)), *(s + i * c for i in (-2, 2, -3, 3, -4, 4))]
    v += [*(2 * s + i * c for i in (-1, 1, -2, 2)), *(3 * s + i * c for i in (0, -1, 1)), 4 * s]
    return " ".join(map(str, list(dict.fromkeys(x for x in v if x > 0))[:32]))


def ols(w, tipo, c, esq, ordem=16):
    lags = list(dict.fromkeys([c * i for i in range(1, ordem // (1 + (c > 2)) + 1)] + list(range(1, min(2 * c, 12)))))[:32]
    return f"ols {w} {tipo} {c} {esq} " + " ".join(map(str, lags))


def _chave(t):
    """Planos de mesma chave gravam os mesmos bytes: o programa ignora os parâmetros que não usa."""
    return t[0], t[1], tuple(t[2][c] for c in cat.letras(t[1]))


def planos_de(b, dica, perfil, forma=False):
    """Pipelines candidatos: (transformações, programa, parâmetros). `forma` é o resultado de linha_de(b),
    se quem chama já o conhece."""
    I = cat.INDICE
    out = []

    def imagem(bp, s):
        viz = list(dict.fromkeys(v for v in (bp, s, s - bp, s + bp, 2 * bp, 2 * s, s - 2 * bp, s + 2 * bp, *range(1, bp)) if v > 0))
        return [((), I["pixel"], dict(B=bp, S=s)), ((f"ols 1 0 {bp} 2 " + " ".join(map(str, viz)),), I["residuo"], dict(W=1, C=bp, S=s))]

    if dica and dica[0] == "pixel":
        return [*imagem(*dica[1:]), ((), I["binario"], {})]
    if dica and dica[0] == "onda":
        w, c = dica[1:]
        t = 0 if w == 1 else 1
        return [((ols(w, t, c, e),), I["residuo"], dict(W=w, C=c, S=w * c)) for e in (1, 2)]
    forma = linha_de(b) if forma is False else forma
    if forma:
        out += imagem(*forma)
    if eh_texto(b):
        return [((), I["texto"], {}), *out]
    out.append(((), I["binario"], {}))
    codigo = b.count(b"\xe8") + b.count(b"\x48\x8b") + b.count(b"\x48\x8d")
    if codigo * 200 > len(b):
        out.append((("x86 1",), I["maquina"], {}))
    k = 3 if perfil == "maximo" else 2
    for r in periodos(b, k):
        out.append(((), I["registro"], dict(W=1 if r % 2 else 2 if r % 4 else 4, R=r)))
    for q in deslocados(b):
        out.append(((), I["periodo"], q))
    for t, par in recorrencias(b, k - 1):
        out.append((t, I["residuo"], par))
    formas = {}  # comprimento da linha de uma grade de números, em cada leitura
    for w, c, be, ordem in numericos(b, 2 * k):
        par, vira = dict(W=w, C=c, S=w * c), (f"troca {w}",) if be else ()
        for t in (0,) if w == 1 else (1,) if w == 2 else (1, 2):
            out.append(((*vira, ols(w, t, c, 2)), I["residuo"], par))
        out.append(((*vira, *[f"delta {w} {c}"] * ordem, f"dobra {w}", *([f"troca {w}"] if w > 1 else [])), I["residuo"], par))
        if w > 1:
            out.append(((), I["registro"], dict(W=w, R=w * c)))
            if (w, be) not in formas:
                real = linha_de(b, f"{'>' if be else '<'}f{w}") if w > 2 else None
                formas[w, be] = ([(1, forma[1] // w)] if forma and forma[1] % w == 0 else []) + ([(2, real[1])] if real else [])
            for t, s in formas[w, be]:  # cada número também tem vizinhos na linha de cima
                out.append(((*vira, f"ols {w} {t} {c} 3 {vizinhos(c, s)}"), I["residuo"], dict(W=w, C=c, S=w * s)))
    dec = decimais(b)
    if dec:
        w = int(dec[-1].split()[1])
        real = linha_de(b, f"{'>' if len(dec) > 1 else '<'}f{w}")
        for _, c, be, ordem in [n for n in numericos(N.transformar(b[: 1 << 16], N.montar_t(dec)), 40) if n[0] == w and not n[2]][:k]:
            par = dict(W=w, C=c, S=w * c)
            out.append(((*dec, *[f"delta {w} {c}"] * ordem, f"dobra {w}", f"troca {w}"), I["residuo"], par))
            out.append(((*dec, ols(w, 1, c, 2)), I["residuo"], par))
            if real:
                out.append(((*dec, f"ols {w} 1 {c} 3 {vizinhos(c, real[1])}"), I["residuo"], par | dict(S=w * real[1])))
        out += [((*dec, f"troca {w}"), I["registro"], dict(W=w, R=r)) for r in periodos(b, 1)]
    if perfil == "maximo":
        out.append(((), I["texto"], {}))
    unicos = {}
    for t in out:
        unicos.setdefault(_chave(t), t)
    return list(unicos.values())


def _codigo(b, transf, prog, guardar=None):
    """Código aritmético. A folga cobre dados que crescem; quem chama compara com o nó cru."""
    return N.comprimir(N.transformar(b, transf), prog, 2 * len(b) + 64, guardar=guardar)


def unidade(dica):
    """Menor trecho que mantém o alinhamento: um quadro de som ou uma linha de imagem."""
    if not dica:
        return 1 << 12
    return dica[2] if dica[0] == "pixel" else dica[1] * dica[2]


def preparar(b, perfil, dica, ex, diario, forma=False):
    """Planos que passaram na corrida e notas da última etapa. Dois vazios se o trecho é incompressível."""
    if len(b) >= 4096 and entropia(np.frombuffer(b, "u1")) > 7.999 and not dica:
        amostra = b[: 1 << 15]
        if N.comprimir(amostra, programa(cat.INDICE["binario"], {}, 12, 0), len(amostra) - 1) is None:
            diario.nota(etapa="cru", bytes=len(b), motivo="amostra incompressível")
            return [], []
    return corrida(b, planos_de(b, dica, perfil, forma), perfil, dica, ex, diario)


def inteiro(b, t, perfil, extenso=False, total=0, guardar=None):
    """Nó de um trecho com o plano t. `total` são os bytes que o modelo verá, contando um herdeiro."""
    tr, i, par = t
    nivel = NIVEL[perfil]
    tab = N.tabela(total or len(b), cat.contagens(i, nivel), perfil)
    transf, prog = N.montar_t(tr), programa(i, par, tab, nivel)
    cab = b"\0" + var(len(prog)) + prog if extenso else cabeca(i, nivel, par, tab)
    return no_modelo(len(b), transf, cab, _codigo(b, transf, prog, guardar))


def decidir(b, planos, perfil, ex, diario, extenso, total=0, guardar=None):
    """Codifica o trecho com cada plano. Devolve o menor nó, ou o nó cru, e o plano dele, ou None.

    `guardar` recebe o modelo no fim do trecho."""
    direto = guardar if len(planos) == 1 and (perfil != "maximo" or extenso) else None
    melhor, escolha, refazer = no_cru(b), None, None
    for no, t in zip(ex.map(lambda t: inteiro(b, t, perfil, extenso, total, direto), planos), planos):
        if len(no) < len(melhor):
            melhor, escolha = no, t
    if not escolha:
        return melhor, None
    if perfil == "maximo" and not extenso:
        melhor, refazer = emendar(b, melhor, escolha, ex, diario, total)
    if guardar and not direto:
        ex.submit(refazer or (lambda m: inteiro(b, escolha, perfil, extenso, total, m)), guardar).result()
    diario.nota(etapa="escolha", bytes=len(b), final=len(melhor), programa=cat.PROGRAMAS[escolha[1]]["nome"], transf=escolha[0], par=escolha[2])
    return melhor, escolha


def codificar(b, perfil, ex, diario, dica=None, extenso=False):
    """Melhor nó para um fluxo sem estrutura de contêiner."""
    if len(b) < 8:
        return no_cru(b)
    if len(b) > 2 * FATIA[perfil]:
        return fatiar(b, perfil, ex, diario, dica, extenso)
    return decidir(b, preparar(b, perfil, dica, ex, diario)[0], perfil, ex, diario, extenso)[0]


def fatiar(b, perfil, ex, diario, dica, extenso):
    """Divide um fluxo grande. Entre as fatias que aceitam o mesmo plano, a primeira ensina o modelo e as
    outras continuam dele em paralelo. As que não têm par ficam soltas."""
    passo = unidade(dica)
    m = max(FATIA[perfil] // passo, 1) * passo
    largo = max(m, -(-(len(b) - m) // (TRECHOS * passo)) * passo)
    c = [0, *range(m, len(b) - m // 4, largo), len(b)]
    with ThreadPoolExecutor(ex.linhas) as fora:
        formas = [None] * len(c) if dica else list(fora.map(lambda i, j: linha_de(b[i:j]), c, c[1:]))
        comum = max(Counter(filter(None, formas)).items(), key=lambda t: t[1], default=((0, 0), 0))[0]
        # Fatias de uma imagem só têm o mesmo plano se concordam no comprimento da linha.
        formas = [comum if f and f[0] == comum[0] and abs(f[1] - comum[1]) <= 6 * f[0] else f for f in formas]
        r = list(fora.map(lambda i, j, f: preparar(b[i:j], perfil, dica, ex, diario, f), c, c[1:], formas))
        conta, exemplo = Counter(), {}
        for i, j, (p, _) in zip(c, c[1:], r):
            if p:
                conta[_chave(p[0])] += j - i
                exemplo.setdefault(_chave(p[0]), p[0])
        # Um plano quase tão bom quanto o da fatia vale a troca: herdar rende mais que a diferença.
        serve = lambda k, q: any(_chave(t) == q and n <= r[k][1][0][0] * 1.02 for n, t in r[k][1])  # noqa: E731
        grupos, livres = [], set(range(len(r)))
        for q, _ in conta.most_common():
            donos = [k for k in sorted(livres) if serve(k, q)]
            par = exemplo[q][2]
            # Os cortes caem em múltiplos do registro: a posição dentro dele continua valendo nos herdeiros.
            junto = math.lcm(passo if dica else 1, 16, *(v for x, v in par.items() if x != "W"), par.get("W", 1) * par.get("C", 1))
            if len(donos) > 1 and junto <= m // 4:
                grupos.append((donos, exemplo[q], junto, N.Modelo()))
                livres -= set(donos)
        dono = {k: g for g, (donos, *_) in enumerate(grupos) for k in donos}
        for k in range(1, len(r)):
            if k in dono and k != grupos[dono[k]][0][0]:
                ini, junto = c[grupos[dono[k]][0][0]], grupos[dono[k]][2]
                c[k] = ini + (c[k] - ini) // junto * junto
        fila = []  # (início, fim, planos, papel, grupo)
        for k, (i, j) in enumerate(zip(c, c[1:])):
            if k not in dono:
                fila.append((i, j, r[k][0], "solta", None))
                continue
            donos, plano, junto, _ = grupos[dono[k]]
            fim = min(j, i + m // junto * junto) if k == donos[0] else i
            fila += [(i, fim, [plano], "mae", dono[k])] * (fim > i) + [(fim, j, [plano], "herdeiro", dono[k])] * (j > fim)
        ordem_maes = [g for *_, papel, g in fila if papel == "mae"]

        def solta(i, j, p, _):
            return decidir(b[i:j], p, perfil, ex, diario, extenso)[0]

        def ensinar(i, j, p, g):
            no, plano = decidir(b[i:j], p, perfil, ex, diario, extenso, j - i + largo, grupos[g][3])
            return (bytes([MAE]) + no if plano else no), plano

        def herdeiro(i, j, p, g):
            if not maes[g].result()[1]:
                return solta(i, j, p, g)
            x = N.transformar(b[i:j], N.montar_t(p[0][0]))
            cod = ex.submit(N.comprimir, x, b"", 2 * len(x) + 64, grupos[g][3]).result()
            # Quantas mães, já gravadas, vieram depois da que ele continua.
            atras = sum(maes[h].result()[1] is not None for h in ordem_maes[ordem_maes.index(g) + 1 :] if c[grupos[h][0][0]] < i)
            return min(bytes([HERDEIRO]) + var(j - i) + var(atras) + var(len(cod)) + cod, no_cru(b[i:j]), key=len)

        # As mães entram primeiro na fila: os herdeiros que as esperam nunca ocupam todas as linhas antes delas.
        maes = {g: fora.submit(ensinar, i, j, p, g) for i, j, p, papel, g in fila if papel == "mae"}
        nos = [maes[g] if papel == "mae" else fora.submit(solta, i, j, p, g) if papel == "solta" else None for i, j, p, papel, g in fila]
        nos = [fora.submit(herdeiro, i, j, p, g) if no is None else no for no, (i, j, p, _, g) in zip(nos, fila)]
        prontos = [f.result()[0] if papel == "mae" else f.result() for f, (*_, papel, _) in zip(nos, fila)]
    diario.nota(etapa="fatias", bytes=len(b), cortes=[i for i, *_ in fila], papeis=[x[3] for x in fila], grupos=[x[4] for x in fila])
    return bytes([PARTES]) + var(len(prontos)) + b"".join(prontos)


# Etapas da corrida: bytes da amostra, nível do programa, folga e quantidade máxima de sobreviventes.
CORRIDA = {
    "leve": ((1 << 14, 0, 1.06, 4), (3 << 14, 0, 1.0, 1)),
    "padrao": ((1 << 14, 0, 1.1, 6), (3 << 14, 1, 1.03, 3)),
    "maximo": ((1 << 15, 0, 1.25, 12), (3 << 15, 1, 1.04, 3)),
}


def amostra(b, n, passo, longe=0):
    """Dois ou três trechos espalhados por igual e alinhados: o plano tem de servir ao arquivo todo.

    Cada um cobre algumas voltas de `longe`, a maior distância que os planos usam."""
    k = 2 if n <= 1 << 15 else 3
    largo = max(1, max(n // k, min(4 * longe, 1 << 16)) // passo) * passo
    if len(b) <= max(n * 3 // 2, largo * k):
        return b
    centros = [(2 * i + 1) * len(b) // (2 * k) for i in range(k)]
    return b"".join(b[max(0, c - largo // 2) // passo * passo :][:largo] for c in centros)


def corrida(b, planos, perfil, dica, ex, diario):
    """Eliminação por etapas: muitos planos em poucos bytes, os melhores em mais.

    Devolve os planos que sobraram e as notas da última etapa, da melhor para a pior."""
    ultimas = [(0, t) for t in planos]
    for tam, nivel, folga, vagas in CORRIDA[perfil]:
        if len(planos) <= 1:
            break
        am = amostra(b, tam, unidade(dica), max(max(t[2].get("R", 0), t[2].get("S", 0)) for t in planos))

        def provar(t):
            tr, i, par = t
            return len(_codigo(am, N.montar_t(tr), programa(i, par, N.tabela(len(am), cat.contagens(i, nivel)), nivel)))

        notas = sorted(zip(ex.map(provar, planos), range(len(planos))))
        diario.nota(etapa="corrida", bytes=len(b), amostra=len(am), notas=[(n, cat.PROGRAMAS[planos[i][1]]["nome"], planos[i][0], planos[i][2]) for n, i in notas])
        ultimas = [(n, planos[i]) for n, i in notas]
        planos = [t for n, t in ultimas if n <= notas[0][0] * folga][:vagas]
    return planos, ultimas


def doadores(b, i, par):
    """Contextos candidatos para este arquivo: os do catálogo inteiro e as descobertas guardadas."""
    pars = [par]
    if "R" not in par:
        pars += [dict(W=1, R=r) for r in periodos(b, 3)]
    if "S" not in par:
        pars += deslocados(b)
    usados = {cat.instanciar(c, par) for c in cat.PROGRAMAS[i]["ctx"]}
    out = []
    for c in [*(c for p in cat.PROGRAMAS for c in p["ctx"]), *cat.DOADORES]:
        for q in pars:
            if set("".join(_chaves(c))) & set(cat.LETRAS) <= set(q):
                x = cat.instanciar(c, q)
                if x not in usados and x not in out:
                    out.append(x)
    return out


def _chaves(c):
    return re.findall(r"\{(.*?)\}", c)


def emendar(b, no, escolha, ex, diario, total=0, voltas=4):
    """Busca gulosa de contextos extras e ajustes. Só fica o que reduz o total, com a emenda incluída.

    Arquivos grandes são estudados em um trecho, e a emenda pronta é conferida no arquivo inteiro.
    Devolve o nó e, se ele mudou, a função que o refaz guardando o modelo."""
    if len(b) < 6000:
        return no, None
    tr, i, par = escolha
    transf = N.montar_t(tr)
    y = N.transformar(b, transf)
    banca = amostra(y, BANCA, par.get("S") or par.get("R") or 1 << 12)
    meio = max(0, (len(y) - (1 << 16)) // 2) & ~4095
    am = y[meio : meio + (1 << 16)]
    curta = am[len(am) // 3 :][: 1 << 14]
    nivel, nc = 2, cat.contagens(i, 2)
    base = cat.programa(i, nivel)
    puro, cheio = {k: base[k] for k in ("taxa", "queda", "duas")}, len(base["ctx"])
    fila, provas = doadores(y, i, par), 0

    def medir(x, extras, aj, guardar=None):
        e = (len(extras), N.contextos(extras))
        tab = N.tabela(total or len(x) if x is y else len(x), nc + N.contam(extras), "maximo")
        return N.comprimir(x, programa(i, par, tab, nivel, e, **aj), 2 * len(x) + 64, guardar=guardar), e, tab

    def provar(c):
        nonlocal provas
        provas += 1
        r = medir(banca, *c)
        return len(r[0]) + len(r[1][1]), c, r

    def ajudam(trecho, cs):
        nonlocal provas
        base = len(medir(trecho, extras, puro)[0])
        notas = sorted((len(m[0]), k) for k, m in enumerate(ex.map(lambda c: medir(trecho, [*extras, c], puro), cs)))
        provas += len(notas)
        return [cs[k] for n, k in notas if n < base]

    melhor, extras = provar(([], puro)), []
    for _ in range(voltas):
        cabem = N.CONTEXTOS - cheio - len(extras)
        if cabem < 1:
            break
        # Triagem de todos em 16 KB e desempate dos melhores em 64 KB. Na volta seguinte só
        # concorrem os que ainda ajudavam nesta.
        fila = ajudam(curta, fila)
        bons = ajudam(am, fila[:16])[: min(4, cabem)]
        if not bons:
            break
        novo = min(ex.map(provar, [([*extras, *bons[: k + 1]], puro) for k in range(len(bons))]), key=lambda r: r[0])
        ganho = melhor[0] - novo[0]
        if ganho <= 0:
            break
        melhor, extras = novo, novo[1][0]
        fila = [c for c in fila if c not in extras]
        if ganho * 1000 < melhor[0]:
            break
    t, q = puro["taxa"], puro["queda"]
    mudas = [dict(taxa=max(2, t * 5 // 8)), dict(taxa=min(32, t * 8 // 5 + 1)), *(dict(queda=v) for v in (q - 1, q + 1) if 0 <= v < 8), dict(duas=1 - puro["duas"])]
    for _ in range(2):
        aj = melhor[1][1]
        novos = list(ex.map(provar, [(extras, aj | m) for m in mudas]))
        ordem = sorted(range(len(novos)), key=lambda k: novos[k][0])
        if novos[ordem[0]][0] >= melhor[0]:
            break
        melhor = novos[ordem[0]]
        # Segunda volta: as outras mudanças que também ajudaram, agora somadas à melhor.
        mudas = [mudas[k] for k in ordem[1:] if novos[k][0] < melhor[0] * 1.002 and not set(mudas[k]) <= set(mudas[ordem[0]])]
        if not mudas:
            break
    extras, aj = melhor[1]
    novo = no
    if extras or aj != puro:
        cod, e, tab = melhor[2] if banca is y else ex.submit(medir, y, extras, aj).result()
        novo = no_emenda(len(b), transf, cabeca(i, nivel, par, tab), cod, e, b"", aj)
    diario.nota(etapa="emenda", bytes=len(b), provas=provas, extras=extras, ajustes=aj, antes=len(no), final=len(novo))
    return (novo, lambda modelo: medir(y, extras, aj, modelo)) if len(novo) < len(no) else (no, None)


def regimes(b, bloco=1 << 15):
    """Trechos vizinhos com a mesma leitura. Só interessa quando texto, números e o resto se misturam."""
    if len(b) < 4 * bloco:
        return None
    bloco *= -(-len(b) // (bloco * 512))

    def rotulo(x):
        x = x[(len(x) - (1 << 13)) // 2 & ~127 :][: 1 << 13] if len(x) > 1 << 13 else x
        if eh_texto(x):
            return "texto"
        n = numericos(x, 1)
        # Diferença grande entre a leitura numérica e a direta indica amostras ou contadores.
        if n and _bytes_residuo(np.frombuffer(x[: len(x) & ~127], f"{'>' if n[0][2] else '<'}u{n[0][0]}").astype(f"<u{n[0][0]}"), n[0][0], n[0][1], n[0][3]) < 0.6 * entropia(np.frombuffer(x, "u1")):
            return "numero"
        return "outro"

    rot = [rotulo(b[i : i + bloco]) for i in range(0, len(b), bloco)]
    if len(b) % bloco < bloco // 4:
        rot[-1] = rot[-2]
    partes = []
    for i, r in enumerate(rot):
        if partes and partes[-1][2] == r:
            partes[-1][1] = i + 1
        else:
            partes.append([i, i + 1, r])
    # Um bloco isolado entre dois trechos iguais não paga a troca de modelo.
    juntas = []
    for q in partes:
        if juntas and (q[1] - q[0] == 1 and q[2] != "numero" or juntas[-1][2] == q[2]):
            juntas[-1][1] = q[1]
        else:
            juntas.append(q)
    if not 1 < len(juntas) <= 64:
        return None
    return [(i * bloco, min(j * bloco, len(b)), None) for i, j, _ in juntas]


def promete(b, partes, perfil, ex):
    """Estimativa, em amostras das partes maiores, de quanto rende um plano para cada uma em vez de um só."""
    maiores = sorted(partes, key=lambda t: t[0] - t[1])[:8]
    ams = [amostra(b[i:j], 1 << 14, 1 << 12) for i, j, _ in maiores]

    def custo(k, t):
        tr, i, par = t
        return len(_codigo(ams[k], N.montar_t(tr), programa(i, par, N.tabela(len(ams[k]), cat.contagens(i, 0)), 0))) / len(ams[k]) * (maiores[k][1] - maiores[k][0])

    proprios = [planos_de(a, None, perfil) for a in ams]
    notas = list(ex.map(lambda kt: custo(*kt), [(k, t) for k, ts in enumerate(proprios) for t in ts]))
    it = iter(notas)
    melhores = [min(((next(it), n) for n in range(len(ts)))) for ts in proprios]
    finalistas = list({_chave(ts[n]): ts[n] for ts, (_, n) in zip(proprios, melhores)}.values())
    grade = list(ex.map(lambda kt: custo(*kt), [(k, t) for t in finalistas for k in range(len(ams))]))
    um_so = min(sum(grade[n * len(ams) :][: len(ams)]) for n in range(len(finalistas)))
    return 1 - sum(n for n, _ in melhores) / max(um_so, 1)


def cortes(b, a=0):
    """Cabeçalho conhecido na posição a: diz onde começam os dados e como lê-los. Os cortes vão até o fim."""
    if b[a : a + 4] == b"RIFF" and b[a + 8 : a + 12] == b"WAVE":
        p, fmt = a + 12, None
        while p + 8 <= len(b):
            n = int.from_bytes(b[p + 4 : p + 8], "little")
            if b[p : p + 4] == b"fmt " and n >= 16 and p + 24 <= len(b):
                fmt = struct.unpack_from("<HHIIHH", b, p + 8)
            if b[p : p + 4] == b"data" and fmt and fmt[0] in (1, 0xFFFE) and fmt[5] in (8, 16, 24, 32) and 0 < fmt[1] <= 8:
                q = min(len(b), p + 8 + n)
                w = fmt[5] // 8
                q -= (q - p - 8) % (w * fmt[1])
                return [(a, p + 8, None), (p + 8, q, ("onda", w, fmt[1])), (q, len(b), None)]
            p += 8 + n + (n & 1)
    if b[a : a + 2] == b"BM" and len(b) > a + 54:
        ini, larg, alt, bits, comp = *struct.unpack_from("<I", b, a + 10), *struct.unpack_from("<ii", b, a + 18), *struct.unpack_from("<HI", b, a + 28)
        if comp in (0, 3) and bits in (8, 24, 32) and 0 < larg < 1 << 20 and 26 < ini < len(b) - a:
            passo = (larg * bits + 31) // 32 * 4
            q = len(b) if a == 0 else min(len(b), a + ini + passo * abs(alt))
            return [(a, a + ini, None), (a + ini, q, ("pixel", bits // 8, passo)), (q, len(b), None)]
    if b[a : a + 6] == b"\x93NUMPY":
        ini = a + 10 + int.from_bytes(b[a + 8 : a + 10], "little")
        return [(a, ini, None), (ini, len(b), None)]
    return None


def trechos(b):
    """Sons e imagens sem compressão no meio de outros dados: (início, tipo, dica, fim)."""
    out, livre, conta = [], 0, Counter()
    marcas = (rb"RIFF.{4}WAVE", rb"\x28\0\0\0.{8}\x01\0[\x08\x18\x20]\0\0\0\0\0")
    for m in sorted((m for x in marcas for m in re.finditer(x, b, re.S)), key=lambda m: m.start()):
        if m.start() < livre:
            continue
        if m[0][:1] == b"R":
            c = cortes(b, m.start())
            if not c:
                continue
            _, (i, j, dica), _ = c
        else:
            i, j, dica = _dib(b, m.start())
        if j - i >= MINIMO:
            out.append((i, "trecho", dica, j))
            conta[dica] += j - i
            livre = j
    # Um grupo pequeno não paga o próprio modelo.
    return [t for t in out if conta[t[2]] >= GRUPO]


def _dib(b, p):
    """Pontos de uma imagem do Windows com cabeçalho em p, solta ou em um ícone: (início, fim, dica)."""
    if len(b) < p + 40:
        return p, p, None
    larg, alt, _, bits, _, tam, _, _, cores = struct.unpack_from("<iiHHIIiiI", b, p + 4)
    passo = (larg * bits + 31) // 32 * 4
    i = p + 40 + 4 * (cores or 256 if bits == 8 else 0)
    if not 0 < larg < 1 << 16 or not 0 < abs(alt) < 1 << 16 or cores > 256:
        return p, p, None
    # Num ícone a altura conta duas vezes, pelos pontos e pela máscara de transparência.
    j = i + passo * (larg if alt == 2 * larg and larg % 4 == 0 and tam != passo * alt else abs(alt))
    return (i, j, ("pixel", bits // 8, passo)) if j <= len(b) else (p, p, None)


def no_de(b, perfil, ex, diario, extenso=False, nivel=0, so_jpeg=False):
    """Escolhe entre separar fluxos, partir por cabeçalho ou modelar direto."""
    if not b:
        return no_cru(b)
    c = cortes(b)
    if nivel < 2 or so_jpeg:
        # Trechos que se repetem longe cairiam em fatias que não se enxergam.
        copias = N.repeticoes(b, REPETE, LONGE) if len(b) > 2 * FATIA[perfil] and not c and not so_jpeg else []
        # Um som ou uma imagem sozinhos se dividem por `cortes`, que dispensa o roteiro.
        s = separar(b, ex, FAIXA[perfil], so_jpeg, copias=copias, soltos=not c or c[-1][1] - c[-1][0] >= 4096)
        if s:
            return _no_roteiro(b, *s, perfil, ex, diario, extenso, nivel)
    if c:
        return _partes(b, c, perfil, ex, diario, extenso)
    r = regimes(b)
    # Um arquivo pequeno ocupa uma linha: a outra leitura cabe nas que sobram. Num grande, que já é
    # dividido em fatias com planos próprios, ela dobraria o tempo.
    if not r or len(b) > 2 * FATIA[perfil] and promete(b, r, perfil, ex) < PARTIR:
        return codificar(b, perfil, ex, diario, None, extenso)
    junto, partido = _juntos(ex, lambda: codificar(b, perfil, ex, diario, None, extenso), lambda: _partes(b, r, perfil, ex, diario, extenso))
    diario.nota(etapa="regimes", cortes=[i for i, *_ in r], inteiro=len(junto), partido=len(partido))
    return min(junto, partido, key=len)


def _juntos(ex, *tarefas):
    """Resultados na ordem. As tarefas só esperam pelas do núcleo, que rodam em `ex` e não esperam por ninguém."""
    with ThreadPoolExecutor(min(len(tarefas), ex.linhas)) as fora:
        return list(fora.map(lambda f: f(), tarefas))


def _partes(b, c, perfil, ex, diario, extenso):
    nos = _juntos(ex, *(partial(codificar, b[i:j], perfil, ex, diario, d, extenso) for i, j, d in c if j > i))
    return bytes([PARTES]) + var(len(nos)) + b"".join(nos)


def agrupar(passos):
    """Grupo de cada passo com texto e os grupos, como [dica, [textos]]. Cada grupo tem os próprios modelos."""
    # Imagens pequenas da mesma forma dividem um grupo, desde que a primeira linha não dependa da de cima,
    # que passaria a ser a última da imagem anterior.
    familias = Counter()

    def familia(q):
        junta = q.antes[0] == 2 and q.dica and q.fim - q.ini < PEQUENA and q.texto[:1] < b"\2" and len(q.texto) % q.dica[1] == 0
        return ("png", *q.dica) if junta else None

    for q in passos:
        familias[familia(q)] += len(q.texto or b"")
    grupos, donos, por_classe = [], [], {}
    for q in passos:
        if q.texto is None:
            continue
        ch, dica = familia(q), None
        if ch and familias[ch] >= 4096:
            dica = ch
        elif q.antes[0] == 8:
            ch = dica = q.dica
        elif type(q.dica) is tuple and len(q.texto) >= 4096 and len(q.texto) % q.dica[1] == 0:
            ch, dica = ("só", len(grupos)), ("png", *q.dica)
        elif q.dica in ("jpeg", "tar"):
            ch, dica = q.dica, (q.dica,)
        else:
            ch = "texto" if eh_texto(q.texto) else "outro"
        if ch not in por_classe:
            por_classe[ch] = len(grupos)
            grupos.append([dica, []])
        donos.append(por_classe[ch])
        grupos[por_classe[ch]][1].append(q.texto)
    return donos, grupos


def _no_roteiro(b, passos, fim, resto, perfil, ex, diario, extenso, nivel):
    donos, grupos = agrupar(passos)
    novo = roteiro(passos, donos, fim, len(b))
    fechado = sum(q.fim - q.ini for q in passos if q.texto is not None)
    tipos = Counter(q.antes[0] for q in passos)
    diario.nota(etapa="roteiro", bytes=len(b), passos=dict(tipos), texto=sum(len(q.texto or b"") for q in passos), resto=len(resto), roteiro=len(novo), grupos=len(grupos))
    if len(novo) > 4 * len(b):
        return codificar(b, perfil, ex, diario, None, extenso)

    def grupo(dica, ts):
        t = b"".join(ts)
        if dica == ("jpeg",):
            return no_cru(t)
        if dica == ("tar",):
            return codificar(t, perfil, ex, diario, None, extenso)
        if dica and dica[0] in ("onda", "pixel"):
            return codificar(t, perfil, ex, diario, dica, extenso)
        if dica:
            return _no_png(t, dica, perfil, ex, diario, extenso)
        return no_de(t, perfil, ex, diario, extenso, nivel + 1)

    # Cabeçalhos de JPEG costumam trazer uma miniatura, também JPEG.
    fixo = partial(no_de, resto, perfil, ex, diario, extenso, 2, nivel < 2 and tipos[3] > 0)
    inst, *nos = _juntos(ex, partial(codificar, novo, "padrao", ex, diario, None, extenso), fixo, *(partial(grupo, *g) for g in grupos))
    no = bytes([ROTEIRO]) + var(len(b)) + inst + var(len(nos)) + b"".join(nos)
    # Sem abrir os fluxos, eles entrariam quase inteiros na conta: só compara quando isso não basta para perder.
    if perfil == "maximo" and len(no) > fechado * 0.95 or len(no) > len(b) * 0.97:
        direto = codificar(b, perfil, ex, diario, None, extenso)
        if len(direto) < len(no):
            return direto
    return no


def _no_png(t, dica, perfil, ex, diario, extenso):
    """Linhas filtradas: tira o filtro quando há oito bits por canal e compara com a forma direta."""
    _, bp, passo, bits = dica
    n = len(t) // passo
    # Com menos de oito bits por ponto a forma direta às vezes ganha. Com oito ou mais, nunca ganhou.
    opcoes = [codificar(t, perfil, ex, diario, None, extenso)] if bits < 8 else []
    y = N.transformar(t, N.montar_t([f"png {bp} {passo}"]))
    if y != t or n == 0:
        # O nó desfaz o filtro PNG por fora: partes = tipos de filtro e pontos.
        filtros, pontos = y[:n], y[n:]
        a = codificar(filtros, "padrao", ex, diario, None, extenso)
        c = codificar(pontos, perfil, ex, diario, ("pixel", bp, passo - 1), extenso)
        opcoes.append(bytes([PNG]) + var(len(t)) + var(bp) + var(passo) + a + c)
    if not opcoes:
        opcoes = [codificar(t, perfil, ex, diario, None, extenso)]
    return min(opcoes, key=len)


# ---------------------------------------------------------------- arquivo


def _legado(b):
    out, src, falta, bsl4 = io.BytesIO(), io.BytesIO(b), len(b), antigos()
    while falta:
        raw = src.read(min(bsl4.MACRO, falta))
        out.write(bsl4._pack(raw, False, True, True))
        falta -= len(raw)
    x = out.getvalue()
    return bytes([LEGADO]) + var(len(b)) + var(len(x)) + x


def encode(b, perfil="padrao", diario=None, extenso=False, linhas=LINHAS):
    if perfil not in PERFIS:
        raise ValueError("perfil desconhecido")
    diario = Diario() if diario is None else diario
    if perfil == "rapido":
        corpo = _legado(b) if b else no_cru(b)
    else:
        with Equipe(linhas) as ex:
            corpo = no_de(b, perfil, ex, diario, extenso)
    corpo = min(corpo, no_cru(b), key=len)
    return MAGIA + sha256(b).digest()[:RESUMO] + corpo


def decode(blob, limite=LIMITE, linhas=LINHAS):
    if blob[:4] != MAGIA:
        return antigos().decode(blob, limit=limite)
    try:
        with Equipe(linhas) as ex:
            _, f, p = ler_no(blob, 4 + RESUMO, limite, ex)
            if p != len(blob):
                raise ValueError("bytes excedentes")
            out = f()
    except (IndexError, struct.error) as e:
        raise ValueError("arquivo truncado ou inválido") from e
    except MemoryError as e:
        raise ValueError("o arquivo pede mais memória do que há") from e
    if sha256(out).digest()[:RESUMO] != blob[4 : 4 + RESUMO]:
        raise ValueError("falha na integridade")
    return out


def contabilidade(blob):
    """Decomposição do tamanho final: identificação, integridade, programas, receitas, resíduos e estrutura."""
    c = dict(identificacao=len(MAGIA), integridade=RESUMO, programas=0, receitas=0, residuos=0)
    with Equipe(LINHAS) as ex:
        ler_no(blob, 4 + RESUMO, LIMITE, ex, contas=c)
    return c | {"estrutura": len(blob) - sum(c.values())}


def processar(entrada, saida, *, extrair=False, perfil="padrao", extenso=False, limite=LIMITE, linhas=LINHAS, diario=None):
    """Publica o resultado só depois de conferido, sem sobrescrever e sem deixar arquivo pela metade."""
    if os.path.lexists(saida):
        raise FileExistsError(f"destino já existe — {saida}")
    if not stat.S_ISREG(entrada.stat().st_mode):
        raise ValueError("é preciso um arquivo regular")
    dados = entrada.read_bytes()
    if extrair:
        pronto = decode(dados, limite, linhas)
    else:
        pronto = encode(dados, perfil, diario, extenso, linhas)
        if decode(pronto, max(1, len(dados)), linhas) != dados:
            raise ValueError("a conferência falhou, nada foi gravado")
    fd, tmp = tempfile.mkstemp(prefix=".bsl-", dir=saida.absolute().parent)
    try:
        with os.fdopen(fd, "wb") as dst:
            dst.write(pronto)
        # O nome final aparece de uma vez e nunca substitui um arquivo. No Windows, renomear já recusa
        # destino existente e funciona em discos sem links, como pendrives.
        (os.rename if os.name == "nt" else os.link)(tmp, saida)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return len(dados), len(pronto)


def main():
    ap = argparse.ArgumentParser(description="BSL5 experimental: compactação sem perdas por programas.")
    sub = ap.add_subparsers(dest="acao", required=True)
    c = sub.add_parser("compactar", help="grava BSL5, confere a volta e só então publica")
    c.add_argument("--perfil", choices=PERFIS, default="padrao", help="rapido (Zstandard), leve (programas curtos), padrao ou maximo (busca por arquivo)")
    c.add_argument("--autossuficiente", action="store_true", help="grava os programas por extenso, sem depender do catálogo")
    c.add_argument("--diario", type=Path, help="grava as decisões do codificador em JSON")
    x = sub.add_parser("extrair", help="lê BSL2, BSL3, BSL4 e BSL5")
    x.add_argument("--limite", type=int, default=LIMITE, help="máximo de bytes de saída (padrão 1 GiB)")
    for q in (c, x):
        q.add_argument("--linhas", type=int, default=LINHAS, help=f"tarefas simultâneas (padrão {LINHAS})")
        q.add_argument("entrada", type=Path)
        q.add_argument("saida", type=Path)
    a = sub.add_parser("automatico", help="decide pela extensão do arquivo")
    a.add_argument("entrada", type=Path)
    args = ap.parse_args()
    extrair = args.acao == "extrair"
    if args.acao == "automatico":
        extrair = args.entrada.suffix.lower() in (".bsl", ".bsl2", ".bsl3", ".bsl4", ".bsl5")
        args.saida = Path(f"{args.entrada}{'.restaurado' if extrair else '.bsl5'}")
    destino, diario = getattr(args, "diario", None), Diario()
    try:
        if destino and os.path.lexists(destino):
            raise FileExistsError(f"destino já existe — {destino}")
        antes, depois = processar(
            args.entrada, args.saida, extrair=extrair, perfil=getattr(args, "perfil", "padrao"),
            extenso=getattr(args, "autossuficiente", False), limite=getattr(args, "limite", LIMITE),
            linhas=max(1, getattr(args, "linhas", LINHAS)), diario=diario,
        )  # fmt: skip
        if destino:
            destino.write_text(json.dumps(diario, ensure_ascii=False, indent=1), encoding="utf8")
    except (ValueError, OSError, MemoryError) as e:
        ap.error(str(e) or "faltou memória: tente --linhas 1")
    print(f"{antes} -> {depois} bytes | verificado | {args.saida}")
    if not extrair and antes > LIMITE:
        print(f"Para extrair este arquivo use: extrair --limite {antes}")


if __name__ == "__main__":
    main()
