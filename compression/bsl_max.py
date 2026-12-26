"""Compactação sem perdas para arquivos locais de confiança. BSL2 Max e BSL4."""

import argparse
import bz2
import ctypes
import io
import lzma
import os
import stat
import tempfile
from hashlib import sha256
from pathlib import Path

import bsl3
import bsl_v2 as v2
import predictors as pred
from bsl3 import HEADER, RECORD, read_exact

MICRO, MACRO = v2.BLOCK, bsl3.BLOCK
WIDE, XZ, MASK = 128, 64, 63
BZIP, RAW = 34, 63
DEFAULT_LIMIT = 1 << 30

frame_size = v2.lib.ZSTD_findFrameCompressedSize
frame_size.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
frame_size.restype = ctypes.c_size_t


def _filter(raw, mode, params, inverse=False):
    if mode < len(bsl3.MODES):
        return bsl3.transform(raw, mode, inverse)
    return pred.apply(raw, mode, params, inverse)


def _record(raw, *, whole, compat, predictors, fast):
    """Conserva o bloco cru em empate. O registro tem custo fixo de cinco bytes."""
    best_tag, best = (255 if compat else RAW), raw

    def offer(tag, params, payload):
        nonlocal best_tag, best
        if len(params) + len(payload) < len(best):
            best_tag, best = tag, params + payload

    def search(options, include_identity=False):
        scores = []
        for mode, params in options:
            filtered = _filter(raw, mode, params)
            body = v2.zc(filtered, 3)
            offer(mode, params, body)
            scores.append((len(params) + len(body), mode, params))
        if fast:
            return
        # Cada família mantém seus próprios finalistas, inclusive os da V2.
        finalists = [(m, p) for _, m, p in sorted(scores)[:2]]
        if include_identity and (0, b"") not in finalists:
            finalists.append((0, b""))
        for i, (mode, params) in enumerate(finalists):
            filtered = _filter(raw, mode, params)
            for level in (9, 19):
                offer(mode, params, v2.zc(filtered, level))
            if whole and not compat and (i == 0 or mode == 0):
                offer(mode | XZ, params, lzma.compress(filtered, preset=6))

    search(((m, b"") for m in range(len(v2.MODES))), include_identity=True)
    if not compat:
        search((m, b"") for m in range(len(v2.MODES), len(bsl3.MODES)))
        if predictors:
            search(pred.candidates(raw))
        if whole and not fast:
            offer(BZIP, b"", bz2.compress(raw))
            offer(XZ, b"", lzma.compress(raw, preset=6 | lzma.PRESET_EXTREME))
            # O próprio fluxo XZ informa a cadeia de filtros ao leitor.
            if raw.count(b"\xe8") + raw.count(b"\xe9") > len(raw) // 256:
                chain = [
                    {"id": lzma.FILTER_X86},
                    {"id": lzma.FILTER_LZMA2, "preset": 6},
                ]
                offer(XZ, b"", lzma.compress(raw, filters=chain))
        if whole and len(raw) > MICRO:
            best_tag |= WIDE
    return RECORD.pack(best_tag, len(best)) + best


def _pack(raw, compat, predictors, fast):
    if len(raw) <= MICRO:
        return _record(raw, whole=True, compat=compat, predictors=predictors, fast=fast)
    small = b"".join(
        _record(
            raw[i : i + MICRO],
            whole=False,
            compat=compat,
            predictors=predictors,
            fast=fast,
        )
        for i in range(0, len(raw), MICRO)
    )
    if compat:
        return small
    large = _record(raw, whole=True, compat=False, predictors=predictors, fast=fast)
    return min(large, small, key=len)


def encode_stream(src, dst, size, *, compat=False, predictors=True, fast=False):
    if not 0 <= size < 1 << 64:
        raise ValueError("tamanho inválido")
    dst.write(HEADER.pack(b"BSL2" if compat else b"BSL4", size))
    if compat:
        digest_pos = dst.tell()
        dst.write(bytes(32))
    h = sha256()
    remaining = size
    while remaining:
        raw = read_exact(src, min(MACRO, remaining))
        h.update(raw)
        dst.write(_pack(raw, compat, predictors, fast))
        remaining -= len(raw)
    if src.read(1):
        raise ValueError("tamanho de entrada mudou")
    if compat:
        end = dst.tell()
        dst.seek(digest_pos)
        dst.write(h.digest())
        dst.seek(end)
    else:
        dst.write(h.digest())
    return h.digest()


def _unpack(tag, payload, length, compat):
    if compat:
        if tag != 255 and tag >= len(v2.MODES):
            raise ValueError("modo BSL2 inválido")
        tag = RAW if tag == 255 else tag
    mode = tag & MASK
    if mode == RAW:
        if tag & XZ or len(payload) != length:
            raise ValueError("registro bruto inválido")
        return payload
    if mode > BZIP or (mode == BZIP and tag & XZ):
        raise ValueError("modo BSL4 inválido")
    offset = pred.prefix_size(mode, payload) if pred.LAG <= mode <= pred.LANES else 0
    if offset >= len(payload):
        raise ValueError("dados ausentes")
    params, body = payload[:offset], payload[offset:]
    if tag & XZ or mode == BZIP:
        decoder = (
            bz2.BZ2Decompressor()
            if mode == BZIP
            else lzma.LZMADecompressor(format=lzma.FORMAT_XZ, memlimit=64 << 20)
        )
        try:
            data = decoder.decompress(body, max_length=length + 1)
        except (lzma.LZMAError, OSError, EOFError) as exc:
            raise ValueError("fluxo comprimido inválido") from exc
        if len(data) != length or not decoder.eof or decoder.unused_data:
            raise ValueError("comprimento comprimido inválido")
        if mode == BZIP:
            return data
    else:
        if frame_size(body, len(body)) != len(body):
            raise ValueError("quadro Zstandard inválido")
        data = v2.zd(body, length)
    return _filter(data, mode, params, True)


