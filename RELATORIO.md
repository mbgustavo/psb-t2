# Relatório do trabalho

[`PDS_Homework202xB.pdf`](PDS_Homework202xB.pdf)

A partir do [sinal de ECG de três canais, X, Y e Z simultâneos](<ECG_XYZ.txt(fs=1000Hz)>), dado em aula com cinco (5) minutos de duração e amostrado a 1000 amostras/seg., desenvolva os algoritmos e faça as implementações para realizar as seguintes operações:

## Item a — Interpolação do sinal

> Interpole o sinal original para 4000 amostras/s. Fazer o gráfico para ambos os sinais no intervalo de 3:00 a 3:10 minutos (marcando as amostras).

### Metodologia

O sinal foi interpolado para uma frequência de amostragem de 4000 amostras por segundo, preservando a duração do registro. A interpolação linear foi calculada com a biblioteca NumPy. Para comparar os sinais, foi selecionado o intervalo entre 3:00 e 3:10 minutos. Os três canais foram apresentados em gráficos separados, com as amostras originais marcadas e o sinal interpolado sobreposto.

### Resultado e análise

A interpolação fornece uma representação temporal mais densa do ECG, mantendo visíveis as amostras do registro original para comparação. O gráfico permite observar os canais no intervalo solicitado e verificar visualmente como a interpolação representa o sinal entre as amostras originais.

![Comparação dos canais originais e interpolados de ECG entre 3:00 e 3:10](item_a/ECG_03-00_a_03-10.png)

## Item b — Detecção, alinhamento e média dos complexos PQRST

> Desenvolva um algoritmo para detectar cada batimento, enquadrar, alinhar e promediar o complexo PQRST; apresentando o sinal promediado, número de complexos incluídos na promediação, número de rejeitados, estimativa do ruído residual, calcular o vetor magnitude utilizando as seguintes frequências passa-alta em 25, 40 e 80 Hz.

### Metodologia

A análise foi realizada sobre o sinal interpolado a 4000 amostras por segundo. A filtragem digital e a detecção de picos foram realizadas com SciPy, e os cálculos numéricos multicanais com NumPy. Para localizar os batimentos, o canal Y foi filtrado por um filtro Butterworth passa-banda de fase nula, de ordem 3 e frequências de corte de 5 e 25 Hz. A detecção exigiu uma distância mínima de 400 ms entre picos e uma proeminência de pelo menos dois desvios-padrão. Para cada pico R, foi extraída uma janela de 250 ms antes e 550 ms depois do pico. Janelas incompletas nas bordas do registro foram rejeitadas.

Para reduzir a influência de batimentos discrepantes, cada janela multicanal foi centralizada e normalizada, e sua correlação com um molde mediano foi calculada. Foram aceitos os complexos com correlação de pelo menos 0,90 e acima do limite inferior definido pelo critério de Tukey. Como as janelas são referenciadas ao pico R, os complexos ficam alinhados temporalmente; a média dos complexos aceitos forma o sinal promediado. O ruído residual foi estimado pelo RMS da diferença entre cada complexo aceito e o complexo médio, separadamente para cada canal.

Para obter os vetores magnitude, foram aplicados filtros Butterworth passa-alta de ordem 3 e fase nula, com frequências de corte de 25, 40 e 80 Hz, aos três canais. Em cada frequência, os complexos filtrados foram promediados e combinados amostra a amostra pelo cálculo da raiz da soma dos quadrados dos três canais.

### Resultados e análise

Foram detectados 293 complexos. Desses, 281 foram incluídos na média e 12 rejeitados: um por estar incompleto na borda do registro e 11 por divergência morfológica. Os RMS residuais foram 0,1059 no canal X, 0,2142 no canal Y e 0,1058 no canal Z. O canal Y apresentou o maior resíduo entre os três canais.

Os gráficos mostram o complexo PQRST médio, os resíduos por canal e os vetores magnitude obtidos com os três cortes passa-alta. A comparação entre as frequências permite observar como o conteúdo do vetor magnitude muda conforme componentes de frequências mais baixas são removidos pelo filtro.

