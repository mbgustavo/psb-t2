# Trabalho de Processamento Digital de Sinais

Este repositório contém o trabalho cujos enunciados estão no arquivo **`PDS_Homework202xB.pdf`**. O arquivo **`ECG_XYZ.txt(fs=1000Hz)`** é o dado de entrada utilizado para o processamento do sinal de ECG.

## Organização do projeto

- `main.py`: código principal do trabalho. Ao ser executado, carrega os dados e chama as funções correspondentes a cada item.
- `item_<X>/`: pastas destinadas às funções específicas e aos arquivos gerados para o item `X`.
- `requirements.txt`: dependências Python do projeto.
- `PDS_Homework202xB.pdf`: enunciados do trabalho.
- `ECG_XYZ.txt(fs=1000Hz)`: dados originais do sinal de ECG.
- `RELATORIO.md`: Relatório do que foi feito no trabalho.
- `IMPLEMENTACAO.md`: funções de bibliotecas utilizadas e descrição das funções implementadas em cada item.

À medida que novos itens forem implementados, suas funções e arquivos de resultado devem ficar em pastas próprias, seguindo o padrão `item_X/`.

## Interface gráfica

Execute `python interface.py` para abrir a interface local no navegador. Ela permite selecionar um arquivo ECG tabulado (`.txt` ou `.csv`), executar os itens a–g, acompanhar a execução, visualizar gráficos SVG e tabelas HTML paginadas na página, consultar o enunciado de cada item e ajustar os parâmetros do processamento. Nos gráficos, amplie primeiro pelos botões ou pela roda do mouse e então arraste para mover. O arraste fica limitado às bordas do gráfico, e “Ajustar à tela” restaura a visualização inicial. Os controles são preenchidos com os valores padrão usados pelo projeto; os arquivos enviados pela interface ficam na pasta local ignorada pelo Git. Os gráficos continuam salvos em PNG nas pastas dos itens; cópias SVG vetoriais são temporárias e ficam fora do repositório. O arquivo de entrada deve conter as colunas `SamplingInterval`, `ChXGain5000`, `ChYGain5000` e `ChZGain5000`, separadas por tabulação. Também é possível executar `python main.py` pela linha de comando com os valores padrão.

## Configuração e execução

Crie e ative um ambiente virtual, instale as dependências e execute o código principal:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python interface.py
```

Para executar sem a interface gráfica, use `python main.py`. Encerre o servidor local da interface com `Ctrl+C` no terminal.

Os arquivos de saída são gravados na pasta do item correspondente.
