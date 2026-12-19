[Início](../README.pt-BR.md) · [Compactação](README.pt-BR.md) · [English](AUDIO_RESEARCH.md)

# Pesquisa de áudio: experimentos 003–004

Esta série estende o BSL2 para compactação reversível de WAV PCM16. BSA2 e BSA3 são formatos experimentais; o protótipo genérico permanece inalterado.

## Fundamentos e método

As referências são *Fundamentos de Matemática Elementar*, volume 3 (Trigonometria, pp. 145–146, Hygino H. Domingues, “Fourier, o Som e a Trigonometria”), volume 4 (relações de recorrência) e volume 11 (medidas de dispersão). Elas motivam periodicidade, recorrências discretas e análise de resíduos. Não prescrevem um algoritmo de compactação. Gravações não são necessariamente periódicas, e uma aproximação por Fourier não preserva amostras arbitrárias. Nenhum PDF do livro é redistribuído.

O BSA2 separa canais PCM e compara canais independentes com a representação esquerdo/diferença. Testa diferenças finitas até ordem quatro, mapeamento ZigZag, rearranjo de bits ou bytes, Zstandard e Rice. O BSA3 acrescenta recorrências lineares de ordem 2, 4, 8, 12 ou 16 e atrasos candidatos obtidos por autocorrelação. FFT e mínimos quadrados são usados apenas na busca do codificador. Os coeficientes são inteiros de 16 bits com 12 bits fracionários. A previsão é `floor(sum(c[j] * x[i-lag[j]]) / 4096)`; o histórico ausente vale zero. O resíduo é calculado módulo 65.536 e o decodificador refaz a mesma previsão inteira. O codificador conta os metadados de cada candidato e também compara com o BSA2 completo. Cada bloco tem até 4.096 quadros por canal.

O formato retém bytes antes e depois do primeiro bloco de dados, inclusive metadados. Guarda tamanho e SHA-256; os experimentos também comparam todos os bytes reconstruídos.

## Resultados

Seis gravações reais instaladas localmente, sem dados sintéticos nesta medição. Tamanhos completos em bytes.

| Amostra | Original | BSL v2 | BSA2 | BSA3 | FLAC -8 |
|---|---:|---:|---:|---:|---:|
| audio_sample | 16.136 | 13.527 | 12.367 | 11.912 | 11.876 |
| cantina | 132.344 | 94.477 | 84.406 | 83.293 | 80.862 |
| recording1 | 639.020 | 163.630 | 100.803 | 82.052 | 79.220 |
| sax | 1.536.044 | 920.279 | 708.500 | 661.630 | 637.159 |
| test_audio | 47.148 | 40.106 | 36.050 | 35.992 | 35.347 |
| pyannote sample | 960.104 | 514.049 | 408.027 | 339.818 | 306.837 |
| **Total** | **3.330.796** | **1.746.068** | **1.350.153** | **1.214.697** | **1.151.301** |

O BSA3 ficou 30,43% abaixo do BSL2 e 10,03% abaixo do BSA2, mas 5,51% acima do FLAC. O BSA3 e o FLAC reconstruíram os seis WAVs byte a byte; no FLAC usou-se `-8 --no-padding --keep-foreign-metadata` na codificação e `--keep-foreign-metadata` na decodificação. Esse teste verifica o contêiner, ao contrário da comparação PCM do BSL2. Os formatos usam metadados de integridade diferentes. As gravações foram reutilizadas no desenvolvimento; não há demonstração de generalização, novidade ou significância estatística.

## Reprodução

Na pasta `compression/`, com as dependências do [guia](../guides/README.pt-BR.md):

```bash
python bsl_audio.py encode input.wav out.bsa2
python bsl_audio.py decode out.bsa2 restored.wav
python bsl_audio_final.py encode input.wav out.bsa3
python bsl_audio_final.py decode out.bsa3 restored-final.wav
```

O decodificador BSA3 também aceita BSA2. Rode [benchmark_audio.py](benchmark_audio.py) com gravações próprias. Os metadados das entradas originais estão em [audio_study_results.json](audio_study_results.json); não redistribuímos as amostras.

## Limitações e próximos passos

Apenas RIFF WAV PCM16, um ou dois canais; sem auditoria de segurança; saída limitada a 128 MiB; processamento do arquivo inteiro e laços em Python. A amostra tem só seis arquivos e os tempos foram observações únicas; a busca BSA3 foi mais lenta que BSA2 e FLAC. Variância menor dos resíduos não garante saída menor. Conjunto independente, Rice/ANS por partições, tamanhos adaptativos de blocos e versão nativa são propostas, não resultados.

## Referências

- IETF, [RFC 9639: Free Lossless Audio Codec](https://www.rfc-editor.org/rfc/rfc9639.html), 2024. Integer prediction and Rice residual coding are established techniques.
- Julius O. Smith III, [Spectral Audio Signal Processing](https://www.dsprelated.com/freebooks/sasp/).
- David J. C. MacKay, [Information Theory, Inference, and Learning Algorithms](https://www.inference.org.uk/mackay/itila/book.html).
- Jeff Erickson, [Algorithms](https://jeffe.cs.illinois.edu/teaching/algorithms/).

Registro de dezembro de 2026. Nenhuma licença de software foi escolhida.