![Complexos PQRST promediados](item_b/complexo_pqrst_promediado.png)

![Vetores magnitude com filtros passa-alta](item_b/vetores_magnitude_passa_alta.png)

## Item c — Intervalos RR

> Determine em milissegundos todos os intervalos RR consecutivos do registro e faça o gráfico RR x Tempo.

### Metodologia

Foram usados os picos R detectados no item b. Para cada par de picos consecutivos, calculou-se a diferença temporal em milissegundos. Cada intervalo foi associado ao ponto médio entre os instantes dos dois picos delimitadores para compor o gráfico RR em função do tempo.

### Resultados e análise

Foram calculados 292 intervalos RR a partir dos 293 picos detectados. Os intervalos variaram de 705,25 ms a 1294,75 ms. O gráfico apresenta a evolução dos intervalos ao longo do registro e permite visualizar a variabilidade temporal entre batimentos consecutivos.

![Intervalos RR consecutivos em função do tempo](item_c/RR_x_Tempo.png)

## Item d — Intervalos QT, QTc e duração do QRS

> Desenvolva um algoritmo (utilizando qualquer conteúdo teórico estudado na disciplina) para detectar todos os intervalos QT nos três canais do ECG. Depois calcule o QT corrigido (QTc) usando os métodos disponíveis na literatura (mas é preciso comparar com a correção definida por Bazett). Determine também a duração do QRS, o intervalo QT e QTc para o sinal promediado.

### Metodologia

Foram reutilizados os picos R identificados no item b, comuns aos três canais. Cada canal foi processado de modo independente por um filtro Butterworth passa-banda de fase nula, de ordem 3, com cortes em 0,5 e 40 Hz, para reduzir a deriva de linha de base e o ruído de alta frequência sem deslocar os marcadores temporais.

O início e o fim de cada QRS foram delimitados pela magnitude da derivada temporal do sinal filtrado, suavizada por média móvel de 10 ms. Para reduzir a influência da onda P na estimativa do ruído, assumiu-se que ela já terminou 300 ms antes de R; assim, o ruído foi medido entre 400 e 300 ms antes de R. O limiar de atividade combinou quatro desvios robustos acima desse ruído e 8% do máximo de atividade na janela de -120 a +160 ms em torno de R. O segmento de atividade conectado mais próximo de R foi adotado como QRS. Delineações cuja duração estivesse fora de 40 a 200 ms foram rejeitadas.

Para tornar o procedimento inspecionável, também é gerado um gráfico diagnóstico para um batimento central do canal Y. O ECG filtrado e a magnitude da derivada antes e depois da suavização são exibidos incluindo a janela de ruído, com a janela de busca destacada. A máscara antes e depois do preenchimento de lacunas mostra o componente selecionado.

O fim da onda T foi determinado pelo método do limiar da derivada. Após o fim do QRS, procurou-se o máximo da onda T entre 40 ms após o QRS e o menor dos limites de 600 ms após R ou 100 ms antes do próximo R. A polaridade foi inferida pelo maior desvio em relação à linha de base. A linha de base e o ruído pré-QRS foram estimados no intervalo de 400 a 300 ms antes de R, sob a mesma suposição de que a onda P já terminou antes desse trecho. A derivada, suavizada em 8 ms e orientada para a porção descendente de T, foi comparada a um limiar formado pelo ruído pré-QRS mais três desvios robustos, limitado inferiormente a 5% da maior inclinação da descida. O primeiro trecho de 20 ms continuamente abaixo desse limiar definiu o fim de T. O intervalo QT foi calculado entre o início de QRS e esse marcador.

Um segundo gráfico diagnóstico, para o mesmo batimento central do canal Y, apresenta a busca da onda T, o início da procura da descida, a derivada orientada antes e depois da suavização, os limiares e a verificação do trecho de persistência.

Para cada QT válido, empregou-se o RR precedente. Foram calculadas as correções de Bazett, QTc = QT / √RR; Fridericia, QTc = QT / ∛RR; e Framingham, QTc = QT + 0,154 × (1 - RR), usando segundos nas fórmulas. No complexo médio, foi utilizado o RR médio de 1021,04 ms para as três correções. O mesmo procedimento de delineação foi aplicado separadamente aos seus três canais.

