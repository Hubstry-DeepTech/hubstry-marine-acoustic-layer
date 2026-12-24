# Pré-registro de H3: conferência automática de detecções de baleia-azul e baleia-fin

**ID do protocolo:** `HMAL-PREREG-2026-001-H3`
**Versão:** `1.4.0-draft`, revisão R1 (emenda de 24/12/2026 ao pré-registro `lab/PREREGISTRATION.md`, v1.3.2-draft)
**Status:** PROPOSTA — não congelada. Nenhuma execução está autorizada por este documento.
**Autor e responsável pelas decisões:** Guilherme Gonçalves Machado (Hubstry Deep Tech)
**Semente:** `MASTER_SEED = 20261106`

> **Alcance.** H3 é uma hipótese de engenharia: pergunta se uma etapa de conferência ajuda a separar detecções corretas de detecções falsas. Nenhum resultado de H3 é evidência de H1, de organização biológica dos chamados ou de vantagem energética. H1 permanece `H1_NOT_OPERATIONALIZABLE_THIS_PHASE`, e esta base não é candidata a H1.

## 1. O que muda e por quê

| Ponto | v1.3.2 (Seção 6.4) | Esta emenda |
|---|---|---|
| Origem das detecções | PAMGuard | Detector simples, aberto e especificado aqui (Seção 5). Motivo: reprodução integral sem intervenção manual |
| Base | Não definida | 2026 BioDCASE Task 2: Development set, v2 (Seção 3) |
| Espécies | Baleia-azul | Baleia-azul e baleia-fin, **somente para H3** |
| Critério | AUC > 0,65 como meta exploratória | Critérios da Seção 8. A meta anterior deixa de decidir o resultado |
| Papel do método harmônico | Não separado | Testado à parte, contra um modelo sem ele e contra um dicionário de controle |

Golfinhos e demais odontocetos continuam fora do escopo. O PAMGuard não foi avaliado, e nenhum resultado poderá ser descrito como comparação com ele.

## 2. O que já foi visto antes deste registro

Para que a emenda possa ser julgada, declara-se o que já é conhecido:

