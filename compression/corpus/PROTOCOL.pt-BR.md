[Compactação](../README.pt-BR.md) · [English](PROTOCOL.md)

# Prova cega do BSL5 com arquivos públicos

Este protocolo foi publicado antes de escolher ou abrir qualquer arquivo da prova.

## Por que é cega

- O código do BSL5 foi publicado em 26 de dezembro de 2026, às 02:22 UTC. Desde então só mudaram comentários, o carregamento da biblioteca no Linux e a retirada de funções que o formato não usa. Os bytes gravados são os mesmos. Os resumos SHA-256 dos arquivos usados estão em [frozen.sha256](frozen.sha256).
- Os arquivos vêm de pacotes enviados ao PyPI depois desse momento.
- A ordem dos pacotes depende do identificador do commit que publica este protocolo, que não existia quando as regras foram escritas.

## Regra de escolha

1. Tome os 6.000 projetos do PyPI alterados por último e ordene pelo SHA-256 de `identificador do commit + nome do projeto`.
2. Em cada projeto, use o primeiro pacote de até 20 MB enviado depois do congelamento, dando preferência a `.whl`.
3. De cada pacote, tire no máximo um arquivo por tipo, de 16 KiB a 2 MiB, também na ordem do SHA-256. O próprio pacote conta como um tipo.
4. Pare com oito arquivos de cada tipo ou depois de 1.500 projetos. Um tipo incompleto fica incompleto e é informado.
5. Conteúdos repetidos e arquivos das medições anteriores do BSL5 ficam de fora.

Os nove tipos são programa, código, texto, dados, PNG, JPEG, som, fonte e pacote. O programa [build_corpus.py](build_corpus.py) aplica a regra.

## O que será medido

O tamanho, com volta conferida byte a byte, em BSL5 `padrao` e `maximo`, BSL4, XZ 9e, Zstandard 22, Brotli 11, BZip2 9, paq8px -8, ZPAQ -m5 e precomp com XZ. JPEG XL entra só nos JPEG, e FLAC, só nos WAV. O programa é [compare.py](../compare.py).

Perguntas, na ordem:

1. A soma do BSL5 `padrao` fica abaixo da soma do XZ 9e?
2. A soma do BSL5 `padrao` fica abaixo da soma do paq8px -8?
3. Em cada tipo, o BSL5 vence a ferramenta especializada?

## Compromissos

- A prova é aberta uma única vez. O código não muda entre a escolha dos arquivos e o resultado.
- Todos os resultados são publicados, favoráveis ou não.
- Se um método falhar em restaurar um arquivo, a falha é publicada.

## Limites conhecidos de antemão

Um pacote novo pode conter arquivos antigos, copiados de versões anteriores. O PyPI representa projetos de software, não arquivos de uso doméstico. São poucos arquivos por tipo.