### Resultados

Foram avaliadas 879 combinações de batimento e canal. Obtiveram-se 875 intervalos QT válidos: os três primeiros complexos não dispunham da janela pré-R integral para estimativa de ruído e uma delineação do canal X foi rejeitada por resultar em QRS de 279,75 ms. As médias dos intervalos foram, respectivamente para os canais X, Y e Z: QRS de 80,36, 91,26 e 109,78 ms; QT de 400,79, 398,02 e 400,68 ms; QTc de Bazett de 396,64, 394,13 e 396,74 ms; QTc de Fridericia de 398,00, 395,40 e 398,03 ms; e QTc de Framingham de 397,38, 394,78 e 397,44 ms.

No complexo médio, usando a janela de ruído específica entre 250 e 200 ms antes de R, foram obtidos QRS de 80,25, 91,25 e 109,25 ms; QT de 409,25, 398,50 e 413,25 ms; QTc de Bazett de 405,01, 394,37 e 408,97 ms; QTc de Fridericia de 406,42, 395,74 e 410,39 ms; e QTc de Framingham de 406,01, 395,26 e 410,01 ms, para X, Y e Z, respectivamente. Para essas correções foi usado o RR médio de 1021,04 ms.

### Análise

As três correções produziram valores próximos porque o RR médio foi próximo de um segundo, condição em que as fórmulas convergem. Bazett apresentou valores ligeiramente menores que Fridericia e Framingham neste registro. As diferenças entre canais refletem as diferentes projeções do vetor cardíaco e, principalmente, a dificuldade inerente de definir o retorno de T à linha de base em cada derivação. O método de limiar da derivada evita definir esse ponto diretamente pela amplitude, mas ainda depende de boa relação sinal-ruído e pode falhar em ondas T muito pequenas, bifásicas ou fundidas com outra onda; por isso, as rejeições foram mantidas explicitamente nos resultados.

O aumento observado nos intervalos QT e QTc dos complexos promediados, em comparação com as médias individuais dos batimentos, pode estar relacionado ao processo de promediação, que reduz a influência de ruídos e variações morfológicas entre os batimentos, tornando as transições das ondas P, QRS e T mais definidas. Essa alteração pode influenciar a identificação dos pontos de início e término das ondas, especialmente do término da onda T, resultando em intervalos QT ligeiramente maiores. O efeito nos três canais foram aumentos de aproximadamente 8,46 ms no canal X, 0,48 ms no canal Y e 12,57 ms no canal Z. Portanto, embora a promediação favoreça a delineação ao melhorar a relação sinal-ruído, os resultados indicam que as medidas obtidas no complexo médio não são necessariamente equivalentes à média das medidas individuais.

![Intervalos QT e QTc de Bazett por batimento nos três canais](item_d/QT_e_QTc_por_batimento.png)

![Etapas intermediárias da detecção dos limites QRS](item_d/etapas_deteccao_qrs.png)

![Etapas intermediárias da detecção do fim da onda T](item_d/etapas_fim_onda_t.png)

## Item e — Estatísticas do RR original e filtrado

> Calcule a média, o desvio padrão, variância e valor RMS para os sinais RR original e filtrado, utilizando um filtro MA de 3 termos, para 5 minutos e em intervalos de 1 minuto para ambos os sinais (considerar os atrasos devidos à operação de filtragem);

### Metodologia

Foi utilizada a série dos 292 intervalos RR do item c, incluindo os dois intervalos associados à extrassístole, por se tratar do sinal original. A série tem uma amostra por batimento, de modo que as frequências envolvidas são expressas em ciclos por batimento. Cada intervalo foi associado ao ponto médio entre os dois picos R que o delimitam, como no item c.

