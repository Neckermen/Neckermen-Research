[Início](../README.pt-BR.md) · [Compactação](README.pt-BR.md) · [English](BSL3_RESEARCH.md)

# BSL3: experimento de compactação em múltiplas escalas

O BSL3 é um formato experimental separado. BSL2, BSA2 e BSA3 permanecem inalterados. O protótipo usa macroblocos de 1 MiB, 30 transformações reversíveis (24 do BSL2 e seis variantes de diferenças modulares de segunda ou terceira ordem), uma amostra central alinhada de 8 KiB e quatro candidatos de bloco inteiro, incluindo identidade. A representação aninhada usa BSL2 e é opcional. A saída é escolhida pelo tamanho real do payload, com opção de armazenar bytes crus. O modo macro-only evita a busca aninhada. O Zstandard nível 3 é o padrão; a seleção por amostra é heurística. Blocos de até 8 KiB avaliam todos os modos.

Para uma palavra de largura w em bytes, calcule diferenças no anel Z/(2^(8w))Z. Preserve x[0] e substitua x[i] por x[i]−x[i−1]. A soma cumulativa no mesmo anel desfaz a operação, inclusive no caso de estouro modular. Aplique operação e inversa duas ou três vezes para explorar regularidades de ordem maior. O rearranjo permuta os bytes e deixa palavras finais incompletas intactas. A transformação, sozinha, não compacta dados arbitrários.

O formato inclui identificador BSL3 e tamanho original uint64 little-endian. Cada registro tem modo uint8 e tamanho de payload uint32 little-endian. Os tamanhos originais dos macroblocos são implícitos. Modos 0–29 usam transformação e Zstandard; 254 é um contêiner BSL2 e 255 são bytes crus. Os 32 bytes finais são o SHA-256 da entrada, não um mecanismo de autenticação. A CLI verifica a integridade antes de publicar o arquivo via link físico, exige destino inexistente e pressupõe entrada regular de tamanho estável. A API em bytes ainda usa buffer; a decodificação em fluxo tem limite configurável, por padrão 1 TiB. Use entradas de confiança e um limite apropriado; não houve auditoria de segurança.

## Medições

Python 3.13.5, NumPy 2.3.5, Linux x86_64. Três repetições consecutivas com comparação byte a byte. Tempos são somas das medianas por arquivo, sem E/S. As referências têm metadados de integridade distintos. O primeiro grupo tem seis categorias familiares e uma versão do banco PROJ que difere do estudo BSL2; o segundo grupo foi testado sem ajustar a implementação, mas inclui a amostra conhecida cantina. O conjunto não é padronizado nem curado de forma independente.

| Amostra | Original B | Zstd3 B | Zstd9 B | XZ6 B | BSL2 B | BSL3 macro B | BSL3 B |
|---|---:|---:|---:|---:|---:|---:|---:|
| proj.db | 9261056 | 1622195 | 1425450 | 1040964 | 1662938 | 1614573 | 1544705 |
| diamonds.csv | 2772143 | 681852 | 564771 | 445188 | 691905 | 679022 | 679022 |
| astronaut.png | 791555 | 442019 | 432407 | 410112 | 424805 | 431214 | 424854 |
| bash | 1298416 | 649683 | 614392 | 523196 | 657450 | 656050 | 648680 |
| sax.wav | 1536044 | 1410738 | 1414515 | 1292972 | 920279 | 830863 | 830863 |
| recording1.wav | 639020 | 401569 | 388364 | 196272 | 163630 | 156590 | 156590 |
| lfw_subset.npy | 1000080 | 386048 | 354531 | 255376 | 430598 | 386097 | 386097 |
| hubble_deep_field.jpg | 527940 | 517750 | 517538 | 517376 | 517738 | 517799 | 517787 |
| txhousing.csv | 523993 | 150089 | 135999 | 106788 | 144929 | 150138 | 144978 |
| fortran-sf8-15x10x22.dat | 26408 | 3555 | 5627 | 5004 | 1873 | 1873 | 1873 |
| cantina.wav | 132344 | 109616 | 109494 | 101168 | 94477 | 94830 | 94646 |
| Total (arquivos reais) |  | 6375114 | 5963088 | 4894416 | 5710622 | 5519049 | 5430095 |

