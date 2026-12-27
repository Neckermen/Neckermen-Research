[Início](../README.pt-BR.md) · [Compactação](README.pt-BR.md) · [English](BSL5_RESEARCH.md)

# BSL5: um modelo que aprende enquanto lê

O BSL5 é um formato experimental sem perdas. Ele descreve cada trecho como programa, parâmetros e resíduo, e lê também BSL2, BSL3 e BSL4. As versões anteriores não mudaram. O BSL4 não tinha sido publicado: [bsl_max.py](bsl_max.py) e [predictors.py](predictors.py) entram agora porque o leitor e as comparações dependem dele.

O resumo está no estudo [NKR-EXP-007](../studies/NKR-EXP-007/README.pt-BR.md).

## Uso

Requer Python 3.12 ou mais novo e NumPy. A biblioteca para Windows de 64 bits acompanha o código. No Linux e no macOS, compile uma vez com `./build_bsl5.sh`, que pede um Rust instalado. Só testamos Windows e Linux em processadores Intel e AMD de 64 bits. Na pasta `compression/`:

```bash
python bsl5.py compactar entrada.bin arquivo.bsl5
python bsl5.py compactar --perfil maximo entrada.bin arquivo.bsl5
python bsl5.py extrair arquivo.bsl5 restaurado.bin
```

Também dá para arrastar um arquivo para `BSL5.cmd`. O comando extrai e compara antes de gravar o resultado, e nunca sobrescreve. Para uma pasta, junte antes com `tar -cf pasta.tar pasta`.

| Perfil | O que faz | Quando usar |
|---|---|---|
| `leve` | Os contextos mais importantes de cada programa | Arquivos grandes |
| `padrao` | Programas quase completos | Uso normal |
| `maximo` | Programas completos e busca de contextos para cada arquivo | Arquivar uma vez |
| `rapido` | Registros BSL4, feitos com Zstandard, dentro de um contêiner BSL5 | Quando só a extração rápida importa |

`--linhas N` muda o tempo e nunca os bytes gravados. `--autossuficiente` grava os programas no próprio arquivo, sem depender do catálogo. O perfil `rapido` e os formatos antigos pedem a libzstd.

### O que há no arquivo

Todo arquivo `.bsl5` começa com as quatro letras `BSL5` e **os primeiros 16 bytes do SHA-256** do original, não o hash inteiro, de 32 bytes. Depois vem uma árvore de trechos. Dezesseis bytes bastam para acusar um estrago acidental. Eles não provam quem fez o arquivo.

O perfil `rapido` não produz um arquivo BSL4. Ele grava o mesmo cabeçalho BSL5, e o conteúdo é um único trecho de registros BSL4. Um leitor antigo de BSL4 não o abre. Se os registros não diminuem o arquivo, ficam guardados os bytes originais.

## Como funciona

1. **Abrir.** Fluxos deflate (ZIP, PNG, gzip, PDF) e JPEG são desfeitos quando dá para refazê-los bit a bit. O que o gerador previsto não explica vai como correção.
2. **Partir.** Cabeçalhos conhecidos e mudanças de comportamento dividem o arquivo. Sons e imagens cruas saem do meio de outros dados e se juntam aos do mesmo formato.
3. **Propor.** Detectores baratos sugerem período, largura de linha, canais, recorrências e casas decimais.
4. **Eliminar.** Os planos correm em amostras curtas, e os melhores, em amostras maiores.
5. **Codificar.** O modelo prevê bit a bit, e um codificador aritmético grava a surpresa.

O custo de um bit y é −log₂ p(y). Cada contexto dá um voto xᵢ, em logito, e a previsão é p = σ(Σ wᵢ·xᵢ), com uma segunda camada que junta vários conjuntos de pesos. Depois de cada bit, wᵢ recebe taxa·(y − p)·xᵢ. O leitor repete as contas, então os pesos não são gravados.

Em sons, imagens e séries, uma regressão recursiva prevê o valor seguinte, e só a diferença é gravada. As contas usam apenas operações IEEE em ordem fixa, por isso a volta é exata.

Os sete programas do [catálogo](catalogo.py) são fórmulas de contexto, sem dados de treino, dicionário nem pesos aprendidos. Gravá-los no próprio arquivo custou 0,6% nos arquivos avulsos.

## Medições

Python 3.14.7, NumPy 2.5.5, Zstandard 1.5.7, Ryzen 9 5900XT, Windows 11. Os arquivos vieram de programas instalados, escolhidos por regra fixa. O código foi congelado antes de cada prova, e cada uma foi aberta uma única vez.

| Prova | Arquivos | Original | XZ 9e | BSL4 | BSL5 `padrao` | Contra o XZ | Contra o BSL4 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Arquivos avulsos | 86 | 10.542.757 | 2.884.556 | 2.854.477 | **2.236.278** | −22,5% | −21,7% |
| Pastas e pacotes | 28 | 29.909.431 | 10.488.204 | 10.082.411 | **4.784.748** | −54,4% | −52,5% |
| Programas e pastas de sons | 20 | 8.725.794 | 3.835.624 | 3.420.198 | **2.195.794** | −42,8% | −35,8% |

Com o mesmo peso para cada arquivo, a redução média contra o XZ é de 25,6%, 45,5% e 27,9%.

Todos os métodos nos 86 arquivos avulsos:

| Método | Bytes | BSL5 `padrao` contra ele |
|---|---:|---:|
| BSL5 `maximo` | 2.188.998 | |
| **BSL5 `padrao`** | **2.236.278** | |
| BSL5 `leve` | 2.359.599 | |
| BSL4 | 2.854.477 | −21,7% |
| XZ 9e | 2.884.556 | −22,5% |
| Brotli 11 | 2.963.598 | −24,5% |
| Zstandard 22 | 3.088.673 | −27,6% |
| BZip2 | 3.347.708 | −33,2% |
| BSL3 | 3.420.128 | −34,6% |
| BSL2 | 3.553.629 | −37,1% |

