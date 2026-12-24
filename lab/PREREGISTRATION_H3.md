# Pré-registro de H3: conferência automática de detecções de baleia-azul e baleia-fin

**ID do protocolo:** `HMAL-PREREG-2026-001-H3`
**Versão:** `1.4.0-draft`, revisão R3 (emenda de 24/12/2026 ao pré-registro `lab/PREREGISTRATION.md`, v1.3.2-draft)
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
3. **Teste aberto uma única vez**, após o congelamento (Seção 10). O acesso ao material de teste tem duas fases, em programas separados:

   | Fase | Pode ler do teste | Pode produzir | Proibido |
   |---|---|---|---|
   | **Pré-validação** (antes do congelamento) | Lista de arquivos, bytes para hash, cabeçalho, nome e horário das gravações; tabela de anotações | Hashes, contagens por sítio-ano, classe e anotador, limites de horário, repetições e falhas de formato | Decodificar amostras de áudio, calcular espectro, rodar detector, cruzar anotação com detecção, calcular duração, faixa ou qualquer valor que alimente o método |
   | **Avaliação** (após o congelamento) | Tudo | Resultados das Seções 6 a 9 | Alterar qualquer escolha |

   A pré-validação grava um registro com arquivos lidos, campos usados, saídas, commit e data. O detector e os modelos recusam caminhos de teste sem o identificador do congelamento. Qualquer saída fora da coluna "Pode produzir" aciona `STOP_LEAKAGE`.
4. **Atributos calculados só do áudio da detecção.** Classe, limites da anotação, sítio e ano nunca entram no modelo.
5. **Áudio repetido:** nenhuma gravação com hash idêntico aparece nas duas partes (conferido na execução 51591797524).
6. **Limite declarado:** Casey e Kerguelen aparecem nas duas partes, em anos diferentes. O teste mede outro ano, não um local novo. A análise de sensibilidade S1 (Seção 9) retira casey2014 e kerguelen2005 do ajuste.

**Situação da verificação de vazamento em 24/12/2026:**

| Via possível | Situação |
|---|---|
| Mesmo sítio-ano nas duas partes | Não ocorre |
| Gravação idêntica nas duas partes | Não ocorre (comparação de hash) |
| Mesmo local em anos diferentes | **Ocorre** em Casey e Kerguelen; tratado em S1 |
| Trechos sobrepostos no tempo, no mesmo local, com arquivos diferentes | **Não verificado.** Os anos nominais diferem; a conferência por horário é obrigatória na pré-validação, e qualquer sobreposição aciona `STOP_LEAKAGE` |
| Escolhas feitas com o teste | Não houve; nenhum detector existe |
| Conhecimento prévio de resultados de terceiros | Existe e está declarado na Seção 2 |
| Mesmo anotador nas duas partes | Não verificado. Não é vazamento por si só, mas possível viés comum; será contado na pré-validação e relatado |

O conjunto de avaliação do desafio BioDCASE não será usado nem consultado; fica reservado para uma eventual confirmação, sob novo registro.

## 5. Procedimento fixo

### 5.1 Inclusão e exclusão

**Entram** todas as gravações do pacote com hash conferido e todas as anotações das sete classes.

**Saem**, por regra anterior a qualquer resultado e com registro nominal:

- gravação com valor não finito ou sinal constante em toda a duração;
- a segunda cópia de anotação idêntica (uma ocorrência conhecida, em kerguelen2015).

**Ficam, com sinalização:** anotações com frequência máxima acima de 125 Hz (seis conhecidas; o valor é limitado a 125 Hz só no cálculo de faixas) e gravações com possível saturação, isto é, 0,1% ou mais das amostras iguais ao valor absoluto máximo.

Se as exclusões passarem de 1% das gravações de qualquer sítio-ano, a execução para (Seção 7). Nas gravações de teste, valor não finito, sinal constante e saturação só podem ser verificados na avaliação; isso é feito primeiro, antes de qualquer detecção ou métrica, com a mesma regra de parada. Nenhuma exclusão pode ser criada depois da abertura do teste.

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

"Falso positivo" significa *não anotado pelo especialista*. Cada sítio-ano teve um único anotador, e uma parte dos FP pode ser chamado real não marcado. Não haverá revisão manual para reclassificá-los. O experimento mede, portanto, **concordância com as anotações**, e não erro biológico confirmado.

### 5.4 Conferência: três modelos

Para cada detecção, no trecho ampliado em 0,5 s de cada lado (mínimo de 4 s, completado simetricamente), estima-se um par de frequências assim:

