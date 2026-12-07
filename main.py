"""Processamento do sinal de ECG para o trabalho."""

from pathlib import Path

import numpy as np
import pandas as pd
from item_a import utils as utils_a
from item_b import utils as utils_b
from item_c import utils as utils_c
from item_d import utils as utils_d
from item_e import utils as utils_e
from item_f import utils as utils_f
from item_g import utils as utils_g

# Item a do trabalho: interpolar o sinal de ECG de 1000 para 4000 amostras/s e plotar o gráfico.
arquivo_entrada = "ECG_XYZ.txt(fs=1000Hz)"
arquivo_saida = "item_a/ECG_XYZ_4000Hz.csv"
frequencia_nova = 4000  # amostras por segundo

dados = pd.read_csv(arquivo_entrada, sep="\t")
dados_interpolados = utils_a.interpolar_dados(dados, arquivo_entrada, frequencia_nova)
dados_interpolados.to_csv(arquivo_saida, index=False)
print(f"Sinal interpolado salvo em: {arquivo_saida}")

arquivo_grafico = "item_a/ECG_03-00_a_03-10.png"
inicio_grafico = 180  # segundos (3:00)
fim_grafico = 190  # segundos (3:10)
utils_a.plotar_sinal_ecg(
    inicio_grafico,
    fim_grafico,
    frequencia_nova,
    dados,
    dados_interpolados,
    arquivo_grafico,
)

# Item b do trabalho: detectar, alinhar e promediar os complexos PQRST.
diretorio_item_b = Path("item_b")
diretorio_item_b.mkdir(parents=True, exist_ok=True)
canais_item_b = utils_b.obter_canais_ecg(dados_interpolados)
sinais_item_b = dados_interpolados[canais_item_b].to_numpy(dtype=float)
picos_detectados = utils_b.detectar_picos_r(sinais_item_b[:, 1], frequencia_nova)
amostras_antes = int(round(0.25 * frequencia_nova))
amostras_depois = int(round(0.55 * frequencia_nova))
janelas, picos_validos, rejeitados_borda = utils_b.extrair_janelas(
    sinais_item_b,
    picos_detectados,
    amostras_antes,
    amostras_depois,
)
mascara_aceitos = utils_b.selecionar_batimentos(janelas)
batimentos_aceitos = janelas[mascara_aceitos]
picos_aceitos = picos_validos[mascara_aceitos]
if len(batimentos_aceitos) == 0:
    raise ValueError("Nenhum batimento foi aceito para a promediação do item b.")

sinal_medio = np.mean(batimentos_aceitos, axis=0)
ruido_residual = utils_b.calcular_ruido_residual(batimentos_aceitos, sinal_medio)
tempo_relativo = np.arange(-amostras_antes, amostras_depois + 1) / frequencia_nova
frequencias_corte_magnitude = (25, 40, 80)
vetores_magnitude = utils_b.calcular_vetores_magnitude(
    sinais_item_b,
    picos_aceitos,
    frequencia_nova,
    amostras_antes,
    amostras_depois,
    frequencias_corte_magnitude,
)

tabela_pqrst = pd.DataFrame({"TempoRelativo_s": tempo_relativo})
for indice, canal in enumerate(canais_item_b):
    tabela_pqrst[canal] = sinal_medio[:, indice]
tabela_pqrst.to_csv(diretorio_item_b / "complexo_pqrst_promediado.csv", index=False)

tabela_magnitude = pd.DataFrame({"TempoRelativo_s": tempo_relativo})
for frequencia_corte, vetor in vetores_magnitude.items():
    tabela_magnitude[f"Magnitude_passa_alta_{frequencia_corte}Hz"] = vetor
tabela_magnitude.to_csv(diretorio_item_b / "vetores_magnitude.csv", index=False)

quantidade_rejeitada = rejeitados_borda + int((~mascara_aceitos).sum())
resumo_item_b = pd.DataFrame(
    [
        {
            "FrequenciaAmostragem_Hz": frequencia_nova,
            "ComplexosDetectados": len(picos_detectados),
            "ComplexosIncluidos": len(batimentos_aceitos),
            "ComplexosRejeitados": quantidade_rejeitada,
            "RejeitadosPorBorda": rejeitados_borda,
            "RejeitadosPorMorfologia": int((~mascara_aceitos).sum()),
            "RMSResidual_X": ruido_residual[0],
            "RMSResidual_Y": ruido_residual[1],
            "RMSResidual_Z": ruido_residual[2],
        }
    ]
)
resumo_item_b.to_csv(diretorio_item_b / "resumo_item_b.csv", index=False)