def decode_stream(src, dst, *, limit=DEFAULT_LIMIT):
    magic, size = HEADER.unpack(read_exact(src, HEADER.size))
    if magic == b"BSL3":
        src.seek(-HEADER.size, os.SEEK_CUR)
        return bsl3.decode_stream(src, dst, limit=limit)
    if magic not in (b"BSL2", b"BSL4") or not 0 <= size <= limit:
        raise ValueError("formato inválido ou acima do limite")
    compat = magic == b"BSL2"
    expected = read_exact(src, 32) if compat else None
    h = sha256()
    remaining = size
    while remaining:
        tag, encoded = RECORD.unpack(read_exact(src, RECORD.size))
        wide = not compat and tag & WIDE
        if wide and ((size - remaining) % MACRO or remaining <= MICRO):
            raise ValueError("macrobloco fora de posição")
        length = min(MACRO if wide else MICRO, remaining)
        if not 0 < encoded <= length:
            raise ValueError("comprimento do registro inválido")
        block = _unpack(tag, read_exact(src, encoded), length, compat)
        if len(block) != length:
            raise ValueError("tamanho decodificado inválido")
        h.update(block)
        dst.write(block)
        remaining -= length
    if expected is None:
        expected = read_exact(src, 32)
    if expected != h.digest() or src.read(1):
        raise ValueError("falha na integridade ou bytes excedentes")
    return h.digest()


def encode(data, **kwargs):
    out = io.BytesIO()
    encode_stream(io.BytesIO(data), out, len(data), **kwargs)
    return out.getvalue()


def decode(blob, **kwargs):
    out = io.BytesIO()
    decode_stream(io.BytesIO(blob), out, **kwargs)
    return out.getvalue()


class _Compare:
    def __init__(self, source):
        self.source = source

    def write(self, data):
        if read_exact(self.source, len(data)) != data:
            raise ValueError("falha na verificação byte a byte")
        return len(data)


def process(
    source, target, *, extract=False, compat=False, fast=False, limit=DEFAULT_LIMIT
):
    """Publica no mesmo diretório apenas após verificação e sem sobrescrever."""
    if os.path.lexists(target):
        raise FileExistsError(f"destino já existe — {target}")
    if not stat.S_ISREG(source.stat().st_mode):
        raise ValueError("é preciso um arquivo regular")
    fd, tmp = tempfile.mkstemp(prefix=".bsl-", dir=target.parent)
    try:
        with os.fdopen(fd, "w+b") as dst, source.open("rb") as src:
            size = os.fstat(src.fileno()).st_size
            if extract:
                decode_stream(src, dst, limit=limit)
            else:
                encode_stream(src, dst, size, compat=compat, fast=fast)
                src.seek(0)
                dst.seek(0)
                decode_stream(dst, _Compare(src), limit=size)
                if src.read(1):
                    raise ValueError("tamanho de entrada mudou")
            dst.flush()
            written = os.fstat(dst.fileno()).st_size
        os.link(tmp, target)
        return size, written
    finally:
        os.unlink(tmp)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    pack = sub.add_parser("compactar", help="BSL4 experimental por padrão")
    profile = pack.add_mutually_exclusive_group()
    profile.add_argument(
        "--bsl2", action="store_true", help="compatível com o leitor BSL2"
    )
    profile.add_argument(
        "--rapido", action="store_true", help="BSL4 somente com Zstandard nível 3"
    )
    unpack = sub.add_parser("extrair", help="ler BSL2, BSL3 ou BSL4")
    unpack.add_argument(
        "--limite",
        type=int,
        default=DEFAULT_LIMIT,
        help="máximo de bytes de saída (padrão 1 GiB)",
    )
    for command in (pack, unpack):
        command.add_argument("entrada", type=Path)
        command.add_argument("saida", type=Path)
    auto = sub.add_parser(
        "automatico", help="escolher operação pela extensão do arquivo"
    )
    auto.add_argument("entrada", type=Path)
    args = parser.parse_args()
    extract = args.action == "extrair"
    if args.action == "automatico":
        extract = args.entrada.suffix.lower() in (".bsl", ".bsl2", ".bsl3", ".bsl4")
        args.saida = Path(str(args.entrada) + (".restaurado" if extract else ".bsl4"))
    try:
        before, after = process(
            args.entrada,
            args.saida,
            extract=extract,
            compat=getattr(args, "bsl2", False),
            fast=getattr(args, "rapido", False),
            limit=getattr(args, "limite", DEFAULT_LIMIT),
        )
    except (ValueError, OSError) as exc:
        parser.error(str(exc))
    print(f"{before} -> {after} bytes | verificado | {args.saida}")


if __name__ == "__main__":
    main()