1. Remove-se a média, aplica-se uma única janela de Hann ao trecho inteiro e calcula-se o periodograma por FFT, com zeros até a potência de dois igual ou superior a oito vezes o número de amostras.
2. O fundo de cada frequência é a mediana do periodograma a até 5 Hz dela, excluído 1 Hz de cada lado.
3. São candidatos os máximos locais entre 10 e 120 Hz com 12 dB ou mais acima do fundo. Escolhe-se o maior e, depois, o maior a pelo menos 3 Hz dele. Empate: a menor frequência.
4. Cada frequência é refinada por parábola nos três pontos, em dB, em torno do máximo.

O limiar de 12 dB é uma escolha prévia, sujeita ao controle P2; a R1 dizia 3 dB sem definir o estimador. Como referência, se a potência do ruído em **um** ponto isolado for exponencial e a mediana de fundo for conhecida, a chance de ele passar de 12 dB é de cerca de 2 em 100 mil, e a de passar de 3 dB, cerca de 1 em 4. Isso **não** é a probabilidade de um falso segundo pico, que depende da busca do máximo entre pontos correlacionados e de um fundo estimado, e não foi calculada. A hipótese de que 3 dB geraria muitos falsos picos motivou a escolha, mas não foi testada.

Quando os dois picos existem, diz-se que a detecção tem **par espectral**. O termo não se confunde com o pareamento entre detecção e anotação da Seção 5.3. A razão `q` é a frequência maior sobre a menor. Trata-se de um descritor de engenharia da detecção, não da razão `q_r` de H1.

| Modelo | Atributos | Papel |
|---|---|---|
| **M0** | Escore máximo e médio, duração (ln), largura de faixa com 90% do excesso, centroide espectral, `ln q` e indicador de par espectral ausente | Conferência **sem** o método harmônico |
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

**Conjunto fixo de estratos `S*`.** Um estrato é avaliável se tiver, na amostra original, pelo menos 50 detecções corretas, 50 FP, 10 dias UTC e 8 semanas com gravação. `S*` é determinado **uma única vez**, só por essas contagens e antes de calcular `RFP`, `ΔR` ou AUC. Não é refeito em nenhuma reamostragem.

O valor final de cada medida é a **média simples dos estratos de `S*`**, para que Kerguelen, com mais anotações, não domine o resultado. Os valores por estrato são sempre publicados.

**Cobertura mínima.** Seja `G` o conjunto de grupos mantidos após os controles (um a três). A análise exige: cada grupo de `G` em pelo menos dois sítios-ano; cada um dos três sítios-ano com pelo menos um estrato; e total de pelo menos `máx(3, 2|G|)` estratos. São seis com três grupos, quatro com dois e três com um. A conclusão vale só para os grupos de `G`.

### 6.2 Hipóteses

**H3a — a conferência é útil?** Compara o detector de referência com o mesmo detector seguido de M0.

- **Nula (H0a):** `RFP < 20%` **ou** `ΔR > 2` pontos percentuais.
- **Alternativa (H1a):** `RFP ≥ 20%` **e** `ΔR ≤ 2` pontos percentuais.

**H3b — o método harmônico acrescenta informação?** Avaliada nos grupos `G_b ⊆ G` aprovados em P2, com `S*` restrito a eles e a mesma regra de cobertura mínima aplicada a `|G_b|`. `Δ1 = AUC(M1) − AUC(M0)`; `Δ2 = AUC(M1) − AUC(M2)`.

- **Nula (H0b):** `Δ1 ≤ 0,01` **ou** `Δ2 ≤ 0`.
- **Alternativa (H1b):** `Δ1 > 0,01` **e** `Δ2 > 0`.

A AUC mede a ordenação das detecções. H3b aprovada significa **ganho incremental de discriminação**, e não utilidade operacional de M1 no ponto de corte.

**Ordem fixa:** H3a primeiro. H3b só recebe decisão se H3a for aprovada; caso contrário, é apenas descrita. Cada hipótese exige que **todas** as suas condições sejam satisfeitas, cada uma pelo limite do intervalo bilateral de 95%, ou seja, 2,5% de um lado. Com essa exigência conjunta e a ordem fixa, não se aplica outra correção para **aprovar**, desde que os intervalos tenham cobertura adequada. Não se afirma controle simultâneo dos erros de reprovação.

### 6.3 Por que esses limiares

Não foi encontrada norma ou publicação que fixe esses valores. São critérios mínimos de utilidade, declarados antes dos resultados:

