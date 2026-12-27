"""Testes do BSL5. Uso, em compression/: python -B -X utf8 -m unittest test_bsl5"""

import base64
import gzip
import io
import json
import os
import random
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
import zlib
from hashlib import sha256
from pathlib import Path


RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "compression"))

import bsl5  # noqa: E402
import bsl_max  # noqa: E402
import catalogo  # noqa: E402
import nucleo as N  # noqa: E402
import numpy as np  # noqa: E402

R = random.Random(20260)
G = np.random.default_rng(20260)
TEXTO = (RAIZ / "compression" / "bsl5.py").read_bytes()
# Imagens sintéticas gravadas pelo Pillow: sequenciais, progressivas, com reinícios, cinza e CMYK.
JPEGS = {k: base64.b64decode(v) for k, v in json.loads(Path(__file__).with_name("jpeg_amostras.json").read_text("utf8")).items()}


def png(larg, alt, canais, blocos=8192, tom=0, ruido=5):
    y, x = np.mgrid[0:alt, 0:larg]
    a = np.stack([(x * (k + 1) + y * 2 + tom + G.integers(0, ruido, x.shape)) & 255 for k in range(canais)], -1).astype("u1")
    linhas = b"".join(b"\1" + (l.astype("i2") - np.vstack([np.zeros((1, canais), "i2"), l[:-1].astype("i2")])).astype("u1").tobytes() for l in a)
    z = zlib.compress(linhas, 6)
    pedaco = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
    cab = struct.pack(">IIBBBBB", larg, alt, 8, {1: 0, 3: 2, 4: 6}[canais], 0, 0, 0)
    return b"\x89PNG\r\n\x1a\n" + pedaco(b"IHDR", cab) + b"".join(pedaco(b"IDAT", z[i : i + blocos]) for i in range(0, len(z), blocos)) + pedaco(b"IEND", b"")


def onda(canais, n=9000):
    t = np.arange(n)[:, None]
    a = (8000 * np.sin(t / 30 + np.arange(canais)) + G.normal(0, 40, (n, canais))).astype("<i2").tobytes()
    return b"RIFF" + struct.pack("<I", 36 + len(a)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, canais, 44100, 88200 * canais, 2 * canais, 16) + b"data" + struct.pack("<I", len(a)) + a


