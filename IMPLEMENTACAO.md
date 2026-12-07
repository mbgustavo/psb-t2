# Implementação

Este documento complementa o [`RELATORIO.md`](RELATORIO.md), que descreve a metodologia em prosa, sem citar código. Para cada item, as funções de cálculo aparecem na ordem de execução do `main.py`, com a seguinte notação:

**`função`**: o que ela faz.  
→ papel dela no item.  
⇒ tabela ou gráfico gravado na pasta do item, quando houver.  
• `função de biblioteca`: o que ela faz ali.  
&emsp;&emsp;↳ **`subfunção`**: função chamada por dentro da anterior ou que usa o resultado dela.  
&emsp;&emsp;⇒ **`plotar_...`**: função que gera um gráfico a partir do cálculo (`arquivo.png`).

## Item a — Interpolação do sinal

**1. `pd.read_csv(arquivo, sep="\t")`** (no `main.py`): lê um arquivo de texto com colunas separadas por tabulação.  
→ carrega o ECG original.

**2. `interpolar_dados`**: interpola todos os canais para uma nova frequência de amostragem.  
→ gera o sinal a 4000 amostras/s.  
⇒ tabela `ECG_XYZ_4000Hz.csv`.  
• `np.arange`: cria o novo eixo de tempo, com passo 1/4000 s.  
• `np.interp`: interpolação linear de cada canal no novo eixo.

&emsp;&emsp;⇒ **`plotar_sinal_ecg`**: plota o original e o interpolado de 3:00 a 3:10, um painel por canal, com as amostras marcadas (`ECG_03-00_a_03-10.png`).

## Item b — Detecção, alinhamento e média dos complexos PQRST

**1. `obter_canais_ecg`**: devolve os nomes das colunas X, Y e Z e verifica se existem.  
→ seleciona os três canais do ECG.

**2. `detectar_picos_r`**: filtra um canal e localiza os picos R.  
→ detecta os batimentos no canal Y.  
• `scipy.signal.find_peaks(..., distance=..., prominence=...)`: encontra os picos com distância e proeminência mínimas.

&emsp;&emsp;↳ **`filtrar_passa_banda`**: filtro Butterworth passa-banda de fase nula.  
&emsp;&emsp;→ realça o QRS (5 a 25 Hz) antes da detecção.  
&emsp;&emsp;• `scipy.signal.butter(..., output="sos")`: projeta o filtro em seções de segunda ordem.  
&emsp;&emsp;• `scipy.signal.sosfiltfilt`: filtra nos dois sentidos (sem atraso de fase).

**3. `extrair_janelas`**: recorta uma janela em torno de cada pico nos três canais.  
→ enquadra os batimentos (250 ms antes e 550 ms depois de R), descartando os incompletos na borda.

**4. `selecionar_batimentos`**: compara cada janela normalizada a um molde mediano por correlação.  
→ rejeita os batimentos morfologicamente discrepantes.  
• `np.linalg.norm`: normaliza cada janela.  
• `np.median(..., axis=0)`: monta o molde mediano.  
• `np.quantile`: quartis para o limite de Tukey.

**5. `np.mean(..., axis=0)`** (no `main.py`): média ao longo dos batimentos.  
→ gera o complexo PQRST promediado.  
⇒ tabela `complexo_pqrst_promediado.csv`.

**6. `calcular_ruido_residual`**: RMS da diferença entre cada complexo aceito e o complexo médio.  
→ estima o ruído residual por canal.  
⇒ tabela `resumo_item_b.csv` (detectados, incluídos, rejeitados e RMS residual).

&emsp;&emsp;⇒ **`plotar_complexo_medio`**: plota os três canais do complexo médio, com as quantidades e o ruído residual (`complexo_pqrst_promediado.png`).