utils_b.plotar_complexo_medio(
    tempo_relativo,
    sinal_medio,
    canais_item_b,
    len(batimentos_aceitos),
    quantidade_rejeitada,
    ruido_residual,
    diretorio_item_b / "complexo_pqrst_promediado.png",
)
utils_b.plotar_vetores_magnitude(
    tempo_relativo,
    vetores_magnitude,
    diretorio_item_b / "vetores_magnitude_passa_alta.png",
)
print(
    "Item b concluído: "
    f"{len(batimentos_aceitos)} complexos incluídos e "
    f"{quantidade_rejeitada} rejeitados."
)

# Item c do trabalho: calcular e plotar os intervalos RR dos picos do item b.
diretorio_item_c = Path("item_c")
diretorio_item_c.mkdir(parents=True, exist_ok=True)
tempos_picos_r = dados_interpolados.loc[picos_detectados, "SamplingInterval"].to_numpy()
intervalos_rr = utils_c.calcular_intervalos_rr(tempos_picos_r)
intervalos_rr.to_csv(diretorio_item_c / "intervalos_rr.csv", index=False)
utils_c.plotar_intervalos_rr(intervalos_rr, diretorio_item_c / "RR_x_Tempo.png")
print(f"Item c concluído: {len(intervalos_rr)} intervalos RR calculados.")

# Item d: medir QRS, QT e QTc nos três canais e no complexo PQRST médio.
diretorio_item_d = Path("item_d")
diretorio_item_d.mkdir(parents=True, exist_ok=True)
# Gera um exemplo intermediário de cada etapa da delineação no canal Y,
# usando um batimento central para evitar as bordas do registro.
indice_pico_diagnostico = len(picos_detectados) // 2
sinal_y_filtrado_diagnostico = utils_d.filtrar_ecg_para_delineacao(
    sinais_item_b[:, 1], frequencia_nova
)
_, fim_qrs_diagnostico = utils_d.detectar_limites_qrs(
    sinal_y_filtrado_diagnostico,
    int(picos_detectados[indice_pico_diagnostico]),
    frequencia_nova,
    arquivo_diagnostico=diretorio_item_d / "etapas_deteccao_qrs.png",
)
proximo_pico_diagnostico = (
    int(picos_detectados[indice_pico_diagnostico + 1])
    if indice_pico_diagnostico + 1 < len(picos_detectados)
    else None
)
utils_d.detectar_fim_onda_t_por_derivada(
    sinal_y_filtrado_diagnostico,
    int(picos_detectados[indice_pico_diagnostico]),
    fim_qrs_diagnostico,
    proximo_pico_diagnostico,
    frequencia_nova,
    arquivo_diagnostico=diretorio_item_d / "etapas_fim_onda_t.png",
)
medidas_qt = utils_d.medir_intervalos_qt(
    sinais_item_b,
    canais_item_b,
    picos_detectados,
    frequencia_nova,
)
medidas_qt.to_csv(diretorio_item_d / "intervalos_qt_por_batimento.csv", index=False)
resumo_qt = utils_d.resumir_medidas_qt(medidas_qt)
resumo_qt.to_csv(diretorio_item_d / "resumo_intervalos_qt.csv", index=False)

medidas_complexo_medio = utils_d.medir_intervalos_no_complexo_medio(
    sinal_medio,
    canais_item_b,
    frequencia_nova,
    amostras_antes,
    inicio_janela_ruido_ms=250,
    fim_janela_ruido_ms=200,
)
rr_medio_ms = np.mean(np.diff(picos_detectados)) * 1000 / frequencia_nova
qtcs_complexo_medio = utils_d.calcular_qtc(
    medidas_complexo_medio["QT_ms"].to_numpy(),
    np.full(len(medidas_complexo_medio), rr_medio_ms),
)
medidas_complexo_medio = pd.concat(
    [medidas_complexo_medio, qtcs_complexo_medio], axis=1
)
medidas_complexo_medio.insert(1, "RRMedio_ms", rr_medio_ms)
medidas_complexo_medio.to_csv(
    diretorio_item_d / "intervalos_qt_complexo_medio.csv", index=False
)
utils_d.plotar_qt_por_tempo(medidas_qt, diretorio_item_d / "QT_e_QTc_por_batimento.png")
print(
    "Item d concluído: "
    f"{medidas_qt['QT_ms'].notna().sum()} medidas QT válidas de "
    f"{len(medidas_qt)} tentativas nos três canais."
)