- **20% de redução de FP.** Com precisão `p`, os FP são a fração `1 − p` do que o especialista revisa. Cortar 20% deles reduz a fila em pelo menos `0,20 × (1 − p)`: 18% se `p = 0,10`; 10% se `p = 0,50`. Abaixo disso, o ganho dificilmente compensa uma etapa a mais.
- **2 pontos percentuais de recall.** São no máximo dois chamados perdidos a mais por 100 anotados. O peso depende do detector: 2 pontos são 3,3% dos acertos se o recall de referência for 0,60, e 6,7% se for 0,30. Por isso a perda relativa é relatada junto.
- **0,01 de AUC.** Equivale a ordenar corretamente mais um par acerto–FP em cada 100. Exigir mais que zero evita que o grande número de detecções transforme diferença irrelevante em aprovação. O controle P3 verifica se a análise enxerga um ganho de 0,02.

### 6.4 Unidade estatística e pseudorreplicação

Detecções próximas compartilham animal, ruído e propagação; **não são observações independentes**. Quadros, detecções e gravações nunca contam como tamanho amostral.

- **Blocos.** Em cada sítio-ano, o bloco é o dia UTC ou a semana ISO com pelo menos uma gravação, **inclusive sem nenhuma detecção**. São dois cálculos separados, porque coros de baleias podem durar vários dias. A decisão usa, para cada limite, **o menos favorável dos dois**.
- **Sorteio.** Em cada repetição, sorteiam-se com reposição, em cada sítio-ano, tantos blocos quantos ele tem. O mesmo sorteio vale para todos os grupos e modelos, o que preserva o pareamento. Um bloco sorteado `k` vezes entra com peso `k` em todas as contagens. Na AUC, o peso de cada par acerto–FP é o **produto** dos pesos dos dois eventos.
- **Eventos na fronteira.** Uma anotação e a detecção pareada a ela pertencem, juntas, ao bloco do início da anotação. Detecção sem par pertence ao bloco do seu próprio início. Nada é cortado nem contado duas vezes.
- **Denominador nulo.** Se, em qualquer estrato de `S*`, a repetição tiver `A`, `VP_ref` ou `FP_ref` igual a zero, ela é **descartada por inteiro**. Nunca se tira média de parte dos estratos. O descarte é decidido **por hipótese**: H3a usa `S*`, e H3b usa `S*` restrito a `G_b`. O número de descartes é publicado; acima de 1%, vale `INCONCLUSIVO_REAMOSTRAGEM`. Não há repetição substituta.
- **Intervalo.** Percentis 2,5 e 97,5 de 10.000 repetições por tipo de bloco, com detector, modelos e cortes fixos.
- **Limite da garantia.** Oito semanas são um mínimo operacional; com poucos blocos, a cobertura real pode ficar abaixo de 95%. Com menos de 20 semanas em algum sítio-ano, todo resultado leva a marca "cobertura nominal não garantida". Ter 20 semanas ou mais também não é garantia; a cobertura será verificada por simulação no ajuste, antes do congelamento, e relatada.
- **Relato obrigatório:** número de dias e semanas por sítio-ano e efeito de desenho, isto é, a variância por blocos dividida pela variância por detecções.
- **Sítios-ano são fixos.** São três, número insuficiente para estimar a variação entre locais. Os intervalos valem para esses três e não para a população de locais possíveis.

## 7. Controles e critérios de interrupção

Os controles são executados **somente no ajuste**, antes da abertura do teste.

| Controle | O que se faz | Exigência | Se falhar |
|---|---|---|---|
| Negativo N1 | Embaralhar rótulos dentro de cada estrato e dia (7.1) | AUC condicional compatível com 0,5 | `STOP_LEAKAGE` |
| Negativo N2 | Comparar com `D_log` (modelo M2) | Faz parte de H3b | — |
| Negativo N3 | Deslocar as anotações no tempo, de forma circular, em metade da gravação | Recall ao acaso menor que metade do real, por grupo | O grupo sai |
| Positivo P1 | Chamados reais do quarto mais intenso (razão sinal-ruído na caixa anotada) | Recall do detector ≥ 0,50 por grupo | O grupo sai |
| Positivo P2 | Somar tons conhecidos a ruído real e medir `q` (7.2) | `q` estável em pelo menos metade das detecções corretas, por grupo | O grupo sai de H3b |
| Positivo P3 | Acrescentar a M0 um atributo artificial de efeito conhecido (7.3) | Ganho detectado em pelo menos 16 de 20 sementes | H3b sem decisão |

P2 e P3 usam sinal artificial apenas para testar o instrumento. Nada deles entra em resultado sobre baleias.

### 7.1 N1: controle de implementação

Embaralhar dentro do dia conserva a diferença de prevalência entre dias. Por isso a AUC comum pode passar de 0,5 sem nenhum erro, e **não** é usada aqui.