**7. `calcular_vetores_magnitude`**: filtra os canais, promedia e combina os três canais.  
→ gera os vetores magnitude para 25, 40 e 80 Hz.  
⇒ tabela `vetores_magnitude.csv`.  
• `np.sqrt(np.sum(x**2, axis=1))`: raiz da soma dos quadrados dos três canais.

&emsp;&emsp;↳ **`filtrar_passa_alta`**: filtro Butterworth passa-alta de fase nula.  
&emsp;&emsp;→ aplica cada uma das três frequências de corte.

&emsp;&emsp;↳ **`extrair_janelas`**: (acima).  
&emsp;&emsp;→ recorta os batimentos aceitos no sinal filtrado.

&emsp;&emsp;⇒ **`plotar_vetores_magnitude`**: plota os três vetores magnitude (`vetores_magnitude_passa_alta.png`).

## Item c — Intervalos RR

**1. `calcular_intervalos_rr`**: diferença entre picos R consecutivos, em ms.  
→ gera os RR, cada um associado ao ponto médio entre os dois picos.  
⇒ tabela `intervalos_rr.csv`.  
• `np.diff`: diferença entre elementos consecutivos.

&emsp;&emsp;⇒ **`plotar_intervalos_rr`**: gráfico RR × tempo (`RR_x_Tempo.png`).

&emsp;&emsp;&emsp;&emsp;↳ **`formatar_minutos_segundos`**: converte segundos em min:s.  
&emsp;&emsp;&emsp;&emsp;→ formata o eixo de tempo (também usada nos itens e, f e g).

## Item d — Intervalos QT, QTc e duração do QRS

**1. `filtrar_ecg_para_delineacao`**: filtro Butterworth passa-banda de 0,5 a 40 Hz, de fase nula.  
→ remove a deriva de linha de base e o ruído de alta frequência antes da delineação.  
• `scipy.signal.butter` / `scipy.signal.sosfiltfilt`: projeto e aplicação do filtro.

**2. `detectar_limites_qrs`**: delimita o QRS pelo limiar da derivada suavizada.  
→ encontra o início e o fim do QRS.  
• `np.gradient`: derivada temporal do sinal.  
• `scipy.ndimage.label`: numera os trechos contínuos acima do limiar, para escolher o mais próximo de R como QRS.

&emsp;&emsp;↳ **`_suavizar_media_movel`**: média móvel centrada.  
&emsp;&emsp;→ suaviza a magnitude da derivada (10 ms).  
&emsp;&emsp;• `np.convolve(..., mode="same")`: aplica a média móvel mantendo o tamanho do vetor.

&emsp;&emsp;↳ **`_desvio_padrao_robusto`**: 1,4826 × desvio absoluto mediano.  
&emsp;&emsp;→ mede o ruído sem ser afetado por picos.

&emsp;&emsp;⇒ **`_plotar_etapas_limites_qrs`**: plota as etapas intermediárias para um batimento central do canal Y (`etapas_deteccao_qrs.png`).

**3. `detectar_fim_onda_t_por_derivada`**: detecta o fim de T pelo retorno da derivada ao limiar de ruído.  
→ encontra o fim da onda T.  
• `np.argmax(np.abs(...))`: localiza o pico da onda T.  
• `np.sign`: polaridade da onda T.  
• `np.convolve(..., mode="valid")`: verifica a persistência de 20 ms abaixo do limiar.

&emsp;&emsp;⇒ **`_plotar_etapas_fim_onda_t`**: plota as etapas intermediárias para o mesmo batimento (`etapas_fim_onda_t.png`).

**4. `medir_intervalos_qt`**: aplica a delineação a cada batimento e canal.  
→ gera os QRS, QT e QTc de todos os batimentos.  
⇒ tabela `intervalos_qt_por_batimento.csv`.

&emsp;&emsp;↳ **`filtrar_ecg_para_delineacao`**, **`detectar_limites_qrs`**, **`detectar_fim_onda_t_por_derivada`**: (acima).

