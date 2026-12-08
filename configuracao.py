"""Valores padrão e descrições dos parâmetros ajustáveis do processamento."""

import math


PARAMETROS_PADRAO = {
    "arquivo_entrada": "ECG_XYZ.txt(fs=1000Hz)",
    "frequencia_nova": 4000,
    "inicio_grafico": 180,
    "fim_grafico": 190,
    "janela_antes_s": 0.25,
    "janela_depois_s": 0.55,
    "frequencia_pico_inferior": 5,
    "frequencia_pico_superior": 25,
    "intervalo_minimo_picos_s": 0.4,
    "fator_proeminencia": 2,
    "limite_correlacao": 0.9,
    "frequencias_corte_magnitude": [25, 40, 80],
    "inicio_janela_ruido_ms": 250,
    "fim_janela_ruido_ms": 200,
    "quantidade_termos_media_movel": 3,
    "quantidade_desvios": 2,
    "frequencia_tacograma": 4.0,
    "duracao_pedaco_welch": 128,
    "duracao_pedaco_demonstracao": 64,
    "ordem_ar": 24,
    "ordens_testadas_ar": [8, 12, 16, 20, 24, 32, 48, 64],
    "ordens_exemplo_ar": [8, 16, 24, 64],
}

ROTULOS_PARAMETROS = {
    "frequencia_nova": ("Frequência de interpolação (Hz)", "numero"),
    "inicio_grafico": ("Início do gráfico do item a (s)", "numero"),
    "fim_grafico": ("Fim do gráfico do item a (s)", "numero"),
    "janela_antes_s": ("Janela antes do pico R (s)", "numero"),
    "janela_depois_s": ("Janela depois do pico R (s)", "numero"),
    "frequencia_pico_inferior": ("Corte inferior para detectar picos R (Hz)", "numero"),
    "frequencia_pico_superior": ("Corte superior para detectar picos R (Hz)", "numero"),
    "intervalo_minimo_picos_s": ("Intervalo mínimo entre picos R (s)", "numero"),
    "fator_proeminencia": ("Fator de proeminência dos picos R", "numero"),
    "limite_correlacao": ("Correlação mínima dos batimentos", "numero"),
    "frequencias_corte_magnitude": ("Cortes do vetor magnitude (Hz, separados por vírgula)", "lista"),
    "inicio_janela_ruido_ms": ("Início da janela de ruído do complexo médio (ms antes de R)", "numero"),
    "fim_janela_ruido_ms": ("Fim da janela de ruído do complexo médio (ms antes de R)", "numero"),
    "quantidade_termos_media_movel": ("Termos da média móvel RR", "inteiro"),
    "quantidade_desvios": ("Desvios padrão para seleção RR", "numero"),
    "frequencia_tacograma": ("Frequência do tacograma (Hz)", "numero"),
    "duracao_pedaco_welch": ("Duração dos segmentos de Welch (s)", "inteiro"),
    "duracao_pedaco_demonstracao": ("Duração do segmento Welch da demonstração (s)", "inteiro"),
    "ordem_ar": ("Ordem do modelo AR", "inteiro"),
    "ordens_testadas_ar": ("Ordens AR testadas (separadas por vírgula)", "lista_inteiros"),
    "ordens_exemplo_ar": ("Ordens AR mostradas no gráfico (separadas por vírgula)", "lista_inteiros"),
}


def validar_parametros(parametros):
    """Confere a presença e a validade básica dos parâmetros de execução.

    Args:
        parametros: Dicionário com valores padrão e ajustes da interface.

    Returns:
        Uma cópia normalizada do dicionário de parâmetros.

    Raises:
        ValueError: Se um valor não for numérico, se as listas estiverem vazias
            ou se algum limite essencial for inconsistente.
    """
    resultado = PARAMETROS_PADRAO.copy()
    resultado.update(parametros)
    chaves_numero = [chave for chave, (_, tipo) in ROTULOS_PARAMETROS.items() if tipo == "numero"]
    for chave in chaves_numero:
        resultado[chave] = float(resultado[chave])
        if not math.isfinite(resultado[chave]):
            raise ValueError(f"O parâmetro {chave} deve ser um número finito.")
    chaves_inteiro = [chave for chave, (_, tipo) in ROTULOS_PARAMETROS.items() if tipo == "inteiro"]
    for chave in chaves_inteiro:
        resultado[chave] = int(resultado[chave])
    for chave in ("frequencias_corte_magnitude", "ordens_testadas_ar", "ordens_exemplo_ar"):
        valor = resultado[chave]
        if isinstance(valor, str):
            conversor = int if chave == "ordens_testadas_ar" else float
            valor = [conversor(parte.strip()) for parte in valor.split(",") if parte.strip()]
        resultado[chave] = [int(v) if chave in {"ordens_testadas_ar", "ordens_exemplo_ar"} else float(v) for v in valor]
        if not resultado[chave]:
            raise ValueError(f"A lista de {chave} não pode ficar vazia.")
    if any(v <= 0 for v in resultado["ordens_testadas_ar"] + resultado["ordens_exemplo_ar"]):
        raise ValueError("As ordens AR devem ser positivas.")
    if resultado["frequencia_nova"] <= 0:
        raise ValueError("A frequência de interpolação deve ser positiva.")
    if resultado["inicio_grafico"] >= resultado["fim_grafico"]:
        raise ValueError("O início do gráfico deve ser menor que o fim.")
    if resultado["janela_antes_s"] <= 0 or resultado["janela_depois_s"] <= 0:
        raise ValueError("As janelas de batimento devem ser positivas.")
    if not 0 <= resultado["limite_correlacao"] <= 1:
        raise ValueError("A correlação mínima deve estar entre 0 e 1.")
    return resultado