# Item e: estatísticas do RR original e filtrado por média móvel de 3 termos,
# nos 5 minutos e em janelas de 1 minuto, com o atraso do filtro corrigido.
diretorio_item_e = Path("item_e")
diretorio_item_e.mkdir(parents=True, exist_ok=True)
quantidade_termos_media_movel = 3
tempos_rr = intervalos_rr["TempoMedio_s"].to_numpy()
valores_rr = intervalos_rr["IntervaloRR_ms"].to_numpy()
rr_filtrado, tempos_rr_filtrado, tempos_rr_filtrado_sem_correcao = (
    utils_e.filtrar_media_movel(valores_rr, tempos_rr, quantidade_termos_media_movel)
)
pd.DataFrame(
    {"TempoMedio_s": tempos_rr_filtrado, "IntervaloRRFiltrado_ms": rr_filtrado}
).to_csv(diretorio_item_e / "intervalos_rr_filtrados.csv", index=False)
estatisticas_rr = utils_e.calcular_estatisticas_por_janela(
    {
        "original": (tempos_rr, valores_rr),
        "filtrado": (tempos_rr_filtrado, rr_filtrado),
    }
)
estatisticas_rr.to_csv(diretorio_item_e / "estatisticas_rr.csv", index=False)
utils_e.plotar_rr_filtrado(
    tempos_rr,
    valores_rr,
    rr_filtrado,
    tempos_rr_filtrado,
    tempos_rr_filtrado_sem_correcao,
    quantidade_termos_media_movel,
    diretorio_item_e / "RR_original_e_filtrado.png",
)
print(
    "Item e concluído: "
    f"{len(valores_rr)} intervalos RR originais e {len(rr_filtrado)} filtrados."
)

# Item f: selecionar os intervalos RR na faixa M - 2σ < RR < M + 2σ, com M e σ
# calculados nos 5 minutos, para o RR original e para o filtrado do item e.
diretorio_item_f = Path("item_f")
diretorio_item_f.mkdir(parents=True, exist_ok=True)
quantidade_desvios = 2
series_item_f = {
    "original": (tempos_rr, valores_rr),
    "filtrado": (tempos_rr_filtrado, rr_filtrado),
}
resumo_selecao, mascaras_selecao = utils_f.resumir_selecao(series_item_f, quantidade_desvios)
resumo_selecao.to_csv(diretorio_item_f / "resumo_selecao_rr.csv", index=False)
selecao_original = mascaras_selecao["original"]
intervalos_rr.assign(SelecionadoFaixa2Desvios=selecao_original).to_csv(
    diretorio_item_f / "intervalos_rr_selecao.csv", index=False
)
utils_f.plotar_selecao(
    series_item_f,
    mascaras_selecao,
    resumo_selecao,
    quantidade_desvios,
    diretorio_item_f / "RR_selecao_2_desvios.png",
)
print(
    "Item f concluído: "
    f"{int(selecao_original.sum())} de {len(selecao_original)} intervalos RR originais selecionados."
)

# Item g: espectro de frequências do RR original e do selecionado no item f,
# comparados também com a série NN (só os intervalos ectópicos removidos).
diretorio_item_g = Path("item_g")
diretorio_item_g.mkdir(parents=True, exist_ok=True)
frequencia_tacograma = 4.0  # Hz
duracao_pedaco_welch = 128  # s; ~2 min é o mínimo prático para a faixa LF
duracao_pedaco_demonstracao = 64  # s; só para a demonstração com ruído branco
ordem_ar = 24  # menor AIC entre as ordens testadas
ordens_testadas_ar = [8, 12, 16, 20, 24, 32, 48, 64]

ectopicos = utils_g.identificar_ectopicos(valores_rr)
series_item_g = {
    "original": (tempos_rr, valores_rr),
    "selecionado": (tempos_rr[selecao_original], valores_rr[selecao_original]),
    "NN": (tempos_rr[~ectopicos], valores_rr[~ectopicos]),
}
tempos_uniformes, rr_reamostrado = utils_g.reamostrar_series(series_item_g, frequencia_tacograma)
pd.DataFrame({"Tempo_s": tempos_uniformes, **{f"RR_{nome}_ms": valores for nome, valores in rr_reamostrado.items()}}).to_csv(
    diretorio_item_g / "rr_reamostrado_4Hz.csv", index=False
)
utils_g.plotar_reamostragem(
    tempos_uniformes,
    rr_reamostrado,
    series_item_g,
    (tempos_rr[~selecao_original], valores_rr[~selecao_original]),
    diretorio_item_g / "RR_reamostrado_4Hz.png",
)

# Periodograma, Welch e AR das três séries, com as potências por faixa.
espectros_periodograma = {
    nome: utils_g.calcular_periodograma(valores, frequencia_tacograma)
    for nome, valores in rr_reamostrado.items()
}
espectros_welch = {}
for nome, valores in rr_reamostrado.items():
    frequencias, densidade, _ = utils_g.calcular_welch(valores, frequencia_tacograma, duracao_pedaco_welch)
    espectros_welch[nome] = (frequencias, densidade)