O filtro de média móvel (MA) de 3 termos foi implementado na forma causal, y[n] = (x[n] + x[n−1] + x[n−2]) / 3, por convolução com NumPy. Por ser um filtro FIR com coeficientes simétricos, ele introduz um atraso de grupo de (N − 1)/2 amostras, isto é, de um batimento: a saída no instante n representa o batimento n − 1. O atraso foi compensado associando cada saída ao instante do batimento central da média, o que torna o resultado equivalente a uma média móvel centrada. As duas primeiras saídas, calculadas antes de o filtro dispor de três valores reais, foram descartadas como transitório, restando 290 valores filtrados.

A resposta em frequência do filtro, calculada com SciPy, tem módulo |1 + 2·cos(2πf)| / 3: ganho unitário em f = 0, ganho de 1/3 em f = 1/4 ciclo por batimento (oscilação respiratória típica, com cerca de quatro batimentos por ciclo) e zero em f = 1/3 ciclo por batimento. O filtro, portanto, preserva as variações lentas do RR e atenua as oscilações de batimento a batimento.

A média, o desvio-padrão, a variância e o valor RMS foram calculados para os 5 minutos inteiros e para cada intervalo de 1 minuto, tanto no sinal original quanto no filtrado. Cada valor foi atribuído ao minuto do seu instante; no sinal filtrado, usou-se o instante já corrigido do atraso. O desvio-padrão e a variância são amostrais, com divisão por N − 1, e o valor RMS é a raiz da média dos quadrados.

### Resultados

| Janela  | N   | Média (ms) | DP (ms) | Variância (ms²) | RMS (ms) | N filtr. | Média filtr. (ms) | DP filtr. (ms) | Variância filtr. (ms²) | RMS filtr. (ms) |
| ------- | --- | ---------- | ------- | --------------- | -------- | -------- | ----------------- | -------------- | ---------------------- | --------------- |
| 0–5 min | 292 | 1021,0     | 46,0    | 2119,8          | 1022,1   | 290      | 1021,0            | 33,1           | 1095,9                 | 1021,5          |
| 0–1 min | 58  | 1026,8     | 73,2    | 5354,0          | 1029,3   | 57       | 1027,4            | 42,9           | 1841,0                 | 1028,2          |
| 1–2 min | 59  | 1030,3     | 31,1    | 967,4           | 1030,8   | 59       | 1029,9            | 23,7           | 560,8                  | 1030,2          |
| 2–3 min | 58  | 1021,3     | 33,2    | 1100,2          | 1021,9   | 58       | 1021,6            | 26,3           | 694,2                  | 1021,9          |
| 3–4 min | 59  | 1020,6     | 43,8    | 1916,0          | 1021,6   | 59       | 1020,5            | 38,3           | 1467,5                 | 1021,2          |
| 4–5 min | 58  | 1006,0     | 32,9    | 1080,1          | 1006,5   | 57       | 1005,4            | 25,2           | 632,8                  | 1005,7          |

### Análise

As médias do sinal filtrado coincidem com as do original, com diferenças inferiores a 1 ms, como esperado de um filtro com ganho unitário em frequência zero. O último minuto apresenta média menor, cerca de 1006 ms, indicando ligeiro aumento da frequência cardíaca no fim do registro.

O desvio-padrão e a variância diminuem após a filtragem, pois a média móvel atenua as oscilações rápidas, principalmente a arritmia sinusal respiratória. A redução da variância, entre 23% e 66% conforme a janela, é menor que a de um ruído branco (que cairia para 1/3), porque parte da variabilidade do RR é lenta e passa pelo filtro quase sem atenuação; isso fica evidente no minuto 3–4, em que a subida lenta do RR mantém 77% da variância. O primeiro minuto apresenta o maior desvio-padrão do sinal original, 73,2 ms, devido ao par de intervalos da extrassístole (705,3 e 1294,7 ms). O filtro reduz esse valor para 42,9 ms, mas não remove o batimento ectópico: ele o espalha pelos três valores vizinhos, como mostra o trecho ampliado da figura.

O valor RMS ficou praticamente igual à média em todas as janelas, pois RMS² = média² + variância (com divisão por N) e a média do RR, de cerca de 1020 ms, é muito maior que seu desvio-padrão. Para essa série, o RMS não acrescenta informação sobre a variabilidade; ele seria informativo somente após a remoção da média, quando passaria a coincidir com o desvio-padrão.