### Velocidade e memória

Seis arquivos, 33,7 MB ao todo: código, som, JPEG, PNG, um programa e uma biblioteca. Uma medida por arquivo, 8 linhas, com outros programas abertos na máquina.

| Método | Bytes | Compactar, MB/s | Extrair, MB/s | Pico de memória, MB |
|---|---:|---:|---:|---:|
| BSL5 `maximo` | 8.559.036 | 0,14 | 0,67 | 1.307 |
| BSL5 `padrao` | 8.803.848 | 1,3 | 1,6 | 1.624 |
| BSL5 `leve` | 9.460.520 | 2,0 | 3,3 | 1.232 |
| BSL4 | 12.895.243 | 0,19 | 51 | 37 |
| XZ 9e | 13.070.704 | 2,9 | 59 | 226 |
| Zstandard 19 | 13.776.381 | 2,9 | 301 | 92 |

### O que cada prova mostrou

Depois de cada prova apareceram defeitos. Com a correção, aqueles arquivos passaram a contar como desenvolvimento, e a prova seguinte usou outros. Por isso as três linhas da primeira tabela vêm de três momentos do código.

- **Antes delas**, uma primeira rodada com outros arquivos e séries geradas mostrou que o detector de período se confundia com múltiplos dele.
- **Arquivos avulsos.** O comando recusava arquivos que crescem mais de 64 vezes ao abrir, e repetições muito distantes passavam despercebidas.
- **Pastas e pacotes.** Só o primeiro som de um pacote era reconhecido.
- **Programas e pastas de sons.** Sons com outro bloco antes do formato não eram vistos, e o BSL4 ganhou em uma pasta: 249.878 contra 284.156 bytes. Com a correção, ela caiu para 106.795. **Essa última correção não passou por uma prova nova.**

O código publicado aqui dá 2.232.148, 4.614.834 e 1.841.079 bytes nos mesmos arquivos. Esses números já não servem de prova, porque foram esses arquivos que mostraram os defeitos.

### Quanto cada parte rende

Aumento do tamanho ao desligar uma parte por vez, em arquivos já conhecidos:

| Sem esta parte | 59 arquivos avulsos | 48 pacotes e programas |
|---|---:|---:|
| Abrir deflate e JPEG | +26,6% | +81,2% |
| Os contextos escolhidos, só os clássicos | +12,6% | |
| Um programa por tipo de dado | +11,1% | |
| Transformações numéricas | +7,7% | |
| Regressão recursiva | +4,8% | |
| Programa para código de máquina | +2,7% | |
| Dividir por conteúdo | +1,0% | +11,5% |
| Reunir sons e imagens cruas | 0 | +10,3% |

Células vazias não foram medidas. As partes restantes renderam até 0,5% cada.

### O que não deu certo

| Hipótese | Resultado |
|---|---|
| Pesos iniciais treinados em vez de iguais | −0,02% a −0,05%: não paga virar parte do formato |
| Trocar a contagem de um contexto pelo último byte visto | +2,1% |
| Treinar cada grupo de pesos pelo erro da mistura inteira | +5,8% |
| Ordenar por extensão os membros de um tar | De −8,9% a +12,2%, sem modo barato de prever |
| Mais pedaços na amostra que escolhe o plano | +0,02% a +0,05%, com perdas de até 4,5% |

## Verificação

O código publicado passou por 38 testes no Python 3.14 e no 3.12, no Windows, e no Python 3.13, no Linux. No Linux um teste falhou de início: ele escondia a biblioteca libzstd de um jeito que só funcionava no Windows. O teste foi corrigido e o formato não mudou. Em outro processo, 762 arquivos voltaram idênticos nos perfis `leve` e `padrao`, e 648 no `maximo`. Os bytes gravados foram os mesmos com 1, 2, 5, 6 e 8 linhas de execução. Cerca de 86 mil arquivos estragados de propósito, dos formatos novo e antigos, resultaram em recusa ou no original, nunca em dados errados. Isso não substitui uma auditoria de segurança.

## Limites

- A extração é dezenas de vezes mais lenta que a do XZ. Para dados lidos o tempo todo, o Zstandard é a escolha certa.
- Arquivos grandes pedem de 1,2 a 2 GB de memória. Se ela acabar, o processo pode encerrar sem mensagem clara.
- Brotli, WebP, GIF e Zstandard não são abertos.
- PAQ e cmix, os parentes mais próximos do BSL5, fazem arquivos menores. Veja a comparação no [NKR-EXP-008](../studies/NKR-EXP-008/README.pt-BR.md).
- O formato é experimental: guarde o original do que importa. Os 16 bytes do SHA-256 acusam estragos e não autenticam.
- Os arquivos das três provas não são redistribuídos, porque pertencem a programas instalados. As [medidas](bsl5_results.json) trazem o tipo, o tamanho e o SHA-256 de cada entrada.

## Reprodução

Na pasta `compression/`:

```bash
python -B -X utf8 -m unittest test_bsl5
python -B -X utf8 stress_bsl5.py 1 60
```

O primeiro comando roda os testes. O segundo monta entradas ao acaso por 60 segundos, confere a volta e estraga os arquivos. `build_bsl5.cmd`, ou `build_bsl5.sh` fora do Windows, recompila a [biblioteca nativa](bsl5_nucleo/src/lib.rs) com um Rust já instalado. O código e os comentários estão em português.

Na raiz, `python studies/NKR-EXP-007/verify.py` refaz os totais e as porcentagens a partir das medidas.