&emsp;&emsp;↳ **`calcular_qtc`**: correções de Bazett, Fridericia e Framingham.  
&emsp;&emsp;→ corrige cada QT pelo RR precedente.  
&emsp;&emsp;• `np.sqrt` / `np.cbrt`: raiz quadrada (Bazett) e cúbica (Fridericia) do RR.

&emsp;&emsp;⇒ **`plotar_qt_por_tempo`**: gráfico do QT e do QTc de Bazett por batimento (`QT_e_QTc_por_batimento.png`).

**5. `resumir_medidas_qt`**: média, desvio e contagem por canal.  
→ gera a tabela-resumo.  
⇒ tabela `resumo_intervalos_qt.csv`.  
• `DataFrame.groupby(...).agg(...)`: agrupa por canal e calcula as estatísticas.

**6. `medir_intervalos_no_complexo_medio`**: aplica a delineação ao complexo promediado.  
→ mede QRS e QT no sinal promediado.  
⇒ tabela `intervalos_qt_complexo_medio.csv` (com os QTc).

&emsp;&emsp;↳ **`calcular_qtc`** (no `main.py`): (acima).  
&emsp;&emsp;→ corrige o QT do complexo médio pelo RR médio.

## Item e — Estatísticas do RR original e filtrado

**1. `filtrar_media_movel`**: aplica uma média móvel causal de N termos a uma série.  
→ gera o RR filtrado, com o atraso de 1 batimento compensado.  
⇒ tabela `intervalos_rr_filtrados.csv`.  
• `np.ones(N) / N`: cria os N coeficientes iguais.  
• `np.convolve(x, h, mode="valid")`: faz a convolução (aplica o filtro); descarta o transitório.

&emsp;&emsp;⇒ **`plotar_rr_filtrado`**: figura de três painéis com o RR original e filtrado, o efeito da correção do atraso e a resposta do filtro (`RR_original_e_filtrado.png`).

&emsp;&emsp;&emsp;&emsp;↳ **`calcular_resposta_media_movel`**: ganho |H(f)| da média móvel.  
&emsp;&emsp;&emsp;&emsp;→ painel da resposta em frequência.  
&emsp;&emsp;&emsp;&emsp;• `scipy.signal.freqz(h, [1], fs=1)`: resposta em frequência a partir dos coeficientes.

**2. `calcular_estatisticas_por_janela`**: divide as séries em janelas de tempo e calcula as estatísticas de cada uma.  
→ gera a tabela para 5 minutos e para cada minuto, original e filtrado.  
⇒ tabela `estatisticas_rr.csv`.

&emsp;&emsp;↳ **`calcular_estatisticas`**: média, desvio padrão, variância e RMS.  
&emsp;&emsp;→ as quatro grandezas pedidas.  
&emsp;&emsp;• `np.mean`: média.  
&emsp;&emsp;• `np.std(x, ddof=1)` / `np.var(x, ddof=1)`: desvio padrão e variância amostrais (divisão por N−1).  
&emsp;&emsp;• `np.sqrt(np.mean(x**2))`: valor RMS.

## Item f — Seleção dos intervalos RR na faixa de dois desvios-padrão

**1. `resumir_selecao`**: aplica a seleção a várias séries e monta uma tabela.  
→ seleciona o RR original e o filtrado e resume limites e quantidades.  
⇒ tabelas `resumo_selecao_rr.csv` e `intervalos_rr_selecao.csv` (cada RR marcado como selecionado ou não).

&emsp;&emsp;↳ **`selecionar_faixa_desvios`**: máscara dos valores dentro de M ± kσ.  
&emsp;&emsp;→ a regra do enunciado.  
&emsp;&emsp;• `np.mean` / `np.std(x, ddof=1)`: média e desvio padrão dos 5 minutos.  
&emsp;&emsp;• `(x > inf) & (x < sup)`: máscara booleana; `x[mascara]` e `x[~mascara]` separam selecionados e removidos.