A correção do atraso não altera os valores filtrados, apenas os instantes a que eles são associados. Sem ela, a saída do filtro aparece um batimento depois do evento correspondente, como se observa no trecho ampliado em torno da extrassístole, e alguns valores seriam atribuídos ao minuto seguinte. Os dois valores perdidos no transitório pertencem ao primeiro e ao último minuto, que ficaram com 57 valores filtrados.

![Intervalos RR original e filtrado por média móvel de 3 termos, trecho ampliado e resposta em frequência do filtro](item_e/RR_original_e_filtrado.png)

## Item f — Seleção dos intervalos RR na faixa de dois desvios-padrão

> Selecione os intervalos RR para a faixa: M<sub>RR</sub> − 2σ < RR < M<sub>RR</sub> + 2σ;

### Metodologia

A média M<sub>RR</sub> e o desvio-padrão amostral (divisão por N − 1) foram calculados sobre os 5 minutos inteiros, isto é, os mesmos valores da linha de 0 a 5 minutos do item e. Foram mantidos os intervalos estritamente dentro da faixa M<sub>RR</sub> ± 2σ. Para uma distribuição gaussiana, essa faixa contém cerca de 95% dos valores.

A seleção foi aplicada ao RR original e, para comparação, ao RR filtrado pela média móvel de 3 termos do item e, cada um com a sua própria média e desvio-padrão. A série selecionada a partir do RR original é a utilizada no item g. Os cálculos foram feitos com NumPy.

### Resultados

| Série       | M<sub>RR</sub> (ms) | σ (ms) | Faixa (ms)     | Selecionados | Removidos | Média após (ms) | σ após (ms) |
| ----------- | ------------------- | ------ | -------------- | ------------ | --------- | --------------- | ----------- |
| RR original | 1021,0              | 46,0   | 929,0 a 1113,1 | 283          | 9         | 1020,8          | 35,0        |
| RR filtrado | 1021,0              | 33,1   | 954,8 a 1087,2 | 278          | 12        | 1020,7          | 27,6        |

No RR original foram removidos os dois intervalos da extrassístole (705,3 e 1294,7 ms, perto de 0:35), seis intervalos normais logo após ela (900,0 e 899,7 ms, e quatro entre 1120,2 e 1168,3 ms, entre 0:37 e 0:45) e um intervalo de 914,0 ms perto de 3:04. No RR filtrado, os removidos se concentram no trecho da extrassístole e nos vales e picos lentos perto de 3:04, 3:58 e 4:26.

### Análise

A regra removeu a extrassístole, mas é puramente estatística e não distingue um batimento ectópico de uma variação fisiológica extrema. Os intervalos curtos seguidos de longos logo após a extrassístole correspondem à turbulência da frequência cardíaca, uma resposta reflexa normal ao batimento prematuro: o coração acelera brevemente e depois desacelera antes de voltar ao ritmo de base. Esses intervalos foram removidos apenas por estarem nos extremos da distribuição.

Outra limitação é que o próprio valor atípico infla o desvio-padrão e alarga a faixa: o par de intervalos da extrassístole contribui de forma relevante para o desvio-padrão de 46,0 ms. Com um desvio-padrão menor, mais intervalos normais ficariam fora da faixa.

No RR filtrado, a faixa é mais estreita porque a média móvel reduz o desvio-padrão, e por isso mais valores são removidos, embora o sinal seja mais suave. A extrassístole, espalhada pelo filtro em três valores vizinhos, continua presente e é removida, assim como trechos de variação lenta que nada têm de anômalo.

![Seleção dos intervalos RR original e filtrado na faixa de dois desvios-padrão](item_f/RR_selecao_2_desvios.png)

## Item g — Espectro de frequências das séries RR

> Calcule o espectro de frequências (por exemplo, FFT, AR, etc.) da série temporal RR original e da selecionada no item (f), e compare-os.

### Metodologia