frequencias_ar = np.linspace(0, frequencia_tacograma / 2, 2001)
espectros_ar = {}
for nome, valores in rr_reamostrado.items():
    coeficientes_ar, variancia_erro_ar = utils_g.estimar_ar_yule_walker(valores, ordem_ar)
    espectros_ar[nome] = (
        frequencias_ar,
        utils_g.calcular_psd_ar(coeficientes_ar, variancia_erro_ar, frequencia_tacograma, frequencias_ar),
    )
linhas_potencias = []
for metodo, espectros in [
    ("Periodograma", espectros_periodograma),
    (f"Welch {duracao_pedaco_welch} s", espectros_welch),
    (f"AR p={ordem_ar}", espectros_ar),
]:
    for nome, (frequencias, densidade) in espectros.items():
        linhas_potencias.append(
            {
                "Metodo": metodo,
                "Serie": nome,
                **utils_g.calcular_potencias_faixas(frequencias, densidade),
                "VarianciaSinal_ms2": np.var(rr_reamostrado[nome]),
            }
        )
potencias_espectrais = pd.DataFrame(linhas_potencias)
potencias_espectrais.to_csv(diretorio_item_g / "potencias_espectrais.csv", index=False)

# Efeito do tamanho do pedaço do Welch na série NN.
welch_tamanhos_nn = {
    duracao: utils_g.calcular_welch(rr_reamostrado["NN"], frequencia_tacograma, duracao)
    for duracao in (32, 64, 128)
}
linhas_tamanhos = [
    {
        "Metodo": f"Welch {duracao} s",
        "Pedacos": pedacos,
        "ResolucaoFrequencia_Hz": frequencias[1],
        **utils_g.calcular_potencias_faixas(frequencias, densidade),
    }
    for duracao, (frequencias, densidade, pedacos) in welch_tamanhos_nn.items()
]
linhas_tamanhos.append(
    {
        "Metodo": "Periodograma",
        "Pedacos": 1,
        "ResolucaoFrequencia_Hz": espectros_periodograma["NN"][0][1],
        **utils_g.calcular_potencias_faixas(*espectros_periodograma["NN"]),
    }
)
pd.DataFrame(linhas_tamanhos).to_csv(diretorio_item_g / "welch_tamanho_pedaco_nn.csv", index=False)

# Escolha da ordem do AR pelo critério de Akaike.
aic_por_serie = {
    nome: utils_g.calcular_aic(valores, ordens_testadas_ar)
    for nome, valores in rr_reamostrado.items()
}
pd.DataFrame({"Ordem": ordens_testadas_ar, **{f"AIC_{nome}": aic for nome, aic in aic_por_serie.items()}}).to_csv(
    diretorio_item_g / "aic_ordem_ar.csv", index=False
)

utils_g.plotar_espectros(
    espectros_periodograma,
    "Periodograma do RR reamostrado (escala linear)",
    diretorio_item_g / "espectro_periodograma.png",
)
utils_g.plotar_espectros(
    espectros_welch,
    f"Welch: pedaços de {duracao_pedaco_welch} s, janela de Hann, 50% de sobreposição",
    diretorio_item_g / "espectro_welch.png",
    espectros_fundo={"NN": espectros_periodograma["NN"]},
)
utils_g.plotar_espectros(
    espectros_ar,
    f"Espectro AR (Yule-Walker, p = {ordem_ar}); linhas finas: Welch {duracao_pedaco_welch} s",
    diretorio_item_g / "espectro_ar.png",
    espectros_fundo=espectros_welch,
)
demonstracao_ruido = utils_g.plotar_demonstracao_ruido_branco(
    len(tempos_uniformes),
    frequencia_tacograma,
    duracao_pedaco_demonstracao,
    diretorio_item_g / "welch_ruido_branco.png",
)
utils_g.plotar_tamanhos_pedaco(
    espectros_periodograma["NN"],
    welch_tamanhos_nn,
    diretorio_item_g / "welch_tamanho_pedaco_nn.png",
)
utils_g.plotar_ordem_ar(
    rr_reamostrado["NN"],
    frequencia_tacograma,
    [8, 16, ordem_ar, 64],
    espectros_periodograma["NN"],
    ordens_testadas_ar,
    aic_por_serie,
    diretorio_item_g / "ordem_ar_aic.png",
)
print(
    "Item g concluído: "
    f"{int(ectopicos.sum())} intervalos ectópicos identificados; espectros de "
    f"{len(rr_reamostrado)} séries por periodograma, Welch e AR."
)