- **Medida:** AUC condicional. Em cada estrato, contam-se só os pares acerto–FP **do mesmo dia**; dias sem as duas classes não contribuem. O valor é a fração de pares bem ordenados, com empate valendo meio, e depois a média simples dos estratos do ajuste.
- **Procedimento:** 200 permutações. Em cada uma, embaralham-se os rótulos por estrato e dia em todo o ajuste, refaz-se M0 na validação por sítio-ano e avalia-se cada sítio-ano no modelo que não o viu.
- **Exigência:** com média `m` e desvio-padrão `s` das 200 permutações, `|m − 0,5| ≤ 3 s/√200`.
- **Casos degenerados:** estrato sem nenhum par do mesmo dia sai da média e é relatado. Se `s = 0`, ou se algum grupo de `G` ficar sem estrato, o controle não é interpretável e conta como falha.
- **Alcance:** detecta uso indevido de rótulo no código, mas **não todo tipo de vazamento**. Não gera valor-p nem evidência sobre baleias. Pela aproximação normal, um procedimento correto falha por acaso em cerca de 0,3% das vezes; esse valor não é garantido.

### 7.2 P2: estabilidade da medida de `q`

`g(q)` é a distância relativa de `q` até a fronteira mais próxima em que `H_16` e `D_log` têm o mesmo erro mínimo (Anexo A). Se o erro relativo de `q` for menor que `g(q)`, o dicionário mais próximo não muda.

**Universo.** Detecções do ajuste **pareadas com anotação** (corretas), por grupo, com o detector congelado. O sorteio usa só as que têm par espectral, porque as outras não têm frequência nem excesso a copiar. O denominador final usa **todas** as pareadas: sem par espectral, a detecção conta como falha. Grupo com menos de 50 detecções com par espectral falha.

**Injeção.** São 2.000 por grupo, sorteadas com reposição:

1. Copiam-se da detecção a duração, as duas frequências `f_i` e o excesso `E_i`, em dB, de cada pico.
2. **Ruído:** no mesmo sítio-ano, são candidatos os trechos do tamanho do trecho ampliado que começam em múltiplos inteiros de 60 s desde o início da gravação, cabem nela e ficam a pelo menos 10 s de qualquer anotação ou detecção de qualquer grupo. Sorteia-se um, com probabilidade igual e reposição. Se não houver candidato, a injeção tem erro infinito.
3. **Amplitude:** com o periodograma `|FFT|²` sem normalização, a janela `w` e o fundo `B_i` do trecho de ruído em `f_i`, a potência de pico do tom é `P_i = B_i (10^(E_i/10) − 1)`, e a amplitude é `A_i = 2 √P_i / Σ w[n]`, com a soma restrita às amostras em que o tom existe.
4. O tom é estável, dura o mesmo que a detecção antes da ampliação, fica centrado no trecho e tem fase sorteada de modo uniforme.

**Erro.** `δ = |q̂ − q|/q`, com o estimador da Seção 5.4. Sem par espectral estimado, `δ = ∞`.

**`U95`.** As injeções são divididas por sorteio em duas metades de 1.000. Na primeira, `U95` é a estatística de ordem `⌈0,95 n⌉` de `δ`, **sem interpolação**, em cada uma de 12 faixas: quartos do menor excesso dos dois picos × terços de duração, com limites calculados nas detecções com par espectral do grupo. A faixa é **inválida** se tiver menos de 50 injeções nessa metade ou se `U95 = ∞`.

**Cobertura.** Na segunda metade, pelo menos 93% de **todas** as injeções do grupo precisam satisfazer `δ ≤ U95` com `U95` finito. Injeção em faixa inválida ou com `δ = ∞` conta como não coberta; infinito nunca cobre infinito. Abaixo disso, o grupo falha.

**Exigência por grupo.** `U95 < g(q)` em pelo menos metade de todas as detecções pareadas do grupo, com o `q` observado de cada uma. Contam como não atendidas as que não têm par espectral, as que caem em faixa inválida e os empates, em que `g(q) = 0`.

**Alcance.** É um diagnóstico de estabilidade em torno do `q` observado, e não garantia de exatidão física ou biológica. A estabilidade é uma escolha de controle do instrumento, não condição matemática para haver ganho de AUC. O teste usa tons estáveis; em chamados que variam em frequência, o erro real pode ser maior.

Se nenhum grupo passar, H3b recebe `INCONCLUSIVO_INSTRUMENTAL`.

### 7.3 P3: sensibilidade da comparação

P3 é executado depois de P2 e só nos grupos de `G_b`, os que entram em H3b. Usa as detecções e os atributos do detector congelado; padronização e regressão são refeitas em cada etapa.