Foram analisadas as duas séries pedidas no enunciado: o RR original, com 292 intervalos, e o RR selecionado no item f, com 283 intervalos dentro da faixa M<sub>RR</sub> ± 2σ.

Como a série RR tem uma amostra por batimento, com espaçamento irregular no tempo, cada série foi reamostrada numa grade uniforme de 4 Hz por interpolação por spline cúbica, com SciPy. A spline passa pelos pontos disponíveis e preenche as lacunas deixadas pela seleção. A grade foi restrita ao trecho comum às duas séries, de 0,615 a 297,615 s, totalizando 1189 amostras, sem extrapolação. A frequência de 4 Hz fica bem acima do dobro da maior frequência de interesse, 0,40 Hz. A média de cada série foi removida antes da estimação espectral, e a densidade espectral de potência de um lado foi normalizada em ms²/Hz de modo que sua área seja a variância do sinal (teorema de Parseval). A potência de cada faixa foi obtida integrando a densidade nas faixas clássicas da variabilidade da frequência cardíaca: VLF abaixo de 0,04 Hz, LF de 0,04 a 0,15 Hz e HF de 0,15 a 0,40 Hz. A razão LF/HF foi calculada a partir delas. A faixa VLF não é confiável em registros de 5 minutos e não foi usada nas comparações.

Foram usados três estimadores:

- **Periodograma:** quadrado do módulo da FFT do registro inteiro, calculada com NumPy, sem janela. A resolução é de 1/297 s ≈ 0,0034 Hz, mas cada barra é uma estimativa isolada e, por isso, muito ruidosa.
- **Welch:** o sinal é dividido em pedaços com janela de Hann e 50% de sobreposição, o periodograma de cada pedaço é calculado e os resultados são promediados, com SciPy. A promediação reduz o ruído da estimativa aproximadamente com a raiz do número de pedaços, ao custo da resolução, que passa a ser o inverso da duração do pedaço. Foram usados pedaços de 128 s, resultando em 3 pedaços e resolução de 0,0078 Hz.
- **Autorregressivo (AR):** o sinal é modelado como x[n] = a<sub>1</sub>·x[n−1] + … + a<sub>p</sub>·x[n−p] + e[n], com e[n] ruído branco. Os coeficientes foram estimados pelas equações de Yule-Walker, um sistema linear com matriz de Toeplitz montado a partir da autocorrelação do sinal, resolvido com SciPy. A autocorrelação foi estimada com divisão pelo número total de amostras (estimador enviesado), o que garante um modelo estável. O modelo equivale a ruído branco passando por um filtro só de polos, e o espectro é dado por 2σ²·|H(f)|²/f<sub>s</sub>, em que σ² é a variância do erro de previsão. A ordem foi escolhida pelo critério de informação de Akaike, AIC = N·ln(σ²) + 2p, que equilibra a qualidade do ajuste com o número de parâmetros, testando as ordens 8, 12, 16, 20, 24, 32, 48 e 64.

A duração dos pedaços do Welch foi escolhida em função da faixa LF, cuja menor frequência, 0,04 Hz, corresponde a ciclos de 25 s. A recomendação mais rígida é que a janela dure cerca de dez vezes o período da menor frequência de interesse, isto é, 250 s; somente o registro inteiro, com cerca de doze ciclos, atende a essa duração. O mínimo prático usualmente citado para a faixa LF é de cerca de 2 minutos, atendido pelos pedaços de 128 s, que contêm cerca de cinco ciclos de 25 s.

O número de pedaços determina a confiabilidade de cada barra do espectro. Como cada barra segue uma distribuição qui-quadrado com 2K graus de liberdade, o intervalo de confiança de 95% do valor verdadeiro vai de 0,27 a 39 vezes o valor estimado com K = 1 (periodograma) e de 0,42 a 4,9 vezes com K = 3 (pedaços de 128 s). Para ilustrar o efeito da promediação, o periodograma e o Welch com pedaços de 64 s também foram aplicados a um ruído branco de variância unitária, com o mesmo número de amostras, cujo espectro verdadeiro é plano e conhecido (0,5 /Hz).

### Resultados

