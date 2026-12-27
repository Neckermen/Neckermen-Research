<!-- head -->
[Acervo](../../README.pt-BR.md) / NKR-EXP-008 / [English](README.md)

# BSL5 contra os rivais mais fortes

**Como o BSL5 se compara a PAQ, cmix e ferramentas especializadas?**

O PAQ faz arquivos menores na maioria dos casos. O BSL5 vence em imagens PNG e JPEG progressivo, e é mais de cem vezes mais rápido.

Medido. Medições próprias de técnicas conhecidas. Registrado em 27 de dezembro de 2026.

<picture><source media="(prefers-color-scheme: dark)" srcset="../../assets/figures/NKR-EXP-008-pt-dark.svg"><img src="../../assets/figures/NKR-EXP-008-pt-light.svg" alt="Tamanho no BSL5 contra o melhor do PAQ"></picture>
<!-- /head -->

## Resumo
O BSL5 é da mesma família que o PAQ e o cmix, os programas de referência quando o objetivo é o menor arquivo. Comparamos os três em duas coleções padrão, e o BSL5 com o PAQ em 67 arquivos públicos, escolhidos por uma regra publicada antes. O PAQ prevê melhor: fez o arquivo menor em 55 dos 67 casos. O BSL5 venceu onde abre um formato que o PAQ não abre, ou abre melhor: PNG e JPEG progressivo. Também é mais de cem vezes mais rápido.

## Problema
O estudo [NKR-EXP-007](../NKR-EXP-007/README.pt-BR.md) deixou de fora os parentes mais próximos do BSL5 e usou arquivos privados. Como ele se sai contra eles, em arquivos que qualquer pessoa pode baixar?

## Fundamentação
Todos esses programas preveem um bit por vez e misturam muitos palpites. PAQ e cmix usam muito mais palpites por bit, por isso demoram muito mais. As ferramentas especializadas conhecem um só formato: o JPEG XL reempacota imagens JPEG e o FLAC guarda som. Um arquivo já comprimido precisa primeiro ser aberto e depois refeito idêntico, e cada programa consegue abrir coisas diferentes.

## Evidência
**Prova cega.** O [protocolo](../../compression/corpus/PROTOCOL.pt-BR.md) foi publicado primeiro. O identificador daquele commit, `88e6de4`, decidiu depois a ordem dos arquivos. O histórico foi reescrito em 27 de dezembro de 2026, sem mudar os arquivos, e o mesmo commit agora é o [7a8b5c4](https://github.com/Neckermen/Neckermen-Research/commit/7a8b5c49bf0201bcd38327e32d2f358eca202b0d). O identificador original continua no manifesto, mas o histórico sozinho não prova mais que ele veio antes da escolha. Tamanhos em bytes, 67 arquivos, 15.525.303 no original:

| Programa | Bytes | BSL5 contra ele |
|:--|--:|--:|
| BSL5 `maximo` | 5.507.946 | |
| **BSL5 `padrao`** | **5.649.513** | |
| paq8px v218, -8 | 5.746.090 | −1,7% |
| precomp e depois XZ | 7.856.480 | −28,1% |
| ZPAQ, -m5 | 9.326.970 | −39,4% |
| XZ, nível 9e | 9.585.204 | −41,1% |
| Brotli 11 | 9.603.094 | −41,2% |
| Zstandard 22 | 9.819.308 | −42,5% |

**Coleções padrão.** As linhas com "publicado" trazem números dos próprios autores. As outras foram medidas aqui.

| Coleção e programa | Bytes | BSL5 contra ele |
|:--|--:|--:|
| Canterbury, BSL5 `padrao` | 353.255 | |
| Canterbury, paq8px v218 -8 | 301.464 | +17,2% |
| Canterbury, cmix v21, publicado | 291.395 | +21,2% |
| Canterbury, XZ 9e | 493.080 | −28,4% |
| Silesia, BSL5 `padrao` | 35.567.209 | |
| Silesia, paq8px v218 -12L, publicado | 27.541.219 | +29,1% |
| Silesia, precomp e cmix v21, publicado | 28.261.094 | +25,9% |
| Silesia, XZ 9e | 48.456.004 | −26,6% |

Todo arquivo medido aqui foi recuperado byte a byte. Na prova cega, o paq8px rodou nas máquinas do GitHub. Todo o resto rodou aqui e lá, e todos os tamanhos bateram. Nosso total do paq8px na Canterbury é o mesmo que os autores publicam.

## Resultados
**A pequena vantagem sobre o paq8px engana.** Ela vem só dos arquivos PNG. Sem eles, o BSL5 fica 13,3% maior.

**Um rival mais justo muda o quadro.** O paq8px só reabre um PNG quando consegue refazê-lo com a biblioteca zlib comum, e aqui ele quase não os diminuiu. Por isso, depois da prova, deixamos o precomp abrir os arquivos primeiro e entregamos o resultado ao paq8px. Ficando com o melhor dos dois em cada arquivo, o PAQ passa à frente no total: o BSL5 fica 9,3% maior nos 66 arquivos medidos. Nos PNG, o BSL5 continua 28,9% menor e vence em todos os 7.

**No JPEG, abrir decide.** Nos 5 arquivos JPEG comuns, que os dois abrem, o paq8px vence sempre, por 3,5% no total. Nos 3 progressivos, que ele guarda quase como estão, o BSL5 fica 20,1% menor.

**Contra as ferramentas especializadas, o BSL5 venceu.** Ficou 11,1% menor que o JPEG XL em 8 arquivos JPEG e 28,5% menor que o FLAC em 3 sons. Essas ferramentas foram feitas para abrir rápido, o que o BSL5 não faz.

**Tempo.** Compactar e restaurar a Canterbury levou 5,6 segundos com o BSL5, 2,4 com o XZ e 766 com o paq8px, na mesma máquina, com duas linhas de execução.

## Limitações
São no máximo oito arquivos de cada tipo e só três sons, pouco para generalizar. O PyPI guarda programas, não arquivos de uso doméstico. O cmix pede 32 GB de memória e não coube na nossa máquina, então os números dele são os publicados. Os números da Silesia publicados para o paq8px usam um ajuste mais forte que o que rodamos. A combinação de precomp com paq8px não estava no protocolo e não foi medida em png-4, que se abre em um conteúdo muito grande. Um pacote novo pode conter arquivos antigos.

## Questões abertas
- Quanto o BSL5 ganharia com mais palpites por bit, e a que custo de tempo?
- Se o paq8px conseguisse abrir estes PNG como imagens, também venceria ali?

## Referências
- [Protocolo](../../compression/corpus/PROTOCOL.pt-BR.md), [lista de arquivos](../../compression/corpus/manifest.json) e [tamanho de cada arquivo](../../compression/comparison_results.json)
- [paq8px, com as medições dos autores](https://github.com/hxim/paq8px)
- [B. Knoll. cmix, com as medições do autor](https://www.byronknoll.com/cmix.html)
- [Precomp](https://github.com/schnaader/precomp-cpp), [ZPAQ](https://github.com/zpaq/zpaq), [coleção Canterbury](https://github.com/pfalcon/canterbury-corpus) e [coleção Silesia](https://github.com/MiloszKrajewski/SilesiaCorpus)

<!-- foot -->
## Rodar a verificação

Este programa recalcula os números citados aqui. [verify.py](verify.py), [resultados salvos](results.json).

```bash
python studies/NKR-EXP-008/verify.py
```
<!-- /foot -->