- **Atributo artificial:** `z = a·y + ruído`, com `y = 1` para acerto e `0` para FP, e ruído gaussiano padrão.
- **Separação fixa:** calibração em casey2014, elephantisland2013, greenwich2015 e rosssea2014; verificação em ballenyislands2015, elephantisland2014, kerguelen2005 e maudrise2014.
- **Estratos:** grupo × sítio-ano, com as contagens mínimas da Seção 6.1, fixados uma única vez em cada parte. Em **cada** parte exige-se: cada grupo de `G_b` em pelo menos dois sítios-ano; pelo menos três dos quatro sítios-ano com algum estrato; e total de pelo menos `máx(3, 2|G_b|)`. Sem isso, P3 falha.
- **Ganho `D(a)`:** AUC de `M0 + z` menos AUC de M0, em média simples dos estratos e de 20 sementes, na validação por sítio-ano **dentro da calibração**. As 20 sequências de ruído são as mesmas para todo `a`, o que torna `D(a)` uma função fixa.
- **Busca de `a`:** `D(a)` pode não ser monótona nem atingir exatamente 0,02. Por isso:
  1. calcula-se `D` em `a = 0; 0,1; 0,2; …; 3,0`;
  2. toma-se o **primeiro** par vizinho com `D < 0,02` no menor e `D ≥ 0,02` no maior;
  3. faz-se bissecção nesse intervalo, mantendo a troca de lado, por no máximo 40 passos, até `|D(a) − 0,02| ≤ 0,0005`;
  4. entre todos os valores calculados dentro da tolerância, incluída a grade, usa-se o de menor `|D(a) − 0,02|`; empate, o menor `a`.
- **Sem solução:** se não houver troca de lado na grade ou se nenhum valor ficar na tolerância, P3 falha. Não se altera intervalo, tolerância nem semente.
- **Verificação:** com `a` fixo, M0 e `M0 + z` são treinados em toda a calibração e avaliados na verificação, com 20 sementes novas e os intervalos da Seção 6.4. **Não há recalibração.**
- **Repetições inválidas:** seguem a Seção 6.4. Semente com mais de 1% de descartes conta como não detectada.
- **Exigência:** ganho médio realizado na verificação entre 0,015 e 0,030, e limite inferior acima de 0,01 em pelo menos 16 das 20 sementes. Ganho fora da faixa significa que o controle não é interpretável e conta como falha.

A falha de P3 indica que a análise não enxerga um efeito de 0,02. H3b recebe `INCONCLUSIVO_INSTRUMENTAL`; H3a não depende de P3.

### 7.4 Interrupção

Interrompe-se a execução nos casos abaixo. `STOP_EXCLUSIONS`, `STOP_INTEGRITY` e `STOP_NONDETERMINISTIC` também podem ocorrer **depois** da abertura técnica do teste, mas sempre antes de exibir qualquer métrica final:

| Código | Situação |
|---|---|
| `STOP_INTEGRITY` | Hash, contagem, licença ou versão diferente do registrado |
| `STOP_EXCLUSIONS` | Exclusões acima de 1% em algum sítio-ano |
| `STOP_LEAKAGE` | Uso de material de teste antes do congelamento além do permitido na pré-validação, sobreposição de horário entre as partes no mesmo local, saída proibida na pré-validação ou falha de N1 |
| `STOP_DETECTOR` | **Nenhum** grupo mantido. Um grupo sai se não tiver limiar com precisão de 0,10 ou se falhar em N3 ou P1 |
| `STOP_NONDETERMINISTIC` | Duas execuções iguais com resultados de hash diferente |
| `STOP_COST` | Qualquer etapa que exija conta de faturamento, serviço pago ou máquina que não seja a padrão gratuita |

Os grupos mantidos (`G` e `G_b`) são registrados no congelamento, antes da abertura. A saída de um grupo não interrompe os demais. Corrigir qualquer falha exige nova versão deste documento.

**Riscos conhecidos.** P2 pode falhar, sobretudo nos pulsos curtos de baleia-fin (Anexo A). P3 pode falhar se os blocos forem poucos. Nos dois casos, H3b termina sem decisão.

**Depois da abertura do teste**, nada se ajusta. Só se repete a execução se ela cair por falha técnica antes de exibir qualquer métrica. Erro de código descoberto depois é corrigido e publicado ao lado do resultado original, e o conjunto passa a ser rotulado como exploratório.

## 8. Critérios de decisão

Os limites são os do intervalo de 95% da Seção 6.4, no caso menos favorável. Estimativa pontual, sozinha, não aprova nem reprova.