A demonstração com ruído branco resultou em média de 0,48 e desvio entre barras de 0,47 no periodograma, contra média de 0,49 e desvio de 0,17 no Welch com 8 pedaços, uma redução de 2,7 vezes, próxima de √8 ≈ 2,8.

No periodograma, a área do espectro coincidiu com a variância das séries reamostradas: 1913,2 ms² no original e 1702,8 ms² no selecionado. Ambas apresentam um pico em cerca de 0,23 Hz, dentro da faixa HF. Essa frequência é compatível com uma modulação respiratória de aproximadamente 14 ciclos por minuto, mas, como a respiração não foi medida, o espectro sozinho não confirma que essa seja a origem do pico. Também há oscilações em torno de 0,1 Hz na faixa LF e grande potência em VLF, perto de 0,01 Hz.

| Método       | Série       | LF (ms²) | HF (ms²) | LF/HF |
| ------------ | ----------- | -------- | -------- | ----- |
| Periodograma | Original    | 403,4    | 702,9    | 0,57  |
| Periodograma | Selecionado | 613,0    | 375,2    | 1,63  |
| Welch 128 s  | Original    | 395,5    | 593,5    | 0,67  |
| Welch 128 s  | Selecionado | 586,6    | 355,7    | 1,65  |
| AR, p = 24   | Original    | 394,5    | 704,3    | 0,56  |
| AR, p = 24   | Selecionado | 594,4    | 363,5    | 1,64  |

O menor AIC ocorreu na ordem 24 para a série selecionada e na ordem 12 para o RR original. A ordem 24 foi adotada para ambas, por uniformidade. O AIC foi calculado sobre o sinal reamostrado a 4 Hz, em que amostras vizinhas são produzidas pela spline e são fortemente correlacionadas; o número efetivo de observações independentes é bem menor que 1189, o que tende a favorecer ordens mais altas. A ordem escolhida deve, portanto, ser vista como indicativa, e foi confirmada pela inspeção dos espectros para diferentes ordens. As áreas dos espectros AR (1924,5 e 1719,7 ms²) diferiram menos de 1% das variâncias das séries.

### Análise

**Original × selecionado.** A extrassístole produz no tacograma um par localizado de intervalos, um curto e outro longo. Essa perturbação abrupta distribui energia por várias frequências e eleva o patamar espectral do RR original, visível na escala logarítmica. A interpolação acentua o efeito, porque a spline oscila antes e depois do salto brusco (sobressinal). Com isso, a potência em HF do RR original fica cerca de 67% a 94% maior que a do selecionado, e a razão LF/HF cai para 0,56 a 0,67. A seleção do item f reduz esse patamar.

**Efeito da seleção e da interpolação.** A potência em LF do selecionado ficou maior que a do original, embora sua variância (1702,8 ms²) seja menor. A causa está no trecho da turbulência pós-extrassístole: a seleção removeu os intervalos do topo da turbulência, mas manteve um intervalo de 1111 ms em 0:40. Ao preencher a lacuna de cerca de 6 s até o intervalo seguinte, a spline cúbica ultrapassou os pontos vizinhos e criou uma elevação de cerca de 1220 ms, maior que qualquer intervalo real do registro. Essa oscilação fictícia, lenta, acrescenta potência em LF e eleva a razão LF/HF para cerca de 1,65.

**Periodograma, Welch e AR.** O periodograma tem a melhor resolução, mas é serrilhado: barras vizinhas variam de até uma ordem de grandeza, e o intervalo de confiança de cada barra é muito largo. Esse serrilhado é ruído da estimativa, como mostra a demonstração com ruído branco, em que picos falsos de até sete vezes o valor verdadeiro aparecem num espectro que deveria ser plano. O Welch reduz esse ruído pela promediação. Os pedaços de 128 s preservam cerca de cinco ciclos na menor frequência de LF e produzem resultados de LF/HF próximos aos do periodograma (1,65 contra 1,63 para a série selecionada; 0,67 contra 0,57 para a original).