Nos primeiros seis arquivos: BSL2 2,280019 s, BSL3 1,032441 s e macro-only 0,333003 s. Nos últimos cinco: 0,310346 s, 0,175409 s e 0,069008 s. No total, BSL3 economizou 4,91% frente ao BSL2, mas ficou 10,95% acima do XZ-6 em tamanho, além de ser mais lento que Zstd no arquivo inteiro. Zstd 9 e XZ-6 venceram no total do segundo grupo. Alguns arquivos tiveram ligeira regressão; não há superioridade universal.

Controles sintéticos de 1 MiB: a sequência quadrática x[i]=i*i+3*i+1, em uint64 little-endian, gerou 4.724 B com BSL2, 100 B com BSL3 e 389.566 B com Zstd 3. No ruído de `NumPy default_rng(20261207).bytes(1048576)`: 1.048.700 B, 1.048.625 B e 1.048.609 B. O controle quadrático favorece intencionalmente a transformação; não prova generalização.

O relatório registra oito testes unitários, verificação com compileall, 195 ciclos de codificação e decodificação em cinco métodos e 13 entradas, mais 33 ciclos XZ-6 em 11 entradas reais. Um teste macro-only da CLI com 130 MiB de zeros produziu 7.194 B em 3,60 s e reverteu em 0,82 s. Picos de RSS: 117.580 e 99.212 KiB. Os bytes e o hash conferiram. Uma entrada de zeros não representa desempenho geral.

## Reprodução

Na pasta `compression/`, use o [guia](../guides/README.pt-BR.md) para configurar NumPy e libzstd.

```bash
    python -m unittest test_bsl3 -v
    python bsl3.py encode input.bin output.bsl3
    python bsl3.py decode output.bsl3 restored.bin
    python bsl3.py encode input.bin fast.bsl3 --macro-only
    python bench_bsl3.py input.bin other.bin --output results-local.json
```

Fontes das amostras: pyproj, plotnine, scikit-image, /bin/bash, Gradio e SciPy. As amostras não são redistribuídas; compare o SHA-256 antes de chamar uma medição de reprodução.

| Arquivo | SHA-256 |
|---|---|
| proj.db | a25d85a2ebfc4584eba65186b7c41743b084ce5d391941cbb41c805947b77109 |
| diamonds.csv | 9574730b03aba241d899c4a97511c5061b19358fab89510774fb6c24168345c4 |
| astronaut.png | 88431cd9653ccd539741b555fb0a46b61558b301d4110412b5bc28b5e3ea6cb5 |
| bash | 223fe8564b60636bc738b6178d3ba9a50ef7d791266b0efae6363bb716e4c47f |
| sax.wav | 12ee32c66257e1c98ed0f2f7b708a1eab638ec09f4c69dda3ec1d78047a7be4d |
| recording1.wav | 1d087876795ff2bc8b6e1a872eb9a9b2cca44db1866e9c9fa00df5a2556919ff |
| lfw_subset.npy | 9560ec2f5edfac01973f63a8a99d00053fecd11e21877e18038fbe500f8e872c |
| hubble_deep_field.jpg | 3a19c5dd8a927a9334bb1229a6d63711b1c0c767fb27e2286e7c84a3e2c2f5f4 |
| txhousing.csv | 45d1e81f95bd6ee77f0f3b1e7c873cc8d3856b1325e880c328c88febc6a82286 |
| fortran-sf8-15x10x22.dat | e6886f8e3394708b068a64aa0e1a5450ac1f972855b1fc0a2f912541efd25342 |
| cantina.wav | 2e5f73001b324e413bdcf658fca5485057c333f4198e51e7e86bb2e772cd0973 |

Próximos passos: conjuntos independentes e padronizados, garantias de integridade equivalentes, seleção de contexto, uso de memória, testes adicionais do decodificador e implementação nativa. Sem alegação de novidade ou prontidão para produção.