| Decisão | H3a | H3b |
|---|---|---|
| `APROVADA` | Limite inferior de `RFP` ≥ 20% **e** limite superior de `ΔR` ≤ 2 p.p. | Limite inferior de `Δ1` > 0,01 **e** limite inferior de `Δ2` > 0 |
| `REPROVADA` | Limite superior de `RFP` < 20% **ou** limite inferior de `ΔR` > 2 p.p. | Limite superior de `Δ1` ≤ 0,01 **ou** limite superior de `Δ2` ≤ 0 |
| `INCONCLUSIVA` | Seção 8.1 | Seção 8.1 |

### 8.1 Resultado inconclusivo

`INCONCLUSIVA` é resultado formal, publicado com o mesmo destaque. Cada hipótese recebe **um só** código: o primeiro que se aplicar, nesta ordem.

| Ordem | H3a | H3b |
|---:|---|---|
| 1 | Qualquer `STOP_*`: nenhuma métrica final de teste é exibida e não há decisão. Métricas de controle no ajuste podem existir e são publicadas | Idem |
| 2 | — | `INCONCLUSIVO_INSTRUMENTAL`: P3 falhou ou nenhum grupo passou em P2 |
| 3 | — | `NAO_TESTADA`: H3a não foi aprovada |
| 4 | `INCONCLUSIVO_AMOSTRA`: sem a cobertura mínima da Seção 6.1 para `G` | Idem, para `G_b` |
| 5 | `INCONCLUSIVO_REAMOSTRAGEM`: mais de 1% de repetições descartadas em algum tipo de bloco | Idem |
| 6 | `APROVADA` ou `REPROVADA`, pela tabela acima | Idem |
| 7 | `INCONCLUSIVO_PRECISAO`: o intervalo não separa aprovação de reprovação | Idem |

Falha instrumental (ordem 2) e hipótese não testada (ordem 3) são situações distintas e não podem ser relatadas uma pela outra. A falha instrumental de H3b não afeta H3a.

Se as estimativas centrais atenderem ao critério e os intervalos não, registra-se "direção favorável". Isso **não** é aprovação e não pode ser divulgado como tal.

**Depois de um resultado inconclusivo ou reprovado é proibido**, com os mesmos dados de teste: mudar limiar, métrica, estrato, atributo, bloco ou detector e decidir de novo; retirar sítio-ano ou grupo; promover análise secundária a principal; ou reabrir o teste. Nova tentativa exige novo protocolo e **dados de teste não usados aqui**.

**O que se poderá dizer**, sempre com o nome dos grupos mantidos:

- H3a aprovada e H3b não: a conferência ajudou, **sem** contribuição demonstrada do método harmônico.
- H3b aprovada: o método harmônico trouxe ganho incremental de discriminação **nesta base e nos grupos avaliados**. Não é evidência biológica nem prova de utilidade no ponto de corte.
- Em qualquer caso: vale para três sítios-ano da Antártida, com este detector. Não demonstra generalização para locais novos, para o litoral brasileiro ou para outras espécies, e não altera, por si só, o nível de maturidade tecnológica (TRL) declarado.

Resultados reprovados e inconclusivos serão publicados com o mesmo destaque.

## 9. Análises secundárias

Todas descritivas; nenhuma muda a decisão:

- **S1:** ajuste sem casey2014 e kerguelen2005. Aproxima a situação de local novo, mas é descritiva e **não demonstra** generalização geográfica.
- **S2:** acerto por qualquer sobreposição, no lugar de IoU ≥ 0,3.
- **S3:** sem as gravações sinalizadas por saturação.
- **S4:** posição de `H_16` entre 200 dicionários aleatórios de 159 pontos, log-uniformes no mesmo suporte.
- **S5:** resultado por estrato, precisão, recall, F1 e FP por hora, inclusive para M1 e M2.
- **S6:** decisão refeita sem cada sítio-ano de teste, um por vez, com os estratos restantes e sem a exigência de cobertura mínima. Se ela mudar, o resultado leva a marca "depende de um único sítio-ano".

## 10. Congelamento, reprodutibilidade e rastreabilidade

O registro só vale depois de congelado. Ordem obrigatória, cada passo com aprovação expressa do autor:

1. Aprovação e merge desta emenda.
2. Código e testes em PR próprio, com a pré-validação de metadados da Seção 4 e o seu registro. Sem áudio de teste decodificado.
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
- [ ] Pré-validação: horários de ajuste e teste em Casey e Kerguelen, anotadores por parte, semanas com gravação por sítio-ano.
- [ ] PR de implementação com testes para: fronteiras e empates, `q` de 1 a 12, ausência de pico, quantis infinitos, AUC ponderada, repetições inválidas, N1 degenerado, P3 sem solução, precedência dos códigos e isolamento do teste.
- [ ] Verificação da cobertura dos intervalos por simulação no ajuste.
- [ ] Errata conhecida: a Seção 6.2 do pré-registro principal (H1) usa `|h − d|/(2q)`, fórmula corrigida no Anexo A. H1 está encerrada nesta fase e nada foi calculado com ela; a correção é obrigatória antes de qualquer reativação.
- [ ] Medição do tempo de processamento no ajuste, dentro do limite de seis horas por tarefa do GitHub Actions.