O modelo AR usa o registro inteiro de uma vez e ainda assim produz uma curva lisa, pois todo o espectro depende de poucos coeficientes, o que o torna atrativo para registros curtos. Em contrapartida, ele depende da ordem: com p = 8 o pico em 0,23 Hz se alarga e a faixa LF perde estrutura, enquanto com p = 64 surgem picos espúrios; a ordem também desloca levemente a posição desse pico. No RR original, o modelo tentou representar a perturbação abrupta da extrassístole com os mesmos polos e deformou o pico em 0,23 Hz, que ficou mais baixo e mais largo, enquanto o Welch preservou sua forma e somou o patamar de potência. Por fazer menos suposições sobre o sinal e ter resolução e incerteza conhecidas, o Welch com pedaços de 128 s foi adotado como estimador principal, e o AR como verificação independente.

![Tacograma reamostrado a 4 Hz e trecho ampliado em torno da extrassístole](item_g/RR_reamostrado_4Hz.png)

![Periodograma das séries original e selecionada](item_g/espectro_periodograma.png)

![Demonstração do efeito da promediação de Welch em ruído branco](item_g/welch_ruido_branco.png)

![Espectro de Welch das séries original e selecionada](item_g/espectro_welch.png)

![Espectro AR das séries original e selecionada](item_g/espectro_ar.png)

![Efeito da ordem do modelo AR e critério de Akaike](item_g/ordem_ar_aic.png)

## Interface gráfica

### Metodologia

Foi criada uma interface web local com módulos da biblioteca padrão do Python: servidor HTTP, threads, serialização JSON e abertura do navegador. A página organiza os resultados por item, mostra o enunciado de cada operação, exibe tabelas CSV como tabelas HTML paginadas e aceita arquivos ECG tabulados em TXT ou CSV. Os controles de configuração são preenchidos a partir dos valores padrão do processamento, que também podem ser alterados antes da execução. A configuração cobre frequência de interpolação e janela do gráfico, janelas de batimento, filtro e critérios de detecção de picos R, correlação mínima, cortes do vetor magnitude, janela de ruído do complexo médio, média móvel, limite de seleção RR, reamostragem, duração de segmentos Welch e ordens dos modelos AR. O processamento completo é iniciado em um processo separado; uma thread lê sua saída sem bloquear o servidor. Os gráficos são gravados em PNG nas pastas dos itens. Para visualização na página, cada figura também é exportada como SVG vetorial temporário fora do repositório, com controles de ampliação, redução, ajuste à tela e deslocamento por arraste, habilitado após ampliar e limitado às bordas visíveis do gráfico. O servidor escuta somente na máquina local, escolhe uma porta disponível e serve apenas os arquivos de resultado listados.

### Resultados e análise

A interface oferece um ponto de entrada visual para executar a análise completa, escolher o sinal de entrada, consultar os enunciados e examinar os resultados produzidos. Tabelas grandes são apresentadas em páginas de 100 linhas.

### Capturas da interface

As capturas mostram a configuração de parâmetros, os gráficos e tabelas abertos na página. As duas visualizações do vetor magnitude comparam os cortes passa-altas padrão de 25, 40 e 80 Hz com a configuração alternativa de 30, 50 e 80 Hz; os dois gráficos foram calculados com o mesmo registro e os mesmos batimentos aceitos. A captura da configuração exibe outros campos alterados como exemplo de ajustes disponíveis.

![Interface](capturas/interface/inicio.png)

![Vetor magnitude com cortes de 25, 40 e 80 Hz](capturas/interface/02_comparacao_cortes.png)

![Vetor magnitude com cortes alternativos de 30, 50 e 80 Hz](capturas/interface/06_comparacao_cortes_alternativos.png)

![Espectro AR na interface](capturas/interface/03_grafico_espectros.png)

![Tabela de potências espectrais](capturas/interface/05_tabela_potencias.png)

![Amostras descartadas do RR selecionado](capturas/interface/rr_zoom.png)

## Documentação do repositório

Foi criado um documento complementar, referenciado na descrição do projeto, que lista para cada item as funções de bibliotecas utilizadas e descreve brevemente as funções implementadas. O relatório mantém a descrição da metodologia em prosa, independente do código.