&emsp;&emsp;⇒ **`plotar_selecao`**: gráfico com a faixa sombreada e os removidos destacados (`RR_selecao_2_desvios.png`).

## Item g — Espectro de frequências das séries RR

**1. `identificar_ectopicos`**: marca os intervalos que diferem mais de 20% da mediana local.  
→ define a série NN (só a extrassístole removida).  
• `scipy.ndimage.median_filter(x, size=11)`: mediana dos 11 vizinhos de cada intervalo.

**2. `reamostrar_series`**: interpola as séries numa grade uniforme comum.  
→ gera o tacograma a 4 Hz, exigido pela FFT.  
⇒ tabela `rr_reamostrado_4Hz.csv`.  
• `scipy.interpolate.CubicSpline`: spline cúbica que passa pelos pontos (tempo, RR).  
• `np.arange`: grade de tempo com passo 0,25 s.

&emsp;&emsp;⇒ **`plotar_reamostragem`**: tacograma reamostrado e trecho ampliado, mostrando como a spline preenche os buracos (`RR_reamostrado_4Hz.png`).

**3. `calcular_periodograma`**: quadrado da FFT do registro inteiro, normalizado.  
→ espectro "cru" das três séries.  
• `np.fft.rfft` / `np.fft.rfftfreq`: FFT de sinal real e o eixo de frequências.

&emsp;&emsp;⇒ **`plotar_espectros`**: espectros sobrepostos em escala linear e logarítmica (`espectro_periodograma.png`).

**4. `calcular_welch`**: espectro de Welch para uma duração de pedaço.  
→ espectro principal das três séries (pedaços de 128 s).  
• `scipy.signal.welch(..., window="hann", nperseg=..., noverlap=...)`: corta em pedaços com janela de Hann e promedia os periodogramas.

&emsp;&emsp;⇒ **`plotar_espectros`**: (acima) (`espectro_welch.png`).

&emsp;&emsp;⇒ **`plotar_demonstracao_ruido_branco`**: periodograma e Welch de um ruído branco de espectro conhecido, mostrando o efeito da promediação (`welch_ruido_branco.png`).

**5. `estimar_ar_yule_walker`**: coeficientes do modelo AR a partir da autocorrelação.  
→ ajusta o modelo AR de ordem 24.  
• `scipy.linalg.solve_toeplitz`: resolve o sistema de Yule-Walker (matriz de diagonais constantes).

&emsp;&emsp;↳ **`calcular_psd_ar`**: densidade espectral do modelo AR.  
&emsp;&emsp;→ espectro AR das três séries.  
&emsp;&emsp;• `scipy.signal.freqz([1], A)`: resposta em frequência do filtro só de polos.

&emsp;&emsp;⇒ **`plotar_espectros`**: (acima) (`espectro_ar.png`).

**6. `calcular_potencias_faixas`**: área do espectro em cada faixa.  
→ potências VLF, LF e HF e a razão LF/HF de cada método e série.  
⇒ tabela `potencias_espectrais.csv`.

**7. `calcular_welch`** na série NN, com pedaços de 32, 64 e 128 s: (acima).  
→ estuda o efeito do tamanho do pedaço.  
⇒ tabela `welch_tamanho_pedaco_nn.csv`.

&emsp;&emsp;↳ **`calcular_potencias_faixas`**: (acima).

&emsp;&emsp;⇒ **`plotar_tamanhos_pedaco`**: espectros da série NN para os três tamanhos (`welch_tamanho_pedaco_nn.png`).

**8. `calcular_aic`**: critério de Akaike para várias ordens.  
→ justifica a escolha da ordem do AR.  
⇒ tabela `aic_ordem_ar.csv`.  
• `np.log`: termo N·ln(σ²).

&emsp;&emsp;↳ **`estimar_ar_yule_walker`**: (acima).

&emsp;&emsp;⇒ **`plotar_ordem_ar`**: espectros AR da série NN para várias ordens e curvas de AIC (`ordem_ar_aic.png`).