## Anexo A — Precisão exigida para H3b

**Pergunta.** Quanto `q` pode variar, por erro de medida, sem que mude o dicionário mais próximo dele?

**Definição.** O erro de projeção usa o ponto mais próximo por diferença absoluta (Seção 3.3 do pré-registro principal). Sejam

$$
d_H(q)=\min_{r\in H_{16}}|r-q|,\qquad d_D(q)=\min_{r\in D_{log}}|r-q|.
$$

A **fronteira** `F` é o conjunto dos pontos em que `d_H = d_D`, inclusive empates exatos. Ela já considera a troca de vizinho dentro de cada dicionário. A folga relativa é

$$
g(q)=\min_{x\in F}\frac{|x-q|}{q}.
$$

Se `|q̂ − q|/q < g(q)`, o vencedor não muda. Um empate conta como fronteira.

**Correção da R1.** A versão anterior usava metade da distância entre os pontos vizinhos, `|h − d|/(2q)`. Isso não garante estabilidade: com `h = 2,00`, `d = 2,02` e `q = 2,0099`, um erro de 0,005 é menor que 0,01 e ainda assim cruza a fronteira, em 2,01. Na distribuição de referência abaixo, a fórmula antiga superestimava a folga em 37% dos valores de `q`.

**Referência.** Para `q` uniforme em escala logarítmica entre 1,05 e 12, em 200.001 pontos:

| Percentil de `g(q)` | 10 | 25 | **50** | 75 | 90 |
|---|---:|---:|---:|---:|---:|
| Valor | 0,13% | 0,34% | **0,72%** | 1,37% | 2,32% |

| Erro relativo de `q` | 0,25% | 0,50% | **0,72%** | 1,0% | 2,0% |
|---|---:|---:|---:|---:|---:|
| Fração de `q` com folga maior que o erro | 81% | 64% | **50%** | 36% | 14% |

O valor de 0,72% é a **mediana da folga nessa distribuição de referência**. Não é precisão medida, nem garantia de classificação, nem limiar do protocolo: P2 usa o `g(q)` de cada detecção, com a distribuição real de `q`, hoje desconhecida.

**Em hertz.** Como `q = f₂/f₁`, se os erros relativos forem pequenos, independentes e iguais, `U(q) ≈ √2 · U(f)`. Para 0,72%, cada pico precisa de cerca de 0,51%: **0,10 Hz em 20 Hz** e 0,40 Hz em 80 Hz.

**Limite teórico.** Para um tom real, estável e isolado em ruído branco gaussiano, com amplitude, fase e frequência desconhecidas, com `N` amostras à taxa `f_s = 250 Hz` e razão sinal-ruído por amostra `SNR = A²/(2σ²)`, o limite de Cramér–Rao é aproximadamente (Kay, 1993, *Fundamentals of Statistical Signal Processing: Estimation Theory*, cap. 3; válido para frequência afastada de zero e de `f_s/2`)

$$
\operatorname{var}(\hat f)\ge\left(\frac{f_s}{2\pi}\right)^2\frac{12}{SNR\,N(N^2-1)}.
$$

| Duração do tom | −12 dB | −6 dB | 0 dB |
|---|---:|---:|---:|
| 1 s | 0,27 Hz | 0,14 Hz | 0,07 Hz |
| 2 s | 0,10 Hz | 0,05 Hz | 0,02 Hz |
| 8 s | 0,01 Hz | 0,006 Hz | 0,003 Hz |

Valores de `1,96 × desvio-padrão mínimo`, a comparar com 0,10 Hz.

**Leitura.** O limite de Cramér–Rao trata da **variância** de estimadores sem viés. Não proíbe que uma medida isolada tenha erro menor, nem se aplica diretamente a estimadores com viés, e a tabela supõe erro aproximadamente gaussiano. Nesse modelo:

- em tons de vários segundos, como a unidade A da baleia-azul, o limite fica bem abaixo de 0,10 Hz e não indica obstáculo;
- em tons de 1 s a −6 dB, o valor de referência (0,14 Hz) já supera 0,10 Hz, o que sugere que a exigência seria **difícil de cumprir de forma consistente**, e não que seja impossível.

Pulsos de baleia-fin e chamados descendentes variam em frequência, e o modelo de tom estável não vale para eles. Ruído colorido, multipercurso e sobreposição tendem a piorar o resultado. A viabilidade parece plausível para `ABZ` e duvidosa para `BP` e `D`, mas **não está demonstrada para nenhum**. Só P2 responde.