def dib(larg, alt, canais, icone=False):
    """Imagem crua do Windows, sem os 14 bytes que só um arquivo BMP tem. Num ícone, a altura conta duas vezes."""
    passo = (larg * canais + 3) // 4 * 4
    y, x = np.mgrid[0:alt, 0:passo]
    a = (90 + 60 * np.sin(x / 40) + 3 * y + 25 * (x % canais) + G.integers(0, 3, x.shape)).astype("u1").tobytes()
    cab = struct.pack("<IiiHHIIiiII", 40, larg, alt * (1 + icone), 1, 8 * canais, 0, 0, 0, 0, 0, 0)
    return cab + (bytes(range(256)) * 4 if canais == 1 else b"") + a + bytes((larg + 31) // 32 * 4 * alt * icone)


def pacote():
    s = io.BytesIO()
    with zipfile.ZipFile(s, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("a.py", TEXTO)
        z.writestr("b.bin", G.normal(0, 9, 9000).astype("i1").tobytes())
        z.writestr(zipfile.ZipInfo("c.txt"), b"guardado sem compactar")
    return s.getvalue()


def fotos():
    """Várias imagens seguidas, de tamanhos diferentes, com e sem compactação por cima."""
    s = io.BytesIO()
    with zipfile.ZipFile(s, "w") as z:
        for k, (nome, b) in enumerate(JPEGS.items()):
            z.writestr(f"{nome}.jpg", b, (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)[k % 2])
            z.writestr(f"{k}.png", png(30 + k, 20, 3))
    return s.getvalue()


def com_miniatura(b, mini):
    """Uma imagem JPEG dentro do cabeçalho de outra, como fazem as câmeras."""
    return b[:2] + b"\xff\xe1" + struct.pack(">H", len(mini) + 8) + b"Exif\0\0" + mini + b[2:]


def imagem_sorteada(larg, alt, molde="sequencial 420", semente=1):
    """JPEG sequencial válido com coeficientes ao acaso e o cabeçalho de outra imagem."""
    r, cab = random.Random(semente), bytearray(N.abrir_jpeg(JPEGS[molde])[0])
    p, cods, comps, intervalo = 2, {}, {}, 0
    while cab[p + 1] != 0xDA:
        m, n = cab[p + 1], int.from_bytes(cab[p + 2 : p + 4], "big")
        s = cab[p + 4 : p + 2 + n]
        if m == 0xC0:
            cab[p + 5 : p + 9] = struct.pack(">HH", alt, larg)
            comps = {s[6 + 3 * i]: (s[7 + 3 * i] >> 4, s[7 + 3 * i] & 15) for i in range(s[5])}
        elif m == 0xDD:
            intervalo = int.from_bytes(s, "big")
        elif m == 0xC4:
            while s:
                c, i, t = 0, 17, {}
                for tam in range(1, 17):
                    for _ in range(s[tam]):
                        t[s[i]] = f"{c:0{tam}b}"
                        c, i = c + 1, i + 1
                    c *= 2
                cods[s[0]], s = t, s[i:]
        p += 2 + n
    s = cab[p + 5 : -2]
    ordem = [(s[2 * i], s[2 * i + 1] >> 4, 16 | s[2 * i + 1] & 15) for i in range(cab[p + 4])]
    if len(ordem) == 1:
        comps = {k: (1, 1) for k in comps}
    hm, vm = (max(c[i] for c in comps.values()) for i in (0, 1))
    mcus = -(-larg // (8 * hm)) * -(-alt // (8 * vm))
    sinal = lambda v, n: f"{v if v > 0 else v + (1 << n) - 1:0{n}b}" if n else ""  # noqa: E731
    cod, bits, preds, reinicio = bytearray(), [], dict.fromkeys(comps, 0), 0

    def despejar():
        x = "".join(bits)
        x += "1" * (-len(x) % 8)
        cod.extend((int(x, 2).to_bytes(len(x) // 8, "big") if x else b"").replace(b"\xff", b"\xff\0"))
        bits.clear()

    for m in range(mcus):
        if intervalo and m and m % intervalo == 0:
            despejar()
            cod.extend((0xFF, 0xD0 + reinicio))
            reinicio, preds = (reinicio + 1) % 8, dict.fromkeys(comps, 0)
        for c, dc, ac in ordem:
            for _ in range(comps[c][0] * comps[c][1]):
                novo = r.choice((preds[c], r.randint(-9, 9), r.randint(-1023, 1023)))
                d, preds[c] = novo - preds[c], novo
                bits.append(cods[dc][d.bit_length()] + sinal(d, d.bit_length()))
                ant = 0
                for k in sorted(r.sample(range(1, 64), r.choice((0, 0, 1, 3, 9, 63 if larg < 99 else 20)))):
                    v = r.choice((-1, 1)) * r.choice((1, 1, 2, r.randint(1, 1023)))
                    bits.append(cods[ac][0xF0] * ((k - ant - 1) // 16) + cods[ac][(k - ant - 1) % 16 << 4 | v.bit_length()] + sinal(v, v.bit_length()))
                    ant = k
                if ant < 63:
                    bits.append(cods[ac][0])
    despejar()
    return bytes(cab[:-2] + cod + cab[-2:])


def amostras():
    t = np.arange(9000)
    yield "vazio", b""
    for n in (1, 2, 7, 8, 9, 127, 128, 255, 4095, 4096, 4097):
        yield f"acaso{n}", R.randbytes(n)
        yield f"zeros{n}", bytes(n)
    yield "acaso grande", R.randbytes(90000)
    yield "texto", TEXTO
    yield "rampa", (t * 77).astype("<u2").tobytes()
    yield "polinômio", (3 * t**3 - 5 * t * t + 11).astype(">i8").tobytes()
    yield "decimais", np.round(np.cumsum(G.normal(0, 1, 9000)), 2).astype("<f8").tobytes()
    yield "floats", np.cumsum(G.normal(0, 1, 9000)).astype("<f4").tobytes()
    yield "contador", np.cumsum(G.integers(90, 110, 9000)).astype("<i8").tobytes()
    molde = R.randbytes(1500)
    yield "período somado", bytes((molde[i % 1500] + 7 * (i // 1500)) & 255 for i in range(40000))
    yield "duas pistas", bytes(v for i in range(20000) for v in ((molde[i % 701] + 3 * (i // 701)) & 255, (molde[i % 1200] + 91 * (i // 1200)) & 255))
    yield "som", onda(2)
    yield "imagem", png(97, 61, 3)
    yield "imagem cinza", png(160, 90, 1, 700)
    yield "zip", pacote()
    yield "gzip", gzip.compress(TEXTO, 9, mtime=0)
    yield "gzip dentro de zeros", bytes(5000) + gzip.compress(TEXTO, 6, mtime=0) + R.randbytes(300)
    yield "regimes", TEXTO * 3 + np.cumsum(G.normal(0, 30, 80000)).astype("<i2").tobytes() + R.randbytes(40000)
    yield "falso zip", b"PK\x03\x04" + bytes(4) + b"\x08\x00" + bytes(16) + b"\x03\x00\x00\x00abc" + R.randbytes(500)
    yield "jpeg", JPEGS["sequencial 420"]
    yield "jpeg progressivo entre lixo", R.randbytes(700) + JPEGS["progressiva 444"] + b"fim" * 40 + JPEGS["reinicios"][:900]
    yield "jpeg com miniatura", com_miniatura(JPEGS["qualidade 100"], JPEGS["cinza"])
    yield "falso png", b"IDAT\x78\x9c" + R.randbytes(400) + b"\x1f\x8b\x08\x08" + R.randbytes(50)


class Ida(unittest.TestCase):
    def test_volta_exata_em_todos_os_perfis(self):
        for nome, b in amostras():
            for perfil in ("rapido", "leve", "padrao"):
                with self.subTest(nome=nome, perfil=perfil):
                    c = bsl5.encode(b, perfil)
                    self.assertEqual(bsl5.decode(c), b)
                    self.assertLessEqual(len(c), len(b) + 26)

    def test_maximo_e_autossuficiente(self):
        for nome, b in (("texto", TEXTO[:30000]), ("som", onda(1, 5000)), ("imagem", png(64, 64, 4)), ("zip", pacote())):
            with self.subTest(nome=nome):
                p, m, a = bsl5.encode(b), bsl5.encode(b, "maximo"), bsl5.encode(b, extenso=True)
                self.assertEqual((bsl5.decode(m), bsl5.decode(a)), (b, b))
                self.assertLessEqual(len(m), len(p))

    def test_emenda_respeita_o_limite_de_contextos(self):
        """Mesmo que todo contexto extra pareça ajudar, a busca para no máximo que o núcleo aceita."""
        verdadeira, maior = N.comprimir, []

        def otimista(b, prog, *a, **k):
            maior.append(prog[0])
            c = verdadeira(b, prog, *a, **k)
            return c[: max(1, len(c) - 9 * prog[0])]

        with bsl5.Equipe(8) as ex:
            for i, p in enumerate(catalogo.PROGRAMAS):
                b, par = TEXTO[:6500], dict(W=2, C=2, R=12, B=3, S=300)
                N.comprimir = otimista
                try:
                    bsl5.emendar(b, bsl5.no_cru(b), ((), i, par), ex, bsl5.Diario(), voltas=12)
                finally:
                    N.comprimir = verdadeira
                self.assertEqual(max(maior), N.CONTEXTOS, p["nome"])
                maior.clear()

    def test_mesmos_bytes_em_qualquer_paralelismo(self):
        for nome, b in (("texto", TEXTO), ("pacote", pacote()), ("fotos", fotos()), ("mistura", TEXTO * 3 + onda(2) + R.randbytes(40000))):
            with self.subTest(nome=nome):
                c = bsl5.encode(b, linhas=1)
                self.assertEqual(c, bsl5.encode(b, linhas=8))
                self.assertEqual((bsl5.decode(c, linhas=1), bsl5.decode(c, linhas=8)), (b, b))

    def test_fatias(self):
        """Fatias pequenas o bastante para que arquivos de teste tenham mãe, herdeiros e fatias soltas."""
        registros = b"".join(struct.pack("<IHBf", 1000 + 3 * i, i % 700, i % 5, i % 90 / 4) for i in range(6000))
        casos = {
            "texto": TEXTO, "som": onda(3, 12000), "imagem": png(150, 150, 3), "registros de 11 bytes": registros,
            "planos diferentes": TEXTO + registros + bytes(30000) + R.randbytes(50000) + registros + TEXTO,
            "mãe no meio": R.randbytes(60000) + registros * 2, "constante": bytes(200000), "repetido": R.randbytes(5000) * 20 + R.randbytes(700),
        }  # fmt: skip
        antes, papeis = dict(bsl5.FATIA), set()
        try:
            bsl5.FATIA.update(leve=1 << 13, padrao=1 << 14, maximo=1 << 14)
            for nome, b in casos.items():
                for perfil in ("leve", "padrao", "maximo") if nome == "som" else ("leve", "padrao"):
                    for extenso in (False, True) if nome == "texto" else (False,):
                        with self.subTest(nome=nome, perfil=perfil, extenso=extenso):
                            d = bsl5.Diario()
                            c = bsl5.encode(b, perfil, d, extenso, linhas=8)
                            self.assertEqual((bsl5.decode(c), bsl5.decode(c, linhas=1)), (b, b))
                            self.assertEqual(bsl5.encode(b, perfil, None, extenso, linhas=1), c)
                            self.assertLessEqual(len(c), len(b) + 26)
                            papeis.update(p for x in d if x["etapa"] == "fatias" for p in x["papeis"])
                            for _ in range(4):  # estragos dentro de mães e herdeiros
                                x = bytearray(c)
                                x[R.randrange(20, len(x))] ^= 1 << R.randrange(8)
                                try:
                                    self.assertEqual(bsl5.decode(bytes(x), 1 << 20), b)
                                except ValueError:
                                    pass
        finally:
            bsl5.FATIA.update(antes)
        self.assertEqual(papeis, {"mae", "herdeiro", "solta"})

    def test_cada_plano_tem_sua_mae(self):
        """Texto e registros intercalados: cada herdeiro continua da mãe do seu plano, e não da última."""
        k = 1 << 15
        texto = (TEXTO * 4)[: 5 * k]
        registros = b"".join(struct.pack("<IHBBIf", 1000 + 3 * i, i % 700, i % 5, 7, i * i % 9973, i % 90 / 4) for i in range(8192))
        b = texto[:k] + b"".join(registros[i * k :][:k] + texto[k + i * k :][:k] for i in range(4))
        antes = dict(bsl5.FATIA)
        try:
            bsl5.FATIA.update(leve=k)
            for linhas in (1, 6):
                d = bsl5.Diario()
                with bsl5.Equipe(linhas) as ex:
                    corpo = bsl5.fatiar(b, "leve", ex, d, None, False)
                nota = next(x for x in d if x["etapa"] == "fatias")
                maes = [g for g, p in zip(nota["grupos"], nota["papeis"]) if p == "mae"]
                voltas = [g for g, p in zip(nota["grupos"], nota["papeis"]) if p == "herdeiro"]
                self.assertEqual(len(maes), 2)
                self.assertGreater(sum(x != y for x, y in zip(voltas, voltas[1:])), 3)
                for lidas in (1, 5):
                    self.assertEqual(bsl5.decode(b"BSL5" + sha256(b).digest()[:16] + corpo, linhas=lidas), b)
        finally:
            bsl5.FATIA.update(antes)

    def test_heranca_fora_de_lugar(self):
        b = TEXTO[:9000]
        with bsl5.Equipe(2) as ex:
            mae = bytes([bsl5.MAE]) + bsl5.codificar(b, "padrao", ex, bsl5.Diario())
        filho, neto = (bytes([bsl5.HERDEIRO]) + N.var(5) + N.var(atras) + N.var(3) + b"abc" for atras in (0, 1))
        partes = lambda *nos: bytes([bsl5.PARTES, len(nos)]) + b"".join(nos)  # noqa: E731
        for corpo in (mae, filho, partes(filho), partes(bytes([bsl5.MAE]) + bsl5.no_cru(b"abc")), partes(partes(mae), filho), partes(mae, neto)):
            with self.assertRaises(ValueError):
                bsl5.decode(b"BSL5" + bytes(16) + corpo)

    def test_escolhe_o_modelo_certo(self):
        esperado = {"rampa": "linear", "polinômio": "linear", "decimais": "decimal", "contador": "delta", "som": "ols"}
        for nome, b in amostras():
            if nome in esperado:
                d = bsl5.Diario()
                bsl5.encode(b, diario=d)
                transf = " ".join(t for x in d if x["etapa"] == "escolha" for t in x["transf"])
                self.assertIn(esperado[nome], transf, nome)

    def test_acha_a_forma_de_grades_sem_cabecalho(self):
        """Linha de uma imagem crua ou de uma grade de números, com cabeçalho desconhecido na frente."""
        y, x = np.mgrid[0:180, 0:220]
        fundo = 90 * np.sin(x / 23) * np.cos(y / 17) + 40 * np.sin(x * y / 900) + G.normal(0, 2, x.shape)
        rgb = np.stack([128 + fundo, 120 + fundo * 0.8, 140 - fundo * 0.5], -1).clip(0, 255).astype("u1")
        casos = [(rgb.tobytes(), 1, 3, 660), ((fundo * 20).astype("<i2").tobytes(), 2, 1, 440), (fundo.astype("<f4").tobytes(), 4, 1, 880), (np.round(fundo, 1).astype("<f4").tobytes(), 4, 1, 880)]
        for b, w, c, linha in casos:
            planos = bsl5.planos_de(b"cabecalho desconhecido, 32 bytes" + b, None, "padrao")
            self.assertIn((w, linha), {(1 if "W" not in p or w == 1 else p["W"], p["S"]) for _, _, p in planos if "S" in p}, (w, linha))
        d = bsl5.Diario()
        solta = len(bsl5.encode(b"cabecalho desconhecido, 32 bytes" + casos[0][0], diario=d))
        self.assertIn("pixel", [x["programa"] for x in d if x["etapa"] == "escolha"])
        with bsl5.Equipe(4) as ex:
            sabendo = len(bsl5.codificar(casos[0][0], "padrao", ex, bsl5.Diario(), ("pixel", 3, 660)))
        self.assertLess(solta, sabendo * 1.02 + 80)

    def test_periodo_longo_com_defeitos(self):
        """O período é o menor que explica os dados, e a amostra o enxerga mesmo quando ele é longo."""
        for p in (711, 3071, 4135):
            i = np.arange(50000)
            b = (G.integers(0, 256, p)[i % p] + 77 * (i // p)).astype("u1")
            furos = G.random(len(b)) < 0.06
            b = np.where(furos, G.integers(0, 256, len(b)), b).astype("u1").tobytes()
            self.assertEqual([(q["R"], q["S"]) for q in bsl5.deslocados(b)], [(p, p)])
            self.assertLess(len(bsl5.encode(b)), p + len(b) * 0.06 * 2.2 + 400, p)

    def test_regressao_resiste_a_valores_absurdos(self):
        """Sentinelas raras custam o próprio valor, e não a previsão de milhares de vizinhos. Um salto verdadeiro é aceito."""
        t = np.arange(40000)
        plano = (bsl5.ols(4, 1, 1, 2),), catalogo.INDICE["residuo"], dict(W=4, C=1, S=4)
        medir = lambda q: len(bsl5.inteiro(q.astype("<i4").tobytes(), plano, "padrao"))
        for semente in range(4):
            g = np.random.default_rng(semente)
            z = (3000 * np.sin(t / 90) + 900 * np.sin(t / 17) + g.normal(0, 12, len(t))).round()
            limpo, onde = medir(z), g.integers(0, len(t), 20)
            for valor in (-9999, -5500, 1 << 30):
                furado = z.copy()
                furado[onde] = valor
                self.assertLess(medir(furado), limpo + 20 * 12, (semente, valor))
            self.assertLess(medir(z + 20000 * (t // 5000 % 2)), limpo + 7 * 300, semente)


class Nucleo(unittest.TestCase):
    PASSOS = (
        ["delta 1 1"], ["delta 2 3", "dobra 2", "troca 2"], ["delta 8 2", "dobra 8"], ["planos 7"], ["xorp 4 2"], ["x86 0"], ["x86 1"],
        ["girar 4 1"], ["girar 8 13"], ["png 3 40"], ["png 1 9"], ["ols 2 1 2 1 2 4 1 3"], ["ols 8 2 1 3 1 2 3"], ["ols 1 0 3 2 3 60 57"], ["ols 4 2 1 5 1 9 10"],
        ["linear 4 1 5 3"], ["linear 8 2 99999999999 18446744073709551615 7"], ["linear 2 3 1 2 65535 4"], ["decimal 8 2"], ["decimal 4 3"], ["decimal 8 15"], ["bits 4"],
    )  # fmt: skip

    def test_transformacoes_inversas(self):
        especiais = struct.pack("<8d", 0.0, -0.0, float("inf"), float("nan"), 5e-324, 1.25, -0.07, 1e300) + struct.pack("<4f", 0.1, -2.5, 1e-40, float("inf"))
        for p in self.PASSOS:
            t = N.montar_t(p)
            for n in (0, 1, 7, 40, 1000, 4097):
                n = n // 32 * 32 if p[0].startswith("bits") else n
                for b in (R.randbytes(n), bytes(R.choice((0, 0xE8, 0x48, 0x8B, 5, 255, 15, 0x85)) for _ in range(n)), (especiais * (n // 80 + 1))[:n]):
                    self.assertEqual(N.transformar(N.transformar(b, t), t, True), b, (p, n))

    def conferir_caminhos(self, b, prog):
        """AVX2 e escalar: mesmos bytes, e cada um abre o que o outro fez."""
        a = N.comprimir(b, prog, 2 * len(b) + 64)
        N.lib.b5_simples(1)
        try:
            c, volta = N.comprimir(b, prog, 2 * len(b) + 64), N.expandir(a, prog, len(b))
        finally:
            N.lib.b5_simples(0)
        self.assertEqual((a, b, b), (c, volta, N.expandir(a, prog, len(b))))

    def test_caminho_escalar_igual_ao_vetorial(self):
        for i in range(len(catalogo.PROGRAMAS)):
            for nivel in range(3):
                prog = bsl5.programa(i, dict(W=2, C=2, R=12, B=3, S=300), 12, nivel)
                for b in (TEXTO[:9000], R.randbytes(3000), png(50, 50, 3)):
                    self.conferir_caminhos(b, prog)

    def test_ajustes_e_quantidades(self):
        """Quantidades pares e ímpares de cada peça, tabelas mínimas e todos os ajustes."""
        todos = [c for p in catalogo.PROGRAMAS for c in p["ctx"] if "{" not in c]
        comuns = [c for c in todos if not c.startswith(("esp+", "ult+", "q"))]
        for k in range(48):
            ctx = R.sample(comuns, 1 + k % 17) + ["ult+" + c for c in R.sample(comuns, k % 4)] + ["esp+ind2,1+ord1", "esp+acima1", "esp+casa+pos4"][: k % 3]
            ctx = [f"q{R.randrange(8)}+{c}" if c in comuns and R.random() < 0.5 else c for c in ctx]
            sel = ["ord0", "ord1", "pos4/2", "casa", "cls2/2", "corrida"][: 1 + k % 6]
            prog = N.montar(ctx, sel, taxa=1 + k % 32, queda=k % 8, casa=(3 + k % 16, 8 + 2 * (k % 16)), tab=4 + k % 12 | k % 8 << 5, duas=k % 2)
            self.conferir_caminhos((TEXTO * 2)[k * 100 :][:7000] + bytes(k), prog)

    def test_saltos(self):
        """Repetições longas com erros a várias distâncias, em cada certeza que um programa pode pedir."""
        molde = R.randbytes(3000)
        casos = [bytes(30000), (b"ab" * 900 + b"c") * 12, TEXTO[:9000] * 3 + TEXTO[:63], molde * 2 + molde[:127], molde * 2 + molde[:128]]
        for passo in (63, 64, 65, 129, 700, 9001):
            b = bytearray(molde * 11)
            for i in range(3000 + passo, len(b), passo):
                b[i] ^= 1 + i % 255
            casos.append(bytes(b))
        diferentes = 0
        for b in casos:
            saidas = set()
            for certeza in range(8):
                prog = N.montar(["ord1", "q2+ord2", "corrida+pos4", "ult+ord1", "esp+casa"], ["ord0", "casa", "corrida"], tab=11 | certeza << 5, duas=certeza % 2)
                self.conferir_caminhos(b, prog)
                saidas.add(N.comprimir(b, prog)[:-1] if certeza % 2 else b"")
                meio = len(b) // 2  # um herdeiro continua no meio das repetições
                a, c = N.Modelo(), N.Modelo()
                x = N.comprimir(b[:meio], prog, guardar=a)
                y = N.comprimir(b[meio:], b"", mae=a)
                self.assertEqual(N.expandir(x, prog, meio, guardar=c) + N.expandir(y, b"", len(b) - meio, mae=c), b)
            diferentes += len(saidas) > 2
        self.assertGreater(diferentes, 5)  # os saltos aconteceram e a certeza pedida muda o código

    def test_todas_as_operacoes(self):
        """Cada operação, como contexto, último byte e regra, com distâncias maiores que a entrada."""
        for nome, (_, n) in N.OPS.items():
            args = {0: [""], 1: ["1", "2"], 2: ["1,1", "3,2", "8,5"]}[n][: 2 if nome == "ind" else 3]
            for a in args:
                t = nome + a
                ctx = ["ord1", t + "+ord1"] if nome in ("esp", "ult", "q") else [t, "ord1+" + t, "ult+" + t, "esp+" + t, f"esp+byte1,0+{t}"]
                prog = N.montar(ctx, ["ord0"], tab=10)
                for b in (b"", b"\0", b"ab\n", TEXTO[:3000], R.randbytes(700), b"<a b=\"c\"><d/><e>x</e></a></z><!-- -->" * 9):
                    self.assertEqual(N.expandir(N.comprimir(b, prog, 2 * len(b) + 64), prog, len(b)), b, t)

    def test_programas_invalidos_sao_recusados(self):
        for _ in range(3000):
            prog = R.randbytes(R.randrange(1, 40))
            try:
                N.comprimir(b"abc" * 9, prog, 200)
            except ValueError:
                pass
        so_marcas = [N.montar([c]) for c in ("esp+ord1", "ult+ord1")]
        for ruim in (b"", b"\0", b"\1\x19\1\0\x10\x08\x62\x12", N.montar(["ord1"]) + b"\0", N.montar(["ord1"], ["ult"]), *so_marcas):
            with self.assertRaises(ValueError):
                N.comprimir(b"abc", ruim)

    def test_deflate_de_todos_os_niveis(self):
        """Blocos fixos, dinâmicos e crus, com o zlib que estiver instalado (clássico ou zlib-ng)."""
        misto = TEXTO[:900] + R.randbytes(70000) + TEXTO[:9000]
        for x in (TEXTO, TEXTO[:60], TEXTO[:1500], misto, bytes(5000)):
            for nivel in range(1, 10):
                for mem, janela in ((8, 15), (9, 15), (8, 12), (9, 9)):
                    c = zlib.compressobj(nivel, zlib.DEFLATED, -janela, mem)
                    z = c.compress(x) + c.flush()
                    r = N.abrir_deflate(z + b"sobra", 0, janela)
                    if r is None:
                        self.assertIn(b"\0", x, (nivel, mem, janela, len(x)))  # só dados sem casamentos podem ser recusados
                        continue
                    self.assertEqual((r[0], r[2]), (x, len(z)))
                    self.assertEqual(N.gerar_deflate(r[0], r[1]), z)

    def test_fluxo_grande_dividido_entre_linhas(self):
        """O número de linhas muda só o tempo: o mesmo texto, a mesma receita e o mesmo fluxo."""
        trechos = [TEXTO[(a := R.randrange(len(TEXTO))) : a + R.randrange(5, 300)] + R.randbytes(R.randrange(30)) for _ in range(9000)]
        variado = b"".join(trechos)
        misto = variado[:400000] + bytes(300000) + R.randbytes(300000) + b"ab" * 200000 + variado[:300000]
        for x, nivel, mem in ((variado, 1, 8), (variado, 4, 8), (variado, 6, 9), (variado, 9, 8), (misto, 6, 8), (misto, 9, 9)):
            for corte in (0, len(x) // 2):  # o fluxo emendado obriga a receita a trazer correções
                a, b = (zlib.compressobj(k, zlib.DEFLATED, -15, mem) for k in (nivel, min(9, nivel + 1)))
                z = a.compress(x[:corte]) + a.flush(zlib.Z_FULL_FLUSH) if corte else b""
                z += b.compress(x[corte:]) + b.flush()
                r = N.abrir_deflate(z, linhas=6)
                self.assertEqual(r, N.abrir_deflate(z), (nivel, mem, corte))
                self.assertEqual((r[0], r[2]), (x, len(z)))
                for linhas in (1, 3, 8):
                    self.assertEqual(N.gerar_deflate(r[0], r[1], linhas), z)
                if corte == 0 and "ng" not in zlib.ZLIB_RUNTIME_VERSION:
                    self.assertLess(len(r[1]), 100)  # o zlib clássico é reproduzido sem nenhuma

    def test_receitas_estragadas(self):
        c = zlib.compressobj(6, zlib.DEFLATED, -15)
        t, rec, _ = N.abrir_deflate(c.compress(TEXTO) + c.flush())
        for _ in range(1500):
            x = bytearray(rec if R.random() < 0.7 else R.randbytes(R.randrange(1, 60)))
            x[R.randrange(len(x))] = R.randrange(256)
            try:
                N.gerar_deflate(t, bytes(x[: R.randrange(1, len(x) + 1)]))
            except ValueError:
                pass


class Jpeg(unittest.TestCase):
    def conferir(self, b, sobra=b""):
        r = N.abrir_jpeg(b + sobra, 0, 8)
        self.assertIsNotNone(r)
        cab, coef, usado = r
        self.assertEqual(usado, len(b))
        self.assertEqual(N.fechar_jpeg(cab, coef, len(b), 8), b)
        self.assertEqual(N.abrir_jpeg(b, 0, 1), r)  # o número de linhas não muda os bytes
        self.assertEqual(N.fechar_jpeg(cab, coef, len(b), 1), b)
        N.lib.b5_simples(1)
        try:
            self.assertEqual(N.abrir_jpeg(b, 0, 3), r)
            self.assertEqual(N.fechar_jpeg(cab, coef, len(b), 3), b)
        finally:
            N.lib.b5_simples(0)
        return len(coef)

    def test_todos_os_modos(self):
        for nome, b in JPEGS.items():
            with self.subTest(nome=nome):
                self.conferir(b, b"sobra")
                self.conferir(com_miniatura(b, JPEGS["cinza"]))

    def test_coeficientes_ao_acaso(self):
        """Valores e tamanhos que nenhuma foto teria, em imagens de uma a várias faixas."""
        for k, molde in enumerate(("sequencial 420", "sequencial 444", "cinza", "cmyk", "reinicios")):
            for larg, alt in ((1, 1), (8, 9), (17, 200), (333, 77)):
                with self.subTest(molde=molde, larg=larg, alt=alt):
                    self.conferir(imagem_sorteada(larg, alt, molde, k))
        self.conferir(imagem_sorteada(1900, 1500))

    def test_imagem_estragada(self):
        """Um arquivo alterado ou cortado é recusado ou volta idêntico, nunca errado."""
        aceitas = 0
        for nome, b in JPEGS.items():
            for _ in range(120):
                x = bytearray(b)
                for _ in range(R.choice((1, 1, 4))):
                    x[R.randrange(len(x))] = R.randrange(256)
                x = bytes(x[: R.randrange(4, len(x) + 1)] if R.random() < 0.3 else x)
                r = N.abrir_jpeg(x)
                if r:
                    aceitas += 1
                    self.assertEqual(N.fechar_jpeg(r[0], r[1], r[2]), x[: r[2]], nome)
        self.assertGreater(aceitas, 20)

    def test_coeficientes_estragados(self):
        for nome, b in JPEGS.items():
            cab, coef, n = N.abrir_jpeg(b)
            for _ in range(60):
                c, x = bytearray(cab), bytearray(coef)
                alvo = R.choice((c, x))
                alvo[R.randrange(len(alvo))] = R.randrange(256)
                try:
                    N.fechar_jpeg(bytes(c), bytes(x[: R.randrange(1, len(x) + 1)] if R.random() < 0.3 else x), n)
                except ValueError:
                    pass

    def test_no_conteiner(self):
        s = io.BytesIO()
        with zipfile.ZipFile(s, "w") as z:
            for nome, b in JPEGS.items():
                z.writestr(nome + ".jpg", b, zipfile.ZIP_DEFLATED if len(nome) % 2 else zipfile.ZIP_STORED)
        grande = imagem_sorteada(640, 480)
        for nome, b in (("zip", s.getvalue()), ("grande", grande), ("miniatura", com_miniatura(grande, JPEGS["progressiva"])), ("cortada", grande[:-2])):
            for perfil in ("leve", "padrao", "maximo") if len(b) < 60000 else ("padrao",):
                with self.subTest(nome=nome, perfil=perfil):
                    self.assertEqual(bsl5.decode(bsl5.encode(b, perfil)), b)
        foto = JPEGS["sequencial 444"]
        self.assertLess(len(bsl5.encode(foto * 1)), len(foto) * 0.95)


class Conteineres(unittest.TestCase):
    """Arquivos feitos de outros: o que se calcula do resto não ocupa espaço, e tudo volta igual."""

    ITENS = [(f"pasta/modulo_{k}/arquivo {k}.txt", TEXTO[k * 700 : k * 1100 + 40 * k]) for k in range(1, 30)]

    def zip(self, itens=ITENS, metodo=zipfile.ZIP_DEFLATED, corrente=False):
        s = io.BytesIO()
        # Sem poder voltar atrás, o gravador põe os números depois dos dados.
        alvo = type("Corrente", (io.RawIOBase,), {"writable": lambda _: True, "write": lambda _, b: s.write(b)})() if corrente else s
        with zipfile.ZipFile(alvo, "w", metodo) as z:
            for nome, b in itens:
                z.writestr(zipfile.ZipInfo(nome, (2024, 5, 6, 7, 8, 10)), b, metodo)
        return s.getvalue()

    def tar(self, itens=ITENS, formato=tarfile.GNU_FORMAT):
        s = io.BytesIO()
        with tarfile.open(fileobj=s, mode="w", format=formato) as t:
            for k, (nome, b) in enumerate(itens):
                i = tarfile.TarInfo(nome)
                i.size, i.mtime = len(b), 1700000000 + 977 * k + (0.25 if formato == tarfile.PAX_FORMAT else 0)
                t.addfile(i, io.BytesIO(b))
        return s.getvalue()

    def volta(self, b, perfil="leve"):
        """Tamanho, depois de conferir com o limite justo e com outro número de linhas."""
        d = bsl5.Diario()
        c = bsl5.encode(b, perfil, d)
        self.assertEqual(bsl5.decode(c, max(1, len(b))), b)
        self.assertEqual(bsl5.decode(c, linhas=1), b)
        self.passos = next((x["passos"] for x in d if x["etapa"] == "roteiro"), {})
        return len(c)

    def test_todas_as_formas(self):
        foto, icone = JPEGS["sequencial 420"], png(40, 40, 4)
        longos = [("n" * 130 + f"/{k}", b) for k, (_, b) in enumerate(self.ITENS)]
        mistos = [*self.ITENS[:5], ("foto.jpg", foto), ("icone.png", icone), ("dentro.zip", self.zip()), ("dentro.tar", self.tar()), ("vazio", b""), ("cortado.png", icone[:-1])]
        casos = {
            "zip": self.zip(), "zip corrente": self.zip(corrente=True), "zip guardado": self.zip(metodo=zipfile.ZIP_STORED), "zip em zip": self.zip([*mistos, ("x.zip", self.zip(metodo=zipfile.ZIP_STORED))], zipfile.ZIP_STORED),
            "zip depois de um programa": R.randbytes(777) + self.zip(), "dois zips": self.zip() + self.zip(self.ITENS[::-1]),
            "tar": self.tar(), "tar pax": self.tar(formato=tarfile.PAX_FORMAT), "tar nomes longos": self.tar(longos), "tar ustar": self.tar(formato=tarfile.USTAR_FORMAT),
            "tar misto": self.tar(mistos), "tar cortado": self.tar(mistos)[:-9999], "tar deslocado": b"abc" + self.tar(), "dois tars": self.tar() + b"!" * 100 + self.tar(self.ITENS[5:]),
            "tar.gz": gzip.compress(self.tar(mistos), 6), "gz com nome": b"\x1f\x8b\x08\x08" + bytes(6) + b"nome.txt\0" + gzip.compress(TEXTO, 6, mtime=0)[10:],
            "png dentro de fluxo cru": zlib.compress(icone + TEXTO[:300] + self.zip(), 0) + icone, "zlib": zlib.compress(TEXTO), "so assinaturas": b"PK\x03\x04PK\x01\x02\x89PNG\r\n\x1a\n" * 90 + b"ustar\0" * 200,
        }  # fmt: skip
        for nome, b in casos.items():
            with self.subTest(nome):
                self.volta(b)
                x = bytearray(b)
                for _ in range(6):  # campos errados continuam voltando
                    x[R.randrange(len(x))] ^= 1 << R.randrange(8)
                self.volta(bytes(x))

    def test_campos_calculados_quase_nao_custam(self):
        """Os mesmos textos em um tar e em um zip custam pouco mais que emendados."""
        puro = self.volta(b"".join(b for _, b in self.ITENS))
        for nome, b in (("zip", self.zip()), ("corrente", self.zip(corrente=True)), ("tar", self.tar())):
            if nome != "tar" and "ng" in zlib.ZLIB_RUNTIME_VERSION:
                continue  # as correções do zlib-ng entrariam na conta
            self.assertLess(self.volta(b), puro + 400 + 12 * len(self.ITENS), nome)

    def test_fluxo_que_abre_mil_vezes_maior(self):
        """A conferência do próprio compactador usa o tamanho do original como limite."""
        lisa = struct.pack(">IIBBBBB", 1600, 1200, 8, 6, 0, 0, 0)
        z = zlib.compress(bytes(1200 * 6401), 9)
        pedaco = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))  # noqa: E731
        for b in (gzip.compress(bytes(9_000_000), 9), b"\x89PNG\r\n\x1a\n" + pedaco(b"IHDR", lisa) + pedaco(b"IDAT", z) + pedaco(b"IEND", b"")):
            self.assertLess(self.volta(b), 400)

    def test_repeticoes(self):
        base = R.randbytes(70000)
        x = base[:50000] + R.randbytes(3000) + base[10000:30000] + base[:700] + bytes(9000) + base
        v = N.repeticoes(x, 1024, 1000)
        self.assertEqual([(i, n) for i, n, _ in v if i > 50000][:1], [(53000, 20000)])
        for i, n, d in v:
            self.assertTrue(n >= 1024 and d > 1000 and x[i : i + n] == x[i - d : i - d + n])
        self.assertTrue(all(a[0] + a[1] <= b[0] for a, b in zip(v, v[1:])))
        for x in (b"", bytes(511), bytes(5000), R.randbytes(5000)):  # zeros seguidos têm cópia perto
            self.assertEqual(N.repeticoes(x, 1024, 1000), [])

    def test_copia_distante_sai_de_graca(self):
        a, b = R.randbytes(1_300_000), R.randbytes(900_000)
        so = self.volta(a + b)
        for x in (a + b + a, a + b + a + b, a + b + a[5:] + b"meio" + a[:-7]):
            self.assertLess(self.volta(x), so + 200)
            self.assertIn(6, self.passos)
        # Um zip repetido: os fluxos da segunda cópia não são abertos de novo.
        z = self.zip([("a", a), *self.ITENS])
        self.assertLess(self.volta(z + b + z), self.volta(z + b) + 200)

    def test_muitas_imagens_pequenas_dividem_o_modelo(self):
        icones = [(f"{k}.png", png(34, 34, 4, tom=R.randrange(256), ruido=2 if k % 9 == 0 else 1)) for k in range(300)]
        muitas = self.volta(self.tar(icones))
        self.assertEqual(self.passos[2], 300)
        self.assertLess(muitas, 0.5 * sum(self.volta(b) for _, b in icones[:20]) * 15)

    def test_sons_e_imagens_no_meio_de_outros_dados(self):
        """Cada formato ganha um grupo, onde os dados continuam alinhados e dividem o modelo."""
        sons = [onda(2, 4000 + 777 * k) for k in range(5)]
        meio = [TEXTO[k * 300 :][: 301 + 2 * k] for k in range(5)]  # comprimentos ímpares desalinham as amostras
        puro = self.volta(b"".join(s[44:] for s in sons), "padrao") + self.volta(b"".join(meio), "padrao")
        itens = [x for k in range(5) for x in ((f"{k}.txt", meio[k]), (f"{k}.wav", sons[k]))]
        for b in (b"".join(m + s for m, s in zip(meio, sons)), self.tar(itens), self.zip(itens, zipfile.ZIP_STORED), b"".join(sons)):
            self.assertLess(self.volta(b, "padrao"), puro + 900)
            self.assertEqual(self.passos[8], 5)
        programa = TEXTO[:5001] + dib(48, 48, 4, True) + TEXTO[5001:6000] + dib(145, 290, 3) + dib(200, 90, 1) + TEXTO[6000:9000]
        self.volta(programa)
        self.assertEqual(self.passos[8], 3)
        tamanhos = [t[3] - t[0] for t in bsl5.trechos(programa)]
        self.assertEqual(tamanhos, [48 * 48 * 4, 436 * 290, 200 * 90])
        bmp = b"BM" + struct.pack("<IHHI", 54 + 436 * 290, 0, 0, 54) + dib(145, 290, 3)
        self.volta(bmp)  # um arquivo que é só a imagem dispensa o roteiro
        self.assertEqual(self.passos, {})
        self.volta(TEXTO[:999] + bmp + TEXTO[:77] + bmp)
        self.assertEqual(self.passos[8], 2)
        # Um bloco antes do formato, como gravam os editores de som.
        outros = [x[:12] + b"JUNK" + struct.pack("<I", 28 + 2 * k) + bytes(28 + 2 * k) + x[12:] for k, x in enumerate(sons)]
        self.assertLess(self.volta(self.tar([(f"{k}.wav", x) for k, x in enumerate(outros)]), "padrao"), puro + 900)
        self.assertEqual(self.passos[8], 5)
        for ruim in (programa[:9000], dib(9000, 9000, 4)[:70000], sons[0][:43] + b"x", b"RIFF\0\0\0\0WAVEfmt " * 300, dib(48, 48, 4, True)[:36] * 200):
            self.volta(b"ab" + ruim)

    def test_roteiro_estragado(self):
        """Instruções sem sentido são recusadas, sem travar nem escapar do limite."""
        passos, fim, resto = bsl5.separar(self.tar(self.ITENS[:6]) + onda(2) + self.zip(), ex := bsl5.Equipe(2), 0)
        self.assertEqual({q.antes[0] for q in passos}, {1, 4, 5, 8})
        donos, grupos = bsl5.agrupar(passos)
        n = passos[-1].fim + 5000
        rot, fluxos = bsl5.roteiro(passos, donos, fim, n), [resto, *(b"".join(t) for _, t in grupos)]
        for _ in range(700):
            x = bytearray(rot)
            for _ in range(R.randrange(1, 4)):
                x[R.randrange(len(x))] = R.randrange(256) if R.random() < 0.5 else R.randrange(9)
            try:
                self.assertLessEqual(len(bsl5.remontar(bytes(x), fluxos, n, ex)), n)
            except (ValueError, IndexError):
                pass
        for ruim in (b"\0\6\5\1", b"\0\4\0", b"\0\6\5\0\0\0", b"\0\x09"):
            with self.assertRaises((ValueError, IndexError)):
                bsl5.remontar(ruim, [b"", bytes(512)], 99, ex)


class Leitura(unittest.TestCase):
    def test_formatos_antigos(self):
        dados = TEXTO + np.arange(9000, dtype="<u4").tobytes()
        for k in (dict(compat=True), dict(predictors=False), dict(), dict(fast=True)):
            c = bsl_max.encode(dados, **k)
            self.assertIn(c[:4], (b"BSL2", b"BSL3", b"BSL4"))
            self.assertEqual(bsl5.decode(c), dados)

    def test_dispensa_a_libzstd(self):
        """Sem ela, só o perfil rápido e os formatos antigos são recusados, com uma explicação."""
        codigo = """if True:
            import ctypes, ctypes.util, sys
            abrir = ctypes.CDLL
            def sem_zstd(nome, *a, **k):
                if "zstd" in str(nome):
                    raise OSError(nome)
                return abrir(nome, *a, **k)
            ctypes.util.find_library, ctypes.CDLL = lambda nome: None, sem_zstd
            sys.path.insert(0, sys.argv[1])
            import bsl5
            b = bytes(range(256)) * 20 + b"fim"
            assert all(bsl5.decode(bsl5.encode(b, p)) == b for p in ("leve", "padrao", "maximo"))
            for f in (lambda: bsl5.encode(b, "rapido"), lambda: bsl5.decode(b"BSL4" + bytes(60))):
                try:
                    f()
                except ValueError as e:
                    assert "libzstd" in str(e)
                else:
                    raise AssertionError("deveria recusar")
        """
        r = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", codigo, str(RAIZ / "compression")], capture_output=True, text=True, encoding="utf8")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_corrupcao_nunca_passa(self):
        for b in (TEXTO[:5000], pacote()[:12000], png(40, 40, 3), onda(2, 1500), bytes(3000), TEXTO[:1500] * 5 + b"!" + TEXTO[:1500] * 3):
            for perfil in ("rapido", "padrao"):
                c, recusas = bsl5.encode(b, perfil), 0
                for _ in range(60):
                    x = bytearray(c)
                    for _ in range(R.choice((1, 1, 3))):
                        x[R.randrange(len(x))] ^= 1 << R.randrange(8)
                    # O fim do código aritmético é um intervalo: outro valor dentro dele dá a mesma saída.
                    try:
                        self.assertEqual(bsl5.decode(bytes(x), 1 << 20), b)
                    except ValueError:
                        recusas += 1
                self.assertGreater(recusas, 50)
                for n in {0, 3, 4, 19, 20, 21, len(c) // 2, len(c) - 1}:
                    with self.assertRaises(ValueError):
                        bsl5.decode(c[:n], 1 << 20)
                with self.assertRaises(ValueError):
                    bsl5.decode(c + b"\0")

    def test_limite_de_saida(self):
        c = bsl5.encode(bytes(100000))
        with self.assertRaises(ValueError):
            bsl5.decode(c, 99999)
        self.assertEqual(len(bsl5.decode(c, 100000)), 100000)


class Comando(unittest.TestCase):
    def rodar(self, *a):
        return subprocess.run([sys.executable, "-B", "-X", "utf8", str(RAIZ / "compression" / "bsl5.py"), *map(str, a)], capture_output=True, text=True, encoding="utf8")

    def test_ciclo_completo(self):
        with tempfile.TemporaryDirectory() as d:
            d = Path(d)
            (d / "acentuação e espaço.txt").write_bytes(TEXTO)
            orig = d / "acentuação e espaço.txt"
            r = self.rodar("compactar", "--autossuficiente", "--diario", d / "diario.json", orig, d / "x.bsl5")
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertTrue(json.loads((d / "diario.json").read_text("utf8")))
            self.assertEqual(self.rodar("extrair", d / "x.bsl5", d / "y").returncode, 0)
            self.assertEqual((d / "y").read_bytes(), TEXTO)
            # Não sobrescreve, não aceita pasta e não deixa restos.
            self.assertNotEqual(self.rodar("extrair", d / "x.bsl5", d / "y").returncode, 0)
            self.assertNotEqual(self.rodar("compactar", d, d / "z").returncode, 0)
            self.assertNotEqual(self.rodar("extrair", orig, d / "z").returncode, 0)
            self.assertNotEqual(self.rodar("extrair", "--limite", 10, d / "x.bsl5", d / "z").returncode, 0)
            self.assertEqual(self.rodar("automatico", orig).returncode, 0)
            self.assertEqual(sorted(os.listdir(d)), sorted([orig.name, orig.name + ".bsl5", "diario.json", "x.bsl5", "y"]))
            self.assertEqual(orig.read_bytes(), TEXTO)


if __name__ == "__main__":
    unittest.main()
