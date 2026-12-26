"""Estresse: monta entradas estranhas ao acaso, confere a volta e depois estraga os arquivos prontos.

Uso: stress_bsl5.py SEMENTE SEGUNDOS [PERFIS]
A volta tem de ser exata e o arquivo crescer no máximo 26 bytes. De um arquivo estragado só pode sair
o original ou ValueError. Um caso que falha fica gravado na pasta temporária do sistema.
"""

import gzip
import io
import random
import struct
import sys
import tarfile
import tempfile
import time
import traceback
import warnings
import zipfile
import zlib
from pathlib import Path

import numpy as np
import test_bsl5 as T
from test_bsl5 import bsl5, bsl_max

FATIAS, REPETE, LONGE = dict(bsl5.FATIA), bsl5.REPETE, bsl5.LONGE
CANAIS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}


class Gerador:
    """Peças de dados e de formatos conhecidos, inclusive com cabeçalhos mentirosos."""

    def __init__(self, semente):
        self.r, self.g = random.Random(semente), np.random.default_rng(semente)
        self.pecas = [getattr(self, k) for k in sorted(dir(self)) if k.startswith("p_")]

    def peca(self, n):
        return self.r.choice(self.pecas)(n)

    def entrada(self, tamanhos, quantas):
        ps = []
        for _ in range(self.r.choice(quantas)):  # às vezes um pedaço anterior volta, inteiro ou não
            ps.append(self.r.choice(ps)[self.r.choice((0, 0, 7)) :] if len(ps) > 1 and self.r.random() < 0.3 else self.peca(self.r.choice(tamanhos)))
        b = b"".join(ps)
        return b[self.r.randrange(1, 9) :] if self.r.random() < 0.3 else b

    def p_acaso(self, n):
        return self.r.randbytes(n)

    def p_constante(self, n):
        return bytes([self.r.randrange(256)]) * n

    def p_texto(self, n):
        i = self.r.randrange(len(T.TEXTO))
        return (T.TEXTO[i:] + T.TEXTO)[:n]

    def p_repetido(self, n):
        m = self.r.randbytes(self.r.choice((1, 2, 3, 5, 7, 16, 24, 100, 701, 4000, 9001)))
        return (m * (n // len(m) + 1))[:n]

    def p_rampa(self, n):
        t = self.r.choice(("<u2", ">u2", "<u4", ">u4", "<i8", ">i8"))
        return (self.r.randrange(1 << 32) + np.arange(n) * self.r.randrange(1 << 16)).astype(t).tobytes()[:n]

    def p_passeio(self, n):
        t = self.r.choice(("<i2", ">i2", "<i4", ">i4", "<f4", ">f4", "<f8", ">f8"))
        return np.cumsum(self.g.normal(0, self.r.choice((1, 30, 900)), n)).astype(t).tobytes()[:n]

    def p_absurdos(self, n):
        t = self.r.choice(("<i2", "<i4", ">i4", "<f4", ">f4", "<f8", ">f8"))
        x = np.cumsum(self.g.normal(0, self.r.choice((0.1, 3, 40)), n)).round(self.r.randrange(3)).astype(t)
        ruins = (-9999, 0, 30000) if t[1] == "i" else (np.nan, np.inf, -np.inf, -0.0, 1e38, -9999, 5e-324)
        for _ in range(self.r.randrange(12) if n else 0):
            i = self.r.randrange(n)
            x[i : i + self.r.choice((1, 1, 2, 3, 50))] = self.r.choice(ruins)
        if self.r.random() < 0.3:
            x[n // 2 :] += self.r.choice((100, 9000))
        return x.tobytes()[:n]

    def p_grade(self, n):
        t, c, w = self.r.choice(("u1", "u1", "<u2", ">u2", "<i4", "<f4", "<f8")), self.r.choice((1, 1, 3, 4)), self.r.randrange(3, 200)
        y, x = np.mgrid[: n // (c * w) + 1, :w]
        z = 110 + 60 * np.sin(x / self.r.uniform(3, 40) + y / self.r.uniform(3, 40)) + self.g.normal(0, self.r.choice((0.3, 4)), x.shape)
        a = (z[..., None] * self.g.uniform(0.6, 1, c) * (1 if t == "u1" else 100)).astype(t)
        a.reshape(-1)[self.g.integers(0, a.size, self.r.randrange(4))] = 0
        return a.tobytes()[:n]

    def p_intercalado(self, n):
        a, b, m = self.peca(n), self.peca(n), self.r.choice((700, 4096, 5000, 8192))
        return b"".join(a[i : i + m] + b[i : i + m] for i in range(0, n, m))

    def p_decimal(self, n):
        return np.round(np.cumsum(self.g.normal(0, 3, n)), self.r.randrange(6)).astype(self.r.choice(("<f4", "<f8", ">f8"))).tobytes()[:n]

    def p_registros(self, n):
        w = self.r.randrange(1, 60)
        a = self.g.integers(0, self.r.choice((2, 9, 250)), (n // w + 1, w)).astype("u1")
        a[:, self.r.randrange(w)] = np.arange(len(a)) & 255
        return a.tobytes()[:n]

    def p_tabela(self, n):
        return "".join(f"{i};{self.r.randrange(9999)};{self.r.choice('abc')}\n" for i in range(n // 8 + 1)).encode()[:n]

    def p_maquina(self, n):
        return bytes(self.r.choices((0, 0xE8, 0x48, 0x8B, 5, 255, 15, 0x85, 0xC3), k=n))

    def p_furado(self, n):
        x = bytearray(self.peca(n))
        for _ in range(self.r.randrange(20) if x else 0):
            x[self.r.randrange(len(x))] = self.r.randrange(256)
        return bytes(x)

    def p_jpeg(self, n):
        return self.r.choice(list(T.JPEGS.values()))[: n if self.r.random() < 0.2 else None]

    def p_onda(self, n):
        return T.onda(self.r.randrange(1, 9), self.r.randrange(1, n // 8 + 2))

    def p_riff(self, n):
        fmt = struct.pack("<IHHIIHH", 16, self.r.choice((1, 3, 0xFFFE)), self.r.randrange(10), 44100, 0, 0, self.r.choice((8, 16, 24, 32, 12)))
        return b"RIFF" + struct.pack("<I", n) + b"WAVEfmt " + fmt + b"data" + struct.pack("<I", self.r.choice((n, n // 2, 1 << 31))) + self.peca(n)

    def p_bmp(self, n):
        w, h, bits = self.r.randrange(1, 99), self.r.randrange(1, 70), self.r.choice((1, 4, 8, 16, 24, 32))
        tam = (w * bits + 31) // 32 * 4 * h
        info = struct.pack("<IiiHHIIiiII", 40, w, self.r.choice((h, -h)), 1, bits, self.r.choice((0, 0, 3, 1)), 0, 0, 0, 0, 0)
        return b"BM" + struct.pack("<IHHI", 54 + tam, 0, 0, 54) + info + self.peca(tam)[:tam]

    def p_dib(self, n):
        w, h, c = self.r.choice((self.r.randrange(1, 99), 16, 32, 48)), self.r.randrange(1, 70), self.r.choice((1, 3, 4))
        x = bytearray(T.dib(w, h, c, self.r.random() < 0.5))
        if self.r.random() < 0.3:  # cabeçalho mentiroso
            x[self.r.randrange(4, 40)] = self.r.randrange(256)
        return bytes(x[: n if self.r.random() < 0.2 else None])

    def p_npy(self, n):
        return b"\x93NUMPY\1\0" + struct.pack("<H", self.r.randrange(300)) + self.peca(n)

    def p_png(self, n):
        return T.png(self.r.randrange(1, 80), self.r.randrange(1, 60), self.r.choice((1, 3, 4)), self.r.choice((1, 17, 700, 8192)))[: n if self.r.random() < 0.2 else None]

    def p_png_estranho(self, n):
        bits, cor = self.r.choice((1, 2, 4, 8, 16)), self.r.choice(list(CANAIS))
        if self.r.random() < 0.6:
            w, h = self.r.randrange(1, 120), self.r.randrange(1, 90)
            passo = (w * bits * CANAIS[cor] + 7) // 8
            x = (self.peca(passo * h) + bytes(passo * h))[: passo * h]
            x = b"".join(bytes([self.r.choice((0, 1, 2, 3, 4, self.r.randrange(256)))]) + x[i * passo :][:passo] for i in range(h))
        else:
            x, w, h = self.peca(n), max(1, self.r.choice((1, 2, n, n - 1, 1 << 31, 1 << 24))), self.r.randrange(1, 99)

        def bloco(t, d):
            return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))

        cab = struct.pack(">IIBBBBB", w, h, bits, cor, 0, 0, self.r.random() < 0.1)
        return b"\x89PNG\r\n\x1a\n" + bloco(b"IHDR", cab) + bloco(b"IDAT", zlib.compress(x, self.r.randrange(1, 10)))

    def p_gzip(self, n):
        return gzip.compress(self.peca(n), self.r.randrange(1, 10), mtime=0)

    def p_deflate(self, n):
        c = zlib.compressobj(self.r.randrange(10), 8, self.r.choice((-15, 15, 31, -9, 12, -12)), self.r.randrange(1, 10), self.r.randrange(5))
        return c.compress(self.peca(n)) + c.flush()

    def membros(self, n):
        ms = [self.peca(n // 3) for _ in range(self.r.randrange(1, 9))]
        ms += self.r.choices(ms, k=self.r.randrange(3))
        ms = [m[: -self.r.randrange(1, 9)] if self.r.random() < 0.2 else m for m in ms]
        return [(self.r.choice(("a", "pasta/b", "x" * 120)) + str(self.r.randrange(9)), m) for m in ms]

    def p_zip(self, n):
        s, corrente = io.BytesIO(), self.r.random() < 0.3
        alvo = type("Corrente", (io.RawIOBase,), {"writable": lambda _: True, "write": lambda _, b: s.write(b)})() if corrente else s
        with warnings.catch_warnings(), zipfile.ZipFile(alvo, "w") as z:
            warnings.simplefilter("ignore")  # nomes repetidos são de propósito
            for nome, m in self.membros(n):
                z.writestr(nome, m, self.r.choice((0, 8)))
        return s.getvalue()

    def p_tar(self, n):
        s = io.BytesIO()
        with tarfile.open(fileobj=s, mode="w", format=self.r.choice((tarfile.USTAR_FORMAT, tarfile.GNU_FORMAT, tarfile.PAX_FORMAT))) as t:
            for nome, m in self.membros(n):
                i = tarfile.TarInfo(nome)
                i.size, i.mtime, i.type = len(m), self.r.randrange(1 << 31), self.r.choice((b"0", b"0", b"0", b"5"))
                try:
                    t.addfile(i, io.BytesIO(m))
                except ValueError:  # nome longo demais para o formato
                    pass
        return s.getvalue()[: None if self.r.random() < 0.8 else self.r.randrange(9000)]

    def estragar(self, c):
        r, x, k = self.r, bytearray(c), self.r.randrange(6)
        i, j, t = r.randrange(len(x)), r.randrange(len(x)), r.choice((1, 2, 9, 40))
        if k == 0:
            for _ in range(r.choice((1, 2, 8))):
                x[r.randrange(len(x))] = r.randrange(256)
        elif k == 1:
            del x[i : i + t]
        elif k == 2:
            x[i:i] = r.randbytes(t)
        elif k == 3:
            del x[i:]
        elif k == 4:  # o começo concentra a estrutura
            x[r.randrange(4, min(len(x), 60))] = r.choice((0, 1, 127, 128, 255, r.randrange(256)))
        else:
            x[i : i + t] = x[j : j + t]
        return bytes(x)


def main():
    semente, segundos = int(sys.argv[1]), float(sys.argv[2])
    perfis = sys.argv[3].split(",") if len(sys.argv) > 3 else ["rapido", "leve", "padrao"]
    g, r = Gerador(semente), random.Random(semente + 1)
    fim, casos, danos, recusas, falhas = time.time() + segundos, 0, 0, 0, 0

    def falhou(que, dados):
        nonlocal falhas
        falhas += 1
        nome = Path(tempfile.gettempdir()) / f"bsl5-falha-{semente}-{casos}-{danos}.bin"
        nome.write_bytes(dados)
        print("FALHA", que, nome)
        traceback.print_exc(limit=-3)

    while time.time() < fim and falhas < 4:
        b = g.entrada((0, 1, 3, 40, 700, 4096, 9000, 33000), (1, 1, 2, 3, 5))
        perfil, extenso = r.choice(perfis), r.random() < 0.2
        # Fatias pequenas exercitam a herança do modelo sem precisar de arquivos grandes.
        curtas = r.random() < 0.5
        bsl5.FATIA.update(dict.fromkeys(FATIAS, r.choice((1 << 12, 5000, 1 << 13, 1 << 15))) if curtas else FATIAS)
        bsl5.REPETE, bsl5.LONGE = (r.choice((300, 700)), r.choice((0, 900, 9000))) if curtas else (REPETE, LONGE)
        casos += 1
        try:
            c = bsl5.encode(b, perfil, None, extenso, r.choice((1, 2, 5)))
            assert bsl5.decode(c, max(1, len(b)), r.choice((1, 2, 5))) == b, "volta diferente"
            assert len(c) <= len(b) + 26, "cresceu demais"
        except Exception as e:
            falhou((perfil, extenso, dict(bsl5.FATIA), repr(e)), b)
            continue
        if r.random() < 0.1:
            c = bsl_max.encode(b)
        for _ in range(20):
            x = g.estragar(c)
            danos += 1
            try:
                if bsl5.decode(x, 1 << 22, r.choice((1, 4))) != b:
                    falhou("saída errada sem erro", x)
            except ValueError:
                recusas += 1
            except Exception as e:
                falhou(repr(e), x)
    print(f"semente {semente}: {casos} entradas, {danos} arquivos estragados, {recusas} recusados, {falhas} falhas")
    raise SystemExit(falhas > 0)


if __name__ == "__main__":
    main()