- **Inventário das duas partes da base**, inclusive a de teste: número de gravações, horas, formato e contagem de anotações por classe e por sítio-ano ([execução 51465656201](https://github.com/Hubstry-DeepTech/hubstry-marine-acoustic-layer/actions/runs/51465656201)).
- **Conferência das anotações das duas partes**: rótulos, limites de tempo e de frequência e repetições ([execução 51591797524](https://github.com/Hubstry-DeepTech/hubstry-marine-acoustic-layer/actions/runs/51591797524)).
- **Resultados publicados por terceiros** sobre a mesma parte de teste, como os sistemas de referência do BioDCASE.

O áudio foi lido somente para cabeçalho e hash. Não foi calculado espectro, aplicado detector nem estimada métrica de desempenho em nenhuma das partes. Os limiares da Seção 8 são escolhas de relevância prática do autor, não derivadas da base (justificativa na Seção 6.3).

## 3. Base, proveniência e licença

| Item | Registro |
|---|---|
| Fonte | Jean-Labadye, L. et al. (2026), *2026 BioDCASE Task 2: Development set*, v2, [DOI 10.5281/zenodo.18832958](https://doi.org/10.5281/zenodo.18832958) |
| Origem primária | Miller, B. S. et al. (2020), *AcousticTrends_BlueFinLibrary*, Australian Antarctic Data Centre, [DOI 10.26179/5e6056035c01b](https://doi.org/10.26179/5e6056035c01b); artigo: [10.1038/s41598-020-78995-8](https://doi.org/10.1038/s41598-020-78995-8) |
| Licença | CC BY 4.0, declarada no Zenodo, nos metadados do DOI (DataCite) e na página da origem primária. Os metadados DataCite da origem primária não trazem licença; vale a página da instituição. Exige atribuição, link da licença e indicação das modificações |
| Pacote | `2026_BioDCASE_development_set.zip`, 5.591.313.490 bytes |
| MD5 publicado pela origem | `1105fa1f707fe9f270ccc3ad05ddb7d0` |
| SHA-256 calculado na recepção | `8d12a38d18488c4611605a6434307445d4f0123e4d3e87676dad8a05378fd57d` |
| SHA-256 da lista de hashes das gravações | `43e625d8d3f765215e4142039bc51d790722765abdc3c3ceeea5094571309e70` |
| Conteúdo | 6.591 gravações, 1.878,9 h, 250 Hz, mono, ponto flutuante de 32 bits; 76.195 anotações |

**Requisitos da emenda 1.3.2 (Seção 2.1, item 4).** Escritos para H1, são aplicados aqui também a H3: versão exata, acesso público, licença, sinais presentes, rótulos independentes do HMAL, prazo, viabilidade de processamento e leitura do material real. Os seis primeiros e o último têm evidência nesta seção e nas execuções citadas. A viabilidade de processamento está demonstrada para baixar e catalogar, **não** para o detector.

**Divergência entre a página e o pacote.** A comparação linha a linha localizou as diferenças:

| Item | Tabela do Zenodo | Pacote conferido |
|---|---:|---:|
| Anotações de elephantisland2013 | 21.966 | 21.964 |
| Anotações dos outros dez sítios-ano | iguais | iguais |
| Total de anotações | 76.197 | 76.195 |
| Gravações de elephantisland2014 | 2.595 | 2.592 |
| Total de gravações de ajuste declarado na mesma tabela | 6.004 | 6.004 |

As duas anotações a menos estão só em elephantisland2013, no ajuste; o teste não é afetado. A página informa que a edição de 2026 removeu duas caixas truncadas com menos de 0,286 s, sem dizer de qual conjunto. A quantidade coincide, e a explicação provável é uma tabela não atualizada, mas isso é **inferência, não confirmação**. As 2.595 gravações são erro da própria tabela, cujas linhas somam 6.007, e não 6.004. Vale a contagem do pacote, fixado por hash.

**Atribuição a acompanhar qualquer dado derivado:** "Contém dados de Jean-Labadye et al. (2026), *2026 BioDCASE Task 2: Development set*, v2, DOI 10.5281/zenodo.18832958, derivados de Miller et al. (2020), DOI 10.26179/5e6056035c01b, sob licença CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Modificações: [descrever]." A licença vale para os dados, não para o código do HMAL.

**Grupos de classes**, conforme a base: `ABZ` (bma, bmb, bmz), `D` (bmd, bpd) e `BP` (bp20, bp20plus).

## 4. Divisão dos dados e prevenção de vazamento

| Papel | Sítio-ano | Gravações | Horas | Anotações |
|---|---|---:|---:|---:|
| Ajuste | ballenyislands2015 | 205 | 204,0 | 2.222 |
| Ajuste | casey2014 | 194 | 193,9 | 6.866 |
| Ajuste | elephantisland2013 | 2.247 | 187,3 | 21.964 |
| Ajuste | elephantisland2014 | 2.592 | 216,0 | 20.964 |
| Ajuste | greenwich2015 | 190 | 31,8 | 1.128 |
| Ajuste | kerguelen2005 | 200 | 200,0 | 2.960 |
| Ajuste | maudrise2014 | 200 | 83,3 | 2.360 |
| Ajuste | rosssea2014 | 176 | 176,0 | 104 |
| **Teste** | casey2017 | 187 | 186,9 | 3.263 |
| **Teste** | kerguelen2014 | 200 | 199,8 | 8.822 |
| **Teste** | kerguelen2015 | 200 | 199,9 | 5.542 |

É a divisão original da base (`train` → ajuste, `validation` → teste), sem remanejamento.

1. **Tudo o que se escolhe, escolhe-se no ajuste:** faixas, limiares, médias, desvios, coeficientes e pontos de corte.
2. **Validação interna por sítio-ano:** no ajuste, cada sítio-ano é previsto por um procedimento que não o viu. **Tudo** é refeito sem ele: faixas, limites de duração, limiar do detector, padronização e coeficientes. Nunca se divide por janela, evento ou gravação.
3. **Teste aberto uma única vez**, após o congelamento (Seção 10). Antes disso, o código não pode ler áudio nem anotação de teste; o programa recusa esses caminhos sem o identificador do congelamento.
4. **Atributos calculados só do áudio da detecção.** Classe, limites da anotação, sítio e ano nunca entram no modelo.
5. **Áudio repetido:** nenhuma gravação com hash idêntico aparece nas duas partes (conferido na execução 51591797524).
6. **Limite declarado:** Casey e Kerguelen aparecem nas duas partes, em anos diferentes. O teste mede outro ano, não um local novo. A análise de sensibilidade S1 (Seção 9) retira casey2014 e kerguelen2005 do ajuste.

**Situação da verificação de vazamento em 24/12/2026:**

| Via possível | Situação |
|---|---|
| Mesmo sítio-ano nas duas partes | Não ocorre |
| Gravação idêntica nas duas partes | Não ocorre (comparação de hash) |
| Mesmo local em anos diferentes | **Ocorre** em Casey e Kerguelen; tratado em S1 |
| Trechos sobrepostos no tempo, no mesmo local, com arquivos diferentes | **Não verificado.** Os anos nominais diferem; a conferência por horário é obrigatória no congelamento, e qualquer sobreposição aciona `STOP_LEAKAGE` |
| Escolhas feitas com o teste | Não houve; nenhum detector existe |
| Conhecimento prévio de resultados de terceiros | Existe e está declarado na Seção 2 |
| Mesmo anotador nas duas partes | Não verificado; a coluna de anotador será contada no congelamento e relatada |

O conjunto de avaliação do desafio BioDCASE não será usado nem consultado; fica reservado para uma eventual confirmação, sob novo registro.

## 5. Procedimento fixo

### 5.1 Inclusão e exclusão

**Entram** todas as gravações do pacote com hash conferido e todas as anotações das sete classes.

**Saem**, por regra anterior a qualquer resultado e com registro nominal:

- gravação com valor não finito ou sinal constante em toda a duração;
- a segunda cópia de anotação idêntica (uma ocorrência conhecida, em kerguelen2015).

**Ficam, com sinalização:** anotações com frequência máxima acima de 125 Hz (seis conhecidas; o valor é limitado a 125 Hz só no cálculo de faixas) e gravações com possível saturação, isto é, 0,1% ou mais das amostras iguais ao valor absoluto máximo.

Se as exclusões passarem de 1% das gravações de qualquer sítio-ano, a execução para (Seção 7). Nenhuma exclusão pode ser criada depois da abertura do teste.

### 5.2 Detector

Um detector de energia por grupo de classes, deliberadamente simples:

1. Espectrograma com janela de Hann de 256 amostras, avanço de 64 e potência em dB.
2. Subtração do fundo: mediana de cada frequência em janela móvel centrada de 120 s, truncada nas bordas.
3. Faixa do grupo: percentil 10 da frequência mínima e percentil 90 da máxima das anotações, calculados por sítio-ano do ajuste e resumidos pela mediana.
4. Escore: média do excesso em dB na faixa, suavizada em três quadros.
5. Evento: quadros seguidos acima do limiar, unindo intervalos de até 0,5 s, com duração entre os percentis 1 e 99 das anotações do grupo no ajuste.
6. Limiar: entre 1,0 e 10,0 dB, em passos de 0,5, o de maior recall no ajuste com precisão de pelo menos 0,10, ambas em média entre sítios-ano. Empate: o maior limiar.

### 5.3 Acerto e erro

Detecção e anotação do mesmo grupo formam par quando a sobreposição temporal (IoU, interseção sobre união) é de pelo menos 0,3, um para um, por IoU decrescente; empate pelo início mais cedo. Detecção sem par é **falso positivo (FP)**; anotação sem par é perda.

"Falso positivo" significa *não anotado pelo especialista*. Cada sítio-ano teve um único anotador, e uma parte dos FP pode ser chamado real não marcado. Não haverá revisão manual para reclassificá-los.

### 5.4 Conferência: três modelos

Para cada detecção, no trecho ampliado em 0,5 s de cada lado (mínimo de 4 s), localizam-se os dois maiores picos espectrais entre 10 e 120 Hz, separados por pelo menos 3 Hz e com 3 dB ou mais acima do fundo. A razão `q` é a frequência maior sobre a menor. Trata-se de um descritor de engenharia da detecção, não da razão `q_r` de H1.

| Modelo | Atributos | Papel |
|---|---|---|
| **M0** | Escore máximo e médio, duração (ln), largura de faixa com 90% do excesso, centroide espectral, `ln q` e indicador de par ausente | Conferência **sem** o método harmônico |
| **M1** | M0 + erro de projeção de `q` em `H_16` | Conferência **com** o método harmônico |
| **M2** | M0 + erro de projeção de `q` em `D_log` | Controle: dicionário sem estrutura racional, com os mesmos 159 pontos |

O erro usado é `log10(1 + ε_ppm)`, com `H_16`, `D_log` e `ε_ppm` das Seções 3 e 5.1 do pré-registro principal. Sem segundo pico, `ln q` e o erro valem zero nos três modelos. Como M0 já contém `ln q`, M1 só melhora se a posição de `q` em relação às razões simples trouxer informação própria.

Cada modelo é uma regressão logística por grupo, com atributos padronizados no ajuste, penalidade L2, `C = 1,0` e sem busca de parâmetros. O ponto de corte é o maior que perde no máximo 1 ponto percentual de recall na validação interna do ajuste.

## 6. Hipóteses, medidas e unidade estatística

### 6.1 Medidas e denominadores

**Detector de referência:** o da Seção 5.2, já com faixas e limiar congelados, **sem** conferência. Toda redução é medida em relação a ele, nas mesmas gravações.

**Estrato `s`:** grupo × sítio-ano de teste (até nove). Em cada estrato:

| Medida | Fórmula | Denominador |
|---|---|---|
| Redução de falsos positivos | `RFP = 1 − FP_M0 / FP_ref` | `FP_ref`: detecções do detector de referência sem par |
| Recall de referência | `R_ref = VP_ref / A` | `A`: anotações incluídas do estrato |
| Recall após a conferência | `R_M0 = VP_M0 / A` | O mesmo `A` |
| Perda de recall | `ΔR = 100 × (R_ref − R_M0)`, em pontos percentuais | — |
| Perda relativa (só relatada) | `1 − VP_M0 / VP_ref` | `VP_ref` |
| AUC | Fração dos pares acerto–FP em que o acerto recebe escore maior; empate vale meio | `VP_ref × FP_ref` pares |

A conferência só descarta detecções; não cria nem reposiciona. O pareamento com as anotações é feito uma vez, sobre as detecções de referência, e não é refeito.

O valor final de cada medida é a **média simples dos estratos avaliáveis**, para que Kerguelen, com mais anotações, não domine o resultado. Estrato avaliável: pelo menos 50 detecções corretas, 50 FP, 10 dias UTC e 8 semanas distintas. Os valores por estrato são sempre publicados.

### 6.2 Hipóteses

**H3a — a conferência é útil?** Compara o detector de referência com o mesmo detector seguido de M0.

- **Nula (H0a):** `RFP < 20%` **ou** `ΔR > 2` pontos percentuais.
- **Alternativa (H1a):** `RFP ≥ 20%` **e** `ΔR ≤ 2` pontos percentuais.

**H3b — o método harmônico acrescenta algo?** `Δ1 = AUC(M1) − AUC(M0)`; `Δ2 = AUC(M1) − AUC(M2)`.

- **Nula (H0b):** `Δ1 ≤ 0,01` **ou** `Δ2 ≤ 0`.
- **Alternativa (H1b):** `Δ1 > 0,01` **e** `Δ2 > 0`.

**Ordem fixa:** H3a primeiro. H3b só recebe decisão se H3a for aprovada; caso contrário, é apenas descrita. Cada hipótese exige que **todas** as suas condições sejam satisfeitas, cada uma pelo limite do intervalo bilateral de 95%, ou seja, 2,5% de um lado. Com essa exigência conjunta e a ordem fixa, não se aplica outra correção para comparações múltiplas.

### 6.3 Por que esses limiares

Não foi encontrada norma ou publicação que fixe esses valores. São critérios mínimos de utilidade, declarados antes dos resultados:

- **20% de redução de FP.** Com precisão `p`, os FP são a fração `1 − p` do que o especialista revisa. Cortar 20% deles reduz a fila em pelo menos `0,20 × (1 − p)`: 18% se `p = 0,10`; 10% se `p = 0,50`. Abaixo disso, o ganho dificilmente compensa uma etapa a mais.
- **2 pontos percentuais de recall.** São no máximo dois chamados perdidos a mais por 100 anotados. O peso depende do detector: 2 pontos são 3,3% dos acertos se o recall de referência for 0,60, e 6,7% se for 0,30. Por isso a perda relativa é relatada junto.
- **0,01 de AUC.** Equivale a ordenar corretamente mais um par acerto–FP em cada 100. Exigir mais que zero evita que o grande número de detecções transforme diferença irrelevante em aprovação. O controle P3 verifica se a análise enxerga um ganho de 0,02.

### 6.4 Unidade estatística e pseudorreplicação

Detecções próximas compartilham animal, ruído e propagação; **não são observações independentes**. Quadros, detecções e gravações nunca contam como tamanho amostral.

- **Unidade de reamostragem:** blocos inteiros de tempo dentro de cada sítio-ano. O mesmo sorteio de blocos vale para todos os grupos e modelos, o que preserva o pareamento.
- **Dois tamanhos de bloco:** dia UTC e semana ISO, porque coros de baleias podem durar vários dias. A decisão usa, para cada limite, **o menos favorável dos dois**.
- **Intervalo:** percentis 2,5 e 97,5 de 10.000 reamostragens, com detector, modelos e cortes fixos. Repetição sem estrato avaliável é descartada e contada; acima de 1%, a decisão é `INCONCLUSIVA`.
- **Relato obrigatório:** número de dias e semanas por sítio-ano e efeito de desenho, isto é, a variância por blocos dividida pela variância por detecções.
- **Sítios-ano são fixos.** São três, número insuficiente para estimar a variação entre locais. Os intervalos valem para esses três e não para a população de locais possíveis.

## 7. Controles e critérios de interrupção

Os controles são executados **somente no ajuste**, antes da abertura do teste.

| Controle | O que se faz | Exigência |
|---|---|---|
| Negativo N1 | Embaralhar os rótulos acerto/FP dentro de cada estrato e dia, 20 vezes | AUC média entre 0,45 e 0,55 |
| Negativo N2 | Comparar com `D_log` (modelo M2) | Faz parte de H3b |
| Negativo N3 | Deslocar as anotações no tempo, de forma circular, em metade da gravação | Recall ao acaso menor que metade do real, por grupo |
| Positivo P1 | Chamados reais do quarto mais intenso (razão sinal-ruído na caixa anotada) | Recall do detector ≥ 0,50 por grupo |
| Positivo P2 | Somar tons de frequência conhecida a ruído real sem anotação e medir `q`, com as durações e razões sinal-ruído observadas no ajuste | `U95(q) < g(q)/2` em pelo menos metade das detecções com par; relato por grupo |
| Positivo P3 | Acrescentar a M0 um atributo artificial calibrado para elevar a AUC em 0,02 | A análise aponta `Δ1 > 0,01`, com intervalo de 95% inteiro acima de 0,01 |

P2 e P3 usam sinal artificial apenas para testar o instrumento. Nada deles entra em resultado sobre baleias.

**Interrompe-se, sem abrir o teste, se:**

| Código | Situação |
|---|---|
| `STOP_INTEGRITY` | Hash, contagem, licença ou versão diferente do registrado |
| `STOP_EXCLUSIONS` | Exclusões acima de 1% em algum sítio-ano |
| `STOP_LEAKAGE` | Leitura de material de teste antes do congelamento, sobreposição de horário entre as partes no mesmo local, ou N1 fora da faixa |
| `STOP_DETECTOR` | Nenhum limiar com precisão de 0,10, ou falha de N3 ou P1 |
| `STOP_SENSITIVITY` | P3 não detectado |
| `STOP_NONDETERMINISTIC` | Duas execuções iguais com resultados de hash diferente |
| `STOP_COST` | Qualquer etapa que exija conta de faturamento, serviço pago ou máquina que não seja a padrão gratuita |

**Risco conhecido em P2.** A exigência e o limite teórico estão demonstrados no Anexo A. A viabilidade com chamados reais **não está demonstrada** e pode falhar, sobretudo nos pulsos curtos de baleia-fin.

A falha de P2 não interrompe H3a: H3b recebe `INCONCLUSIVO_INSTRUMENTAL`. Se só um grupo falhar em `STOP_DETECTOR`, ele sai antes da abertura, com registro, e os demais seguem. Corrigir qualquer falha exige nova versão deste documento.

**Depois da abertura do teste**, nada se ajusta. Só se repete a execução se ela cair por falha técnica antes de exibir qualquer métrica. Erro de código descoberto depois é corrigido e publicado ao lado do resultado original, e o conjunto passa a ser rotulado como exploratório.

## 8. Critérios de decisão

Os limites são os do intervalo de 95% da Seção 6.4, no caso menos favorável. Estimativa pontual, sozinha, não aprova nem reprova.

| Decisão | H3a | H3b |
|---|---|---|
| `APROVADA` | Limite inferior de `RFP` ≥ 20% **e** limite superior de `ΔR` ≤ 2 p.p. | Limite inferior de `Δ1` > 0,01 **e** limite inferior de `Δ2` > 0 |
| `REPROVADA` | Limite superior de `RFP` < 20% **ou** limite inferior de `ΔR` > 2 p.p. | Limite superior de `Δ1` ≤ 0,01 **ou** limite superior de `Δ2` ≤ 0 |
| `INCONCLUSIVA` | Demais casos | Demais casos |

### 8.1 Resultado inconclusivo

`INCONCLUSIVA` é resultado formal, publicado com o mesmo destaque. Os três primeiros motivos são verificados **antes** de aprovar ou reprovar; `INCONCLUSIVO_PRECISAO` cobre os casos restantes. O motivo é sempre informado:

| Código | Quando se aplica |
|---|---|
| `INCONCLUSIVO_AMOSTRA` | Menos de seis estratos avaliáveis, ou falta de algum sítio-ano ou de algum grupo mantido |
| `INCONCLUSIVO_REAMOSTRAGEM` | Mais de 1% das reamostragens descartadas |
| `INCONCLUSIVO_INSTRUMENTAL` | Falha de P2; vale só para H3b |
| `INCONCLUSIVO_PRECISAO` | O intervalo contém o limiar: os dados não separam aprovação de reprovação |
| `NAO_TESTADA` | H3b, quando H3a não foi aprovada |

Se as estimativas centrais atenderem ao critério e os intervalos não, registra-se "direção favorável". Isso **não** é aprovação e não pode ser divulgado como tal.

**Depois de um resultado inconclusivo ou reprovado é proibido**, com os mesmos dados de teste: mudar limiar, métrica, estrato, atributo, bloco ou detector e decidir de novo; retirar sítio-ano ou grupo; promover análise secundária a principal; ou reabrir o teste. Nova tentativa exige novo protocolo e **dados de teste não usados aqui**.

**O que se poderá dizer:**

- H3a aprovada e H3b não: a conferência ajudou, **sem** contribuição demonstrada do método harmônico.
- H3b aprovada: o método harmônico acrescentou informação à triagem **nesta base**. Não é evidência biológica.
- Em qualquer caso: vale para três sítios-ano da Antártida, com este detector. Não demonstra generalização para locais novos, para o litoral brasileiro ou para outras espécies, e não altera, por si só, o nível de maturidade tecnológica (TRL) declarado.

Resultados reprovados e inconclusivos serão publicados com o mesmo destaque.

## 9. Análises secundárias

Todas descritivas; nenhuma muda a decisão:

- **S1:** ajuste sem casey2014 e kerguelen2005, para aproximar um teste em local novo.
- **S2:** acerto por qualquer sobreposição, no lugar de IoU ≥ 0,3.
- **S3:** sem as gravações sinalizadas por saturação.
- **S4:** posição de `H_16` entre 200 dicionários aleatórios de 159 pontos, log-uniformes no mesmo suporte.
- **S5:** resultado por estrato, precisão, recall, F1 e FP por hora, inclusive para M1 e M2.
- **S6:** decisão refeita sem cada sítio-ano de teste, um por vez, com os estratos restantes e sem a exigência de seis. Se ela mudar, o resultado leva a marca "depende de um único sítio-ano".

## 10. Congelamento, reprodutibilidade e rastreabilidade

O registro só vale depois de congelado. Ordem obrigatória, cada passo com aprovação expressa do autor:

1. Aprovação e merge desta emenda.
2. Código e testes em PR próprio, sem acesso ao teste.
3. Execução no ajuste, com controles, faixas, limiares e coeficientes gravados.
4. **Congelamento:** arquivo com o SHA-256 deste protocolo, do código, da lista de gravações por papel, dos parâmetros e das versões, e o commit de origem.
5. Abertura única do teste e publicação do resultado, qualquer que seja.

**Determinismo:** semente derivada de `MASTER_SEED` por etapa, gerador PCG64, ordem fixa de arquivos, uma única linha de execução nas bibliotecas numéricas, versões travadas por hash, sistema operacional identificado e resultados arredondados a seis casas. Cada etapa é calculada duas vezes; os arquivos precisam ter o mesmo SHA-256 antes de qualquer métrica ser exibida.

**Rastreabilidade:** todo resultado leva commit, hash do protocolo, hash do pacote, identificador da execução e data. Cada detecção tem identificador derivado da gravação, do grupo e do início. O áudio é baixado da origem, conferido e apagado; não vai para o repositório nem para artefato.

**Horários:** as anotações são distribuídas sem fuso e lidas como UTC, conforme declara a fonte. As 76.195 caem dentro da gravação a que pertencem.

## 11. Pendências para o congelamento

- [ ] Revisão independente deste protocolo, em especial dos limiares da Seção 6.3.
- [ ] Resposta dos autores da base sobre as duas anotações de elephantisland2013. Não impede o congelamento, porque o pacote está fixado por hash.
- [ ] Lista nominal de gravações por papel, com hash próprio.
- [ ] Conferência de horários entre ajuste e teste em Casey e Kerguelen, e contagem de anotadores por parte.
- [ ] Medição do tempo de processamento no ajuste, dentro do limite de seis horas por tarefa do GitHub Actions.

## Anexo A — Precisão exigida para H3b

**Pergunta.** Com que precisão é preciso medir `q` para saber que ele está mais perto de um ponto de `H_16` do que do ponto vizinho de `D_log`?

**Exigência.** Sejam `h(q)` e `d(q)` os pontos mais próximos de `q` em cada dicionário. Pela Seção 6.2 do pré-registro principal, a incerteza relativa de 95% precisa satisfazer

$$
U_{95}(q) < m(q), \qquad m(q)=\frac{|h(q)-d(q)|}{2q}.
$$

Para `q` distribuído uniformemente em escala logarítmica entre 1,05 e 12, em 200.001 pontos:

| Percentil de `m(q)` | 10 | 25 | **50** | 75 | 90 |
|---|---:|---:|---:|---:|---:|
| Valor | 0,19% | 0,35% | **0,69%** | 1,16% | 1,66% |

| Incerteza obtida em `q` | 0,25% | 0,50% | **0,69%** | 1,0% | 2,0% |
|---|---:|---:|---:|---:|---:|
| Fração de `q` distinguível | 83% | 66% | **50%** | 33% | 7% |

O valor de cerca de 0,7% é, portanto, a **incerteza máxima para distinguir metade dos valores possíveis**, que é a exigência de P2. Não é uma precisão medida. A distribuição real de `q` é desconhecida e pode mudar esse número.

**Em hertz.** Como `q = f₂/f₁`, com erros independentes e iguais, `U(q) ≈ √2 · U(f)`. Cada pico precisa de cerca de 0,49%: **0,10 Hz em 20 Hz** e 0,39 Hz em 80 Hz.

**Limite teórico.** Para um tom real, estável e isolado em ruído branco, com `N` amostras à taxa `f_s = 250 Hz` e razão sinal-ruído por amostra `SNR = A²/(2σ²)`, o limite de Cramér–Rao é

$$
\operatorname{var}(\hat f)\ge\left(\frac{f_s}{2\pi}\right)^2\frac{12}{SNR\,N(N^2-1)}.
$$

| Duração do tom | −12 dB | −6 dB | 0 dB |
|---|---:|---:|---:|
| 1 s | 0,27 Hz | 0,14 Hz | 0,07 Hz |
| 2 s | 0,10 Hz | 0,05 Hz | 0,02 Hz |
| 8 s | 0,01 Hz | 0,006 Hz | 0,003 Hz |

Valores de `1,96 × desvio-padrão mínimo`, a comparar com 0,10 Hz.

**Leitura.** Em tons de vários segundos, como a unidade A da baleia-azul, a física não impede a medição. Em sinais de 1 s, ela já é impossível a −6 dB, mesmo no caso ideal. Pulsos de baleia-fin e chamados descendentes variam em frequência, e o modelo de tom estável não se aplica a eles. O limite é um piso: ruído colorido, multipercurso e sobreposição pioram o resultado. Assim, a viabilidade é **plausível para `ABZ`, duvidosa para `BP` e `D` e não demonstrada para nenhum**. Só P2 responde.

**Reprodução dos dois primeiros quadros:**

```python
import numpy as np
from math import gcd
H = np.array(sorted({a / b for a in range(1, 17) for b in range(1, 17) if gcd(a, b) == 1}))
D = np.exp(np.linspace(-np.log(16), np.log(16), 159))
q = np.exp(np.linspace(np.log(1.05), np.log(12), 200001))
perto = lambda S: np.array([S[np.abs(S - x).argmin()] for x in q])
m = 50 * np.abs(perto(H) - perto(D)) / q
print(np.percentile(m, [10, 25, 50, 75, 90]), [(m > u).mean() for u in (0.25, 0.5, 0.69, 1, 2)])
```

## Registro da revisão R1

Alterações pedidas por auditoria antes do congelamento e sem nenhum resultado disponível: denominadores e detector de referência; intervalos por dia e por semana; justificativa dos limiares; motivos de resultado inconclusivo e proibições posteriores; localização da divergência de contagem; verificação de vazamento, com validação interna refeita por inteiro; Anexo A. Corrigido o valor de 0,14 Hz da redação anterior, que atribuía todo o erro a um só pico: o correto é cerca de 0,10 Hz por pico. Os limiares não mudaram.
