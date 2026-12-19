[Início](../README.pt-BR.md) · [Compactação](README.pt-BR.md) · [English](BSL2_RESEARCH.md)

# BSL2: relações adaptativas entre bits

Nota exploratória e protótipo de reprodução, dezembro de 2026.

## Pergunta

Transformações reversíveis de planos de bits, palavras e elementos vizinhos conseguem expor estrutura que passa despercebida ao compactador? O objetivo é preservar cada byte. A hipótese mais ampla, de encontrar regras independentes para cada bit, não foi implementada.

## Método

O BSL2 divide as entradas em blocos de 65.536 bytes. Testa 24 modos: identidade, transposição de planos de bits, rearranjo de bytes, diferenças por XOR ou por subtração modular, combinações dessas técnicas e rearranjo de páginas de 4.096 bytes. Usa palavras de 1, 2, 4 ou 8 bytes conforme a operação. Cada candidato passa pelo Zstandard nível 3; o protótipo escolhe o menor payload ou guarda o bloco cru. O tamanho publicado inclui 44 bytes de cabeçalho e cinco por bloco. O SHA-256 integra o cabeçalho; a reconstrução foi verificada pela comparação de todos os bytes.

As referências são Zstandard níveis 3 e 9 no arquivo inteiro, XZ/LZMA2 preset 6 e um contêiner equivalente que só usa identidade. Tempos medidos uma vez não sustentam uma conclusão robusta de desempenho.

## Medições históricas: oito arquivos reais

Tamanhos completos em bytes.

| Amostra | Original | Zstd 3 | Zstd 9 | XZ-6 | Zstd 3 em blocos | BSL v2 |
|---|---:|---:|---:|---:|---:|---:|
| SQLite PROJ | 9.359.360 | 1.609.422 | 1.421.873 | 1.040.576 | 1.777.821 | 1.653.249 |
| CSV Diamonds | 2.772.143 | 681.852 | 564.771 | 445.188 | 691.905 | 691.905 |
| WAV Sax | 1.536.044 | 1.410.738 | 1.414.515 | 1.292.972 | 1.421.257 | 920.279 |
| WAV Recording | 639.020 | 401.569 | 388.364 | 196.272 | 424.863 | 163.630 |
| PNG Astronaut | 791.555 | 442.019 | 432.407 | 410.112 | 437.675 | 424.805 |
| ELF Bash | 1.298.416 | 649.683 | 614.392 | 523.196 | 670.105 | 657.450 |
| Python pandas | 447.104 | 106.087 | 93.543 | 83.908 | 117.350 | 117.350 |
| PDF UFRJ | 438.407 | 352.676 | 348.338 | 346.408 | 355.164 | 355.164 |
| **Total** | **17.282.049** | **5.654.046** | **5.278.203** | **4.338.632** | **5.896.140** | **4.983.832** |

No total, o BSL2 ficou 11,85% abaixo do Zstd 3 no arquivo inteiro e 15,47% abaixo do contêiner por blocos, mas 14,87% acima do XZ-6. As 40 combinações de método genérico e arquivo tiveram comparação byte a byte. O SQLite reconstituído também passou em `PRAGMA quick_check` e numa consulta de 10.201 linhas em `projected_crs`.

### Observações em áudio PCM

| Amostra | BSL v2 | FLAC -8 | Redução do BSL frente ao Zstd 3 |
|---|---:|---:|---:|
| Saxofone | 920.279 | 645.287 | 34.77% |
| Gravação estéreo | 163.630 | 87.348 | 59.25% |

Nesse primeiro experimento, o FLAC foi verificado nas amostras PCM, não no contêiner WAV completo. Os 24 blocos do sax escolheram delta de 16 bits com rearranjo; a gravação escolheu o mesmo modo em seis de dez blocos. Isso motivou um estudo específico de áudio, não uma alegação de superioridade sobre FLAC.

### Testes exploratórios adicionais

| Amostra | Original | Zstd 3 | XZ-6 | BSL v2 | Redução frente ao Zstd 3 |
|---|---:|---:|---:|---:|---:|
| audio_sample.wav | 16.136 | 13.982 | 13.324 | 13.527 | 3.25% |
| cantina.wav | 132.344 | 109.616 | 101.168 | 94.477 | 13.81% |

Dois WAVs do Gradio foram testados à parte, sem mudar o algoritmo e sem comparar com FLAC. Não representam um conjunto independente.

## Limitações

O conjunto de oito arquivos é pequeno e oportunista. O teste seleciona uma transformação por bloco e não generaliza para música já compactada, jogos ou dados aleatórios. O formato tem metadados de integridade diferentes das referências, e o contêiner por blocos oferece a comparação mais próxima. A busca custa mais que Zstandard direto e carrega arquivos inteiros na memória. O decodificador limita a saída a 128 MiB por padrão; use entradas locais confiáveis. O experimento inicial não registrou todo o ambiente; o seguimento usou Python 3.13.5, NumPy 2.3.5 e libzstd 1.5.7 no Linux x86_64. Os arquivos originais não são redistribuídos.

## Reprodução

Na pasta `compression/`, instale Python, NumPy e a biblioteca de sistema libzstd. Linux é a referência; no Windows, prefira WSL. Consulte o [guia em português](../guides/README.pt-BR.md).

```bash
python -m pip install -r requirements.txt
python -m unittest -v
python bsl_v2.py encode input.wav output.bsl
python bsl_v2.py decode output.bsl restored.wav
python bsl_v2.py benchmark input.wav sample.db --output benchmark.json
```

O benchmark verifica os bytes restaurados. Ele não executa automaticamente a comparação com FLAC. Confira [medições históricas](results.json), [áudio adicional](audio_extra.json) e [testes](test_bsl.py). A interface de linha de comando e a rejeição de modos inválidos não mudam a seleção de transformações.

## Próximos passos e referências

Repetir medições em dados independentes, igualar garantias de integridade e medir recursos da decodificação. Veja os seguimentos de [áudio](AUDIO_RESEARCH.pt-BR.md) e [processamento em fluxo](BSL3_RESEARCH.pt-BR.md). O trabalho não reivindica novidade, prioridade nem prontidão para produção.

- [Bitshuffle](https://github.com/kiyo-masui/bitshuffle)
- [Zstandard](https://github.com/facebook/zstd)
- [FLAC format (Xiph.org)](https://xiph.org/flac/format.html)
- [XZ Utils](https://tukaani.org/xz/)