**Reprodução dos dois primeiros quadros.** A fronteira foi conferida por busca direta em 500 valores de `q` entre 1,06 e 11,5, sem discordância. A mesma busca vale para todo o domínio de `q`, de 1 a 12, inclusive abaixo de 1,05; a faixa de 1,05 a 12 é só a da tabela de referência.

```python
import numpy as np
from math import gcd
H = np.array(sorted({a / b for a in range(1, 17) for b in range(1, 17) if gcd(a, b) == 1}))
D = np.exp(np.linspace(-np.log(16), np.log(16), 159))
def dist(S, x):
    i = np.clip(np.searchsorted(S, x), 1, len(S) - 1)
    return np.minimum(np.abs(x - S[i - 1]), np.abs(S[i] - x))
meio = lambda S: (S[1:] + S[:-1]) / 2
v = np.unique(np.concatenate([H, D, meio(H), meio(D)]))   # entre vértices, dist(H) - dist(D) é linear
f = dist(H, v) - dist(D, v)
t = np.nonzero(f[:-1] * f[1:] < 0)[0]
F = v[t] + (v[t + 1] - v[t]) * f[t] / (f[t] - f[t + 1])
F = np.unique(np.concatenate([F, v[np.abs(f) < 1e-13]]))  # fronteiras, inclusive empates exatos
q = np.exp(np.linspace(np.log(1.05), np.log(12), 200001))
i = np.searchsorted(F, q)
g = 100 * np.minimum(q - F[i - 1], F[i] - q) / q
print(np.percentile(g, [10, 25, 50, 75, 90]).round(2), [round((g > u).mean(), 2) for u in (0.25, 0.5, 0.72, 1, 2)])
```

## Registro da revisão R1

Alterações pedidas por auditoria antes do congelamento e sem nenhum resultado disponível: denominadores e detector de referência; intervalos por dia e por semana; justificativa dos limiares; motivos de resultado inconclusivo e proibições posteriores; localização da divergência de contagem; verificação de vazamento, com validação interna refeita por inteiro; Anexo A. Corrigido o valor de 0,14 Hz da redação anterior, que atribuía todo o erro a um só pico: o correto é cerca de 0,10 Hz por pico. Os limiares não mudaram.

## Registro da revisão R2

Responde ao parecer independente de 24/12/2026, antes do congelamento e sem nenhum resultado disponível. **Os limiares de 20%, 2 p.p. e 0,01 não mudaram.**

| Item | Alteração | Seção |
|---|---|---|
| B1 | Pré-validação de metadados separada da avaliação | 4 e 10 |
| B2 | Estratos fixos; sorteio, fronteiras, denominador nulo e descarte definidos | 6.1 e 6.4 |
| B3 | N1 com AUC condicional ao dia e 200 permutações com novo ajuste | 7.1 |
| B4 | `g(q)` definido pela fronteira real; percentis recalculados | 7.2 e Anexo A |
| B5 | P2 e P3 especificados; calibração separada da verificação | 7.2 e 7.3 |
| B6 | Saída de grupo separada da parada geral; precedência dos códigos | 6.1, 7.4 e 8.1 |

Mudanças de regra que a auditoria deve conferir: o segundo pico passa a exigir 12 dB, e não 3 dB, porque o estimador não estava definido; P2 passa a decidir por grupo; a falha de P3 deixa de parar todo o experimento e atinge só H3b; e a cobertura mínima passa a depender do número de grupos mantidos, continuando em seis estratos quando há três.

## Registro da revisão R3

Atende às condições C1 a C3 do parecer independente da R2, de 24/12/2026, antes do congelamento e sem nenhum resultado disponível. **Os limiares de 20%, 2 p.p. e 0,01 não mudaram.**

| Item | Alteração | Seção |
|---|---|---|
| C1 | P2: universo, ausência de par espectral, quantil, ruído, amplitude e tratamento de infinito | 7.2 |
| C2 | P3: grade, tolerância, limite de passos, desempate, falha sem solução, cobertura em quatro sítios-ano e uso de `G_b` | 7.3 |
| C3 | Afirmações sobre 12 dB e Cramér–Rao qualificadas | 5.4 e Anexo A |
| Observações | Peso na AUC, descarte por hipótese, casos degenerados de N1, paradas depois da abertura técnica e errata de H1 | 6.4, 7.1, 7.4, 8.1 e 11 |

Efeito a notar: P2 passa a ter como denominador as detecções pareadas com anotação, inclusive as sem par espectral, o que o torna mais exigente que na R2.
