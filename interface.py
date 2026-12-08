"""Interface web local para executar e consultar o trabalho de ECG."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import base64
import csv
import itertools
from pathlib import Path
import json
import struct
import subprocess
import sys
import tempfile
import threading
import urllib.parse
import webbrowser

from configuracao import PARAMETROS_PADRAO, ROTULOS_PARAMETROS, validar_parametros
from graficos import caminho_svg


RAIZ = Path(__file__).resolve().parent
PASTA_ENTRADAS = RAIZ / "entradas_interface"
RESULTADOS = {
    "Item a — Interpolação": ["item_a/ECG_03-00_a_03-10.png", "item_a/ECG_XYZ_4000Hz.csv"],
    "Item b — Complexo PQRST": ["item_b/complexo_pqrst_promediado.png", "item_b/vetores_magnitude_passa_alta.png", "item_b/resumo_item_b.csv"],
    "Item c — Intervalos RR": ["item_c/RR_x_Tempo.png", "item_c/intervalos_rr.csv"],
    "Item d — QT e QTc": ["item_d/QT_e_QTc_por_batimento.png", "item_d/etapas_deteccao_qrs.png", "item_d/etapas_fim_onda_t.png", "item_d/resumo_intervalos_qt.csv"],
    "Item e — Estatísticas RR": ["item_e/RR_original_e_filtrado.png", "item_e/estatisticas_rr.csv"],
    "Item f — Seleção RR": ["item_f/RR_selecao_2_desvios.png", "item_f/resumo_selecao_rr.csv"],
    "Item g — Espectros RR": ["item_g/espectro_periodograma.png", "item_g/espectro_welch.png", "item_g/espectro_ar.png", "item_g/ordem_ar_aic.png", "item_g/potencias_espectrais.csv"],
}
ENUNCIADOS = {
    "Item a — Interpolação": "Interpole o sinal original para 4000 amostras/s. Faça o gráfico dos sinais original e interpolado entre 3:00 e 3:10, marcando as amostras.",
    "Item b — Complexo PQRST": "Desenvolva um algoritmo para detectar cada batimento, enquadrar, alinhar e promediar o complexo PQRST; apresente o sinal promediado, o número de complexos incluídos, o número de rejeitados, a estimativa do ruído residual e calcule o vetor magnitude com passa-altas em 25, 40 e 80 Hz.",
    "Item c — Intervalos RR": "Determine, em milissegundos, todos os intervalos RR consecutivos do registro e faça o gráfico RR × tempo.",
    "Item d — QT e QTc": "Desenvolva um algoritmo, usando conteúdo teórico estudado na disciplina, para detectar todos os intervalos QT nos três canais do ECG. Calcule o QT corrigido (QTc) usando métodos disponíveis na literatura e compare com a correção de Bazett. Determine também a duração do QRS, QT e QTc para o sinal promediado.",
    "Item e — Estatísticas RR": "Calcule média, desvio-padrão, variância e RMS dos sinais RR original e filtrado por uma média móvel (MA) de 3 termos, para os 5 minutos e para janelas de 1 minuto, considerando os atrasos da filtragem.",
    "Item f — Seleção RR": "Selecione os intervalos RR que satisfaçam MRR − 2σ < RR < MRR + 2σ.",
    "Item g — Espectros RR": "Calcule o espectro de frequências (por exemplo, FFT ou AR) da série RR original e da série selecionada no item f, e compare os resultados.",
}
ESTADO = {"executando": False, "status": "Pronto", "log": []}
TRAVA_ESTADO = threading.Lock()

PAGINA = r'''<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Análise de ECG</title><style>
:root{--ink:#182b3a;--muted:#637786;--line:#d8e2e8;--blue:#176b87;--pale:#eef5f7}
*{box-sizing:border-box}body{margin:0;background:#f4f7f8;color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
header{background:var(--ink);color:white;padding:26px max(24px,calc((100% - 1120px)/2))}.cabecalho{display:flex;align-items:center;justify-content:space-between;gap:32px}.identificacao p,.trabalho-info p{margin:3px 0;color:#c6d5dc}.identificacao .instituicao{font-weight:750;letter-spacing:.035em;color:white}.identificacao .programa{font-weight:650;color:white}.trabalho-info{text-align:right;flex:0 0 auto}.trabalho-info .trabalho{font-size:20px;font-weight:750;color:white}.trabalho-info .autores{margin-top:8px;line-height:1.5}@media(max-width:700px){.cabecalho{align-items:flex-start;flex-direction:column;gap:14px}.trabalho-info{text-align:left}}
main{max-width:1120px;margin:24px auto;padding:0 20px}.toolbar{display:flex;align-items:center;gap:14px;margin-bottom:18px}
button{border:0;border-radius:8px;background:var(--blue);color:white;padding:11px 17px;font-weight:650;cursor:pointer}button:disabled{opacity:.55;cursor:wait}#status{color:var(--muted)}
.layout{display:grid;grid-template-columns:235px minmax(0,1fr);gap:18px}.items,.panel{background:white;border:1px solid var(--line);border-radius:12px;padding:15px}.panel{min-width:0}.items h2,.panel h2{margin:0 0 12px;font-size:17px}
.item{display:block;width:100%;text-align:left;background:transparent;color:var(--ink);padding:10px;border-radius:7px;font-weight:550}.item.active,.item:hover{background:var(--pale);color:var(--blue)}
.files{display:grid;gap:8px}.file{border:1px solid var(--line);border-radius:8px;padding:10px 12px;display:flex;align-items:center;justify-content:space-between;gap:12px}.file button{padding:7px 11px;white-space:nowrap}.viewer{margin-top:16px;min-height:120px;background:#f8fafb;border-radius:8px;padding:12px;overflow:auto}.viewer pre{white-space:pre-wrap;overflow-wrap:anywhere;font:13px/1.5 ui-monospace,monospace}.grafico-controles{display:flex;align-items:center;gap:8px;margin-bottom:6px}.grafico-controles button{padding:6px 11px}.zoom-valor{color:var(--muted);font-size:13px;min-width:48px;text-align:center}.grafico-dica{color:var(--muted);font-size:12px;margin:0 0 8px}.grafico-area{display:flex;align-items:center;justify-content:center;width:100%;overflow:hidden;background:white;border:1px solid var(--line);border-radius:6px;cursor:default;touch-action:none;user-select:none}.grafico-area.ampliado{cursor:grab}.grafico-area.arrastando{cursor:grabbing}.grafico-area img{display:block;width:auto;height:auto;max-width:100%;max-height:min(70vh,760px);transform-origin:center center;user-select:none;-webkit-user-drag:none;pointer-events:none}
.enunciado{border-left:3px solid var(--blue);background:var(--pale);padding:10px 13px;margin-bottom:12px;color:#304957}.viewer table{border-collapse:collapse;width:100%;min-width:max-content;font-size:13px;background:white}.viewer th,.viewer td{border:1px solid var(--line);padding:7px 9px;text-align:left;white-space:nowrap}.viewer th{background:var(--pale);position:sticky;top:0}.tabela-scroll{width:100%;max-width:100%;overflow-x:auto;overflow-y:auto;max-height:70vh}
.config{margin-bottom:18px}.upload{display:inline-flex;align-items:center;gap:12px;border:1px dashed var(--blue);background:var(--pale);padding:10px 13px;border-radius:8px}.upload input{max-width:250px}#arquivoAtual{margin-left:12px;color:var(--muted)}.hint{font-size:13px;color:var(--muted);margin:8px 0 14px}.config details{border-top:1px solid var(--line);padding-top:12px}.config summary{cursor:pointer;font-weight:650}.fields{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px;margin-top:14px}.field{display:grid;gap:4px;color:var(--muted);font-size:13px}.field input{padding:8px;border:1px solid var(--line);border-radius:6px;font:inherit;color:var(--ink)}
.log{margin-top:18px}.log pre{margin:0;max-height:190px;overflow:auto;background:#101d27;color:#d2e5eb;padding:14px;border-radius:8px;font:12px/1.55 ui-monospace,monospace;white-space:pre-wrap}
@media(max-width:700px){.layout{grid-template-columns:1fr}.items nav{display:grid;grid-template-columns:1fr 1fr}.toolbar{align-items:flex-start;flex-direction:column}}
</style></head><body><header><div class="cabecalho"><div class="identificacao"><p class="instituicao">UNIVERSIDADE FEDERAL DE SANTA CATARINA</p><p class="programa">PROGRAMA DE PÓS-GRADUAÇÃO EM ENGENHARIA ELÉTRICA</p><p>Instituto de Engenharia Biomédica</p><p>EEL510291 - Processamento de Sinais Biomédicos</p><p>4º Bimestre Letivo de 2026</p><p>Prof. Jefferson Luiz Brum Marques</p></div><div class="trabalho-info"><p class="trabalho">Trabalho 2 · Análise de ECG</p><p class="autores">Gustavo Henrique de Mattos Bottega<br>Rodrigo Naufel Schettino<br>Thaine Martini</p></div></div></header>
<main><div class="toolbar"><button id="run" onclick="executar()">Executar análise completa</button><span id="status">Pronto</span></div>
<section class="panel config"><h2>Arquivo de entrada e parâmetros</h2><label class="upload">Selecionar ECG (.txt ou .csv)<input id="entrada" type="file" accept=".txt,.csv,text/plain,text/csv" onchange="enviarArquivo()"></label><span id="arquivoAtual">Arquivo padrão do projeto</span><p class="hint">Esperadas as colunas SamplingInterval e ChXGain5000, ChYGain5000, ChZGain5000, separadas por tabulação.</p><details><summary>Ajustar parâmetros (valores padrão carregados)</summary><div id="campos" class="fields"></div></details></section>
<div class="layout"><section class="items"><h2>Etapas</h2><nav id="abas"></nav></section><section class="panel"><h2 id="titulo">Resultados</h2><p id="enunciado" class="enunciado"></p><div id="arquivos" class="files"></div><div id="visualizador" class="viewer">Selecione um resultado para visualizar.</div></section></div>
<section class="log"><h2>Saída do processamento</h2><pre id="log">Aguardando execução.</pre></section></main>
<script>
let dados={},selecionado='',arquivoEntrada='',paginaTabela=0,estavaExecutando=false,zoomGrafico=1,deslocamentoX=0,deslocamentoY=0,urlGrafico='';
async function carregarConfiguracao(){const r=await fetch('/api/configuracao');const d=await r.json();const area=document.getElementById('campos');area.replaceChildren();Object.entries(d.rotulos).forEach(([chave,meta])=>{const [rotulo,tipo]=meta;const label=document.createElement('label');label.className='field';label.textContent=rotulo;const input=document.createElement('input');input.dataset.chave=chave;input.dataset.tipo=tipo;input.value=Array.isArray(d.valores[chave])?d.valores[chave].join(', '):d.valores[chave];input.type=tipo==='inteiro'||tipo==='numero'?'number':'text';if(tipo==='numero')input.step='any';if(tipo==='inteiro')input.step='1';label.appendChild(input);area.appendChild(label)});}
async function carregar(){const r=await fetch('/api/resultados');dados=await r.json();if(!selecionado||!dados[selecionado])selecionado=Object.keys(dados)[0];desenhar();}
function desenhar(){const abas=document.getElementById('abas');abas.replaceChildren();Object.keys(dados).forEach(nome=>{const b=document.createElement('button');b.className='item'+(nome===selecionado?' active':'');b.textContent=nome;b.onclick=()=>{selecionado=nome;desenhar()};abas.appendChild(b)});document.getElementById('titulo').textContent=selecionado;document.getElementById('enunciado').textContent=(window.enunciados||{})[selecionado]||'';const visualizador=document.getElementById('visualizador');if(urlGrafico){URL.revokeObjectURL(urlGrafico);urlGrafico=''}zoomGrafico=1;deslocamentoX=0;deslocamentoY=0;visualizador.textContent='Selecione um resultado desta etapa para visualizar.';const area=document.getElementById('arquivos');area.replaceChildren();(dados[selecionado]||[]).forEach(arq=>{const linha=document.createElement('div');linha.className='file';const nome=document.createElement('span');nome.textContent=arq.split('/').pop().replace(/\.png$/i,'.svg');const botao=document.createElement('button');botao.textContent=arq.endsWith('.png')?'Visualizar gráfico':'Ver tabela';botao.onclick=()=>abrir(arq);linha.append(nome,botao);area.appendChild(linha)});}
function atualizarTransformacao(){const area=document.querySelector('.grafico-area');const img=area?.querySelector('img');if(area&&img){const limiteX=Math.max(0,(img.clientWidth*(zoomGrafico-1))/2);const limiteY=Math.max(0,(img.clientHeight*(zoomGrafico-1))/2);deslocamentoX=Math.max(-limiteX,Math.min(limiteX,deslocamentoX));deslocamentoY=Math.max(-limiteY,Math.min(limiteY,deslocamentoY));img.style.transform=`translate(${deslocamentoX}px,${deslocamentoY}px) scale(${zoomGrafico})`;area.classList.toggle('ampliado',zoomGrafico>1)}const valor=document.getElementById('zoomValor');if(valor)valor.textContent=`${Math.round(zoomGrafico*100)}%`}
function alterarZoom(fator){zoomGrafico=Math.max(1,Math.min(5,zoomGrafico*fator));atualizarTransformacao()}
function ajustarGrafico(){zoomGrafico=1;deslocamentoX=0;deslocamentoY=0;atualizarTransformacao()}
function iniciarArrasteGrafico(evento){if(evento.button!==0||zoomGrafico<=1)return;evento.preventDefault();const area=evento.currentTarget;area.classList.add('arrastando');area.setPointerCapture(evento.pointerId);area.dataset.pointer=evento.pointerId;area.dataset.x=evento.clientX;area.dataset.y=evento.clientY}
function moverGrafico(evento){const area=evento.currentTarget;if(area.dataset.pointer!==String(evento.pointerId)||!area.hasPointerCapture(evento.pointerId))return;evento.preventDefault();deslocamentoX+=evento.clientX-Number(area.dataset.x);deslocamentoY+=evento.clientY-Number(area.dataset.y);area.dataset.x=evento.clientX;area.dataset.y=evento.clientY;atualizarTransformacao()}
function finalizarArrasteGrafico(evento){const area=evento.currentTarget;if(area.hasPointerCapture(evento.pointerId)){area.releasePointerCapture(evento.pointerId);area.classList.remove('arrastando')}}
async function abrir(arq,pagina=0){const v=document.getElementById('visualizador');v.textContent='Carregando…';try{const grafico=arq.endsWith('.png');const rota=grafico?'/api/grafico?caminho=':'/api/tabela?caminho=';const r=await fetch(rota+encodeURIComponent(arq)+(grafico?'':'&pagina='+pagina));if(!r.ok){v.textContent='Resultado ainda não disponível. Execute a análise para gerá-lo.';return}if(grafico){if(urlGrafico)URL.revokeObjectURL(urlGrafico);zoomGrafico=1;deslocamentoX=0;deslocamentoY=0;const controles=document.createElement('div');controles.className='grafico-controles';const diminuir=document.createElement('button');diminuir.textContent='−';diminuir.title='Reduzir zoom';diminuir.onclick=()=>alterarZoom(.8);const aumentar=document.createElement('button');aumentar.textContent='+';aumentar.title='Ampliar zoom';aumentar.onclick=()=>alterarZoom(1.25);const ajustar=document.createElement('button');ajustar.textContent='Ajustar à tela';ajustar.onclick=ajustarGrafico;const valor=document.createElement('span');valor.id='zoomValor';valor.className='zoom-valor';valor.textContent='100%';controles.append(diminuir,aumentar,ajustar,valor);const dica=document.createElement('p');dica.className='grafico-dica';dica.textContent='Amplie o gráfico e arraste para navegar pelos detalhes.';const area=document.createElement('div');area.className='grafico-area';area.onpointerdown=iniciarArrasteGrafico;area.onpointermove=moverGrafico;area.onpointerup=finalizarArrasteGrafico;area.onpointercancel=finalizarArrasteGrafico;area.onwheel=evento=>{evento.preventDefault();alterarZoom(evento.deltaY<0?1.12:.89)};const img=document.createElement('img');img.alt=arq.split('/').pop();img.onload=atualizarTransformacao;urlGrafico=URL.createObjectURL(await r.blob());img.src=urlGrafico;area.appendChild(img);v.replaceChildren(controles,dica,area)}else{const dadosTabela=await r.json();const rolagem=document.createElement('div');rolagem.className='tabela-scroll';const tabela=document.createElement('table');const cabecalho=document.createElement('thead');const linhaCabecalho=document.createElement('tr');dadosTabela.colunas.forEach(coluna=>{const th=document.createElement('th');th.textContent=coluna;linhaCabecalho.appendChild(th)});cabecalho.appendChild(linhaCabecalho);const corpo=document.createElement('tbody');dadosTabela.linhas.forEach(linha=>{const tr=document.createElement('tr');linha.forEach(valor=>{const td=document.createElement('td');td.textContent=valor;tr.appendChild(td)});corpo.appendChild(tr)});tabela.append(cabecalho,corpo);rolagem.appendChild(tabela);const controles=document.createElement('div');controles.style='display:flex;align-items:center;justify-content:space-between;padding:8px 0';const anterior=document.createElement('button');anterior.textContent='Anterior';anterior.disabled=pagina===0;anterior.onclick=()=>abrir(arq,pagina-1);const resumo=document.createElement('span');resumo.textContent=`Linhas ${dadosTabela.inicio+1}–${Math.min(dadosTabela.inicio+dadosTabela.linhas.length,dadosTabela.total)} de ${dadosTabela.total}`;const proxima=document.createElement('button');proxima.textContent='Próxima';proxima.disabled=dadosTabela.inicio+dadosTabela.linhas.length>=dadosTabela.total;proxima.onclick=()=>abrir(arq,pagina+1);controles.append(anterior,resumo,proxima);v.replaceChildren(rolagem,controles)}}catch(e){v.textContent='Não foi possível carregar o resultado.'}}
async function enviarArquivo(){const f=document.getElementById('entrada').files[0];if(!f)return;const r=await fetch('/api/entrada',{method:'POST',headers:{'X-Nome-Arquivo':encodeURIComponent(f.name)},body:f});const d=await r.json();if(!r.ok){alert(d.erro);return}arquivoEntrada=d.caminho;document.getElementById('arquivoAtual').textContent='Selecionado: '+f.name}
function obterParametros(){const p={};document.querySelectorAll('#campos input').forEach(i=>{if(i.dataset.tipo==='lista'||i.dataset.tipo==='lista_inteiros')p[i.dataset.chave]=i.value.split(',').map(v=>v.trim()).filter(Boolean).map(Number);else p[i.dataset.chave]=Number(i.value)});p.arquivo_entrada=arquivoEntrada||'ECG_XYZ.txt(fs=1000Hz)';return p}
async function executar(){const b=document.getElementById('run');b.disabled=true;try{const r=await fetch('/api/executar',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(obterParametros())});const d=await r.json();if(!r.ok)alert(d.erro)}finally{atualizarEstado()}}
async function atualizarEstado(){try{const r=await fetch('/api/estado');const d=await r.json();document.getElementById('status').textContent=d.status;document.getElementById('log').textContent=d.log.join('\n')||'Aguardando execução.';document.getElementById('run').disabled=d.executando;if(d.executando){estavaExecutando=true}else if(estavaExecutando){estavaExecutando=false;await carregar()}}catch(e){document.getElementById('status').textContent='Servidor desconectado'}}
window.enunciados=__ENUNCIADOS__;
async function iniciarInterface(){await Promise.all([carregarConfiguracao(),carregar(),atualizarEstado()]);const consulta=new URLSearchParams(location.search);const captura=consulta.get('captura');if(captura){document.querySelector('details').open=true;const ajustes=JSON.parse(consulta.get('ajustes')||'{}');Object.entries(ajustes).forEach(([chave,valor])=>{const campo=document.querySelector(`#campos input[data-chave=\"${chave}\"]`);if(campo)campo.value=Array.isArray(valor)?valor.join(', '):valor});const etapa=consulta.get('etapa');if(etapa&&dados[etapa]){selecionado=etapa;desenhar()}const arquivo=consulta.get('arquivo');if(arquivo)await abrir(arquivo)}}
iniciarInterface();setInterval(atualizarEstado,900);
</script></body></html>'''


def executar_analise(caminho_configuracao):
    """Executa main.py com parâmetros enviados pela interface e captura a saída."""
    with TRAVA_ESTADO:
        ESTADO.update(executando=True, status="Processando…", log=["Iniciando análise com os parâmetros escolhidos…"])
    codigo = 1
    try:
        processo = subprocess.Popen(
            [sys.executable, "-u", "main.py", str(caminho_configuracao)], cwd=RAIZ,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, encoding="utf-8", errors="replace",
        )
        for linha in processo.stdout:
            with TRAVA_ESTADO:
                ESTADO["log"].append(linha.rstrip())
                ESTADO["log"] = ESTADO["log"][-300:]
        codigo = processo.wait()
    except OSError as erro:
        with TRAVA_ESTADO:
            ESTADO["log"].append(str(erro))
    finally:
        Path(caminho_configuracao).unlink(missing_ok=True)
    with TRAVA_ESTADO:
        ESTADO["executando"] = False
        ESTADO["status"] = "Concluído" if codigo == 0 else f"Falha (código {codigo})"
        ESTADO["log"].append("Processamento concluído." if codigo == 0 else "O processamento terminou com erro.")


class ServidorInterface(ThreadingHTTPServer):
    """Servidor HTTP local que fornece a página e os resultados do projeto."""

    daemon_threads = True
    allow_reuse_address = True


class Manipulador(BaseHTTPRequestHandler):
    """Atende as rotas da interface e restringe arquivos às áreas do projeto."""

    def responder(self, codigo, conteudo, tipo):
        """Envia resposta HTTP com tipo de conteúdo e tamanho definidos."""
        dados = conteudo.encode("utf-8") if isinstance(conteudo, str) else conteudo
        self.send_response(codigo)
        self.send_header("Content-Type", tipo)
        self.send_header("Content-Length", str(len(dados)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        """Entrega a interface, os parâmetros, o estado e os resultados permitidos."""
        rota = urllib.parse.urlparse(self.path)
        if rota.path == "/":
            pagina = PAGINA.replace("__ENUNCIADOS__", json.dumps(ENUNCIADOS, ensure_ascii=False))
            self.responder(200, pagina, "text/html; charset=utf-8")
        elif rota.path == "/api/configuracao":
            conteudo = {"valores": PARAMETROS_PADRAO, "rotulos": ROTULOS_PARAMETROS}
            self.responder(200, json.dumps(conteudo, ensure_ascii=False), "application/json; charset=utf-8")
        elif rota.path == "/api/resultados":
            self.responder(200, json.dumps(RESULTADOS, ensure_ascii=False), "application/json; charset=utf-8")
        elif rota.path == "/api/estado":
            with TRAVA_ESTADO:
                estado = json.dumps(ESTADO, ensure_ascii=False)
            self.responder(200, estado, "application/json; charset=utf-8")
        elif rota.path == "/api/tabela":
            caminho = urllib.parse.parse_qs(rota.query).get("caminho", [""])[0]
            permitidos = {item for lista in RESULTADOS.values() for item in lista if item.endswith(".csv")}
            if caminho not in permitidos:
                self.responder(404, "Tabela não permitida", "text/plain; charset=utf-8")
                return
            arquivo = RAIZ / caminho
            if not arquivo.is_file():
                self.responder(404, "Resultado ainda não disponível", "text/plain; charset=utf-8")
                return
            pagina_tabela = max(0, int(urllib.parse.parse_qs(rota.query).get("pagina", ["0"])[0]))
            tamanho_pagina = 100
            with arquivo.open("r", encoding="utf-8-sig", newline="") as tabela:
                total = max(0, sum(1 for _ in tabela) - 1)
            with arquivo.open("r", encoding="utf-8-sig", newline="") as tabela:
                leitor = csv.reader(tabela)
                colunas = next(leitor, [])
                linhas = list(itertools.islice(
                    leitor,
                    pagina_tabela * tamanho_pagina,
                    (pagina_tabela + 1) * tamanho_pagina,
                ))
            resposta = {"colunas": colunas, "linhas": linhas, "total": total, "inicio": pagina_tabela * tamanho_pagina}
            self.responder(200, json.dumps(resposta, ensure_ascii=False), "application/json; charset=utf-8")
        elif rota.path == "/api/grafico":
            caminho = urllib.parse.parse_qs(rota.query).get("caminho", [""])[0]
            permitidos = {item for lista in RESULTADOS.values() for item in lista if item.endswith(".png")}
            if caminho not in permitidos:
                self.responder(404, "Gráfico não permitido", "text/plain; charset=utf-8")
                return
            arquivo_png = RAIZ / caminho
            if not arquivo_png.is_file():
                self.responder(404, "Gráfico ainda não disponível", "text/plain; charset=utf-8")
                return
            arquivo_svg = caminho_svg(caminho)
            if arquivo_svg.is_file():
                conteudo_svg = arquivo_svg.read_bytes()
            else:
                png = arquivo_png.read_bytes()
                largura, altura = struct.unpack(">II", png[16:24])
                imagem = base64.b64encode(png).decode("ascii")
                conteudo_svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" height="{altura}" viewBox="0 0 {largura} {altura}"><image width="{largura}" height="{altura}" href="data:image/png;base64,{imagem}"/></svg>').encode("utf-8")
            self.responder(200, conteudo_svg, "image/svg+xml; charset=utf-8")
        else:
            self.responder(404, "Não encontrado", "text/plain; charset=utf-8")

    def do_POST(self):
        """Recebe ECGs ou inicia o processamento com parâmetros validados."""
        rota = urllib.parse.urlparse(self.path).path
        tamanho = int(self.headers.get("Content-Length", "0"))
        if rota == "/api/entrada":
            nome = Path(urllib.parse.unquote(self.headers.get("X-Nome-Arquivo", "ecg.txt"))).name
            if Path(nome).suffix.lower() not in {".txt", ".csv"} or tamanho > 100_000_000:
                self.responder(400, json.dumps({"erro": "Envie um arquivo .txt ou .csv de até 100 MB."}), "application/json; charset=utf-8")
                return
            PASTA_ENTRADAS.mkdir(exist_ok=True)
            destino = PASTA_ENTRADAS / ("sinal" + Path(nome).suffix.lower())
            destino.write_bytes(self.rfile.read(tamanho))
            caminho = str(destino.relative_to(RAIZ))
            self.responder(200, json.dumps({"caminho": caminho}), "application/json; charset=utf-8")
            return
        if rota != "/api/executar":
            self.responder(404, "Não encontrado", "text/plain; charset=utf-8")
            return
        try:
            recebido = json.loads(self.rfile.read(tamanho).decode("utf-8"))
            parametros = validar_parametros(recebido)
        except (ValueError, TypeError, KeyError, json.JSONDecodeError) as erro:
            self.responder(400, json.dumps({"erro": f"Parâmetros inválidos: {erro}"}, ensure_ascii=False), "application/json; charset=utf-8")
            return
        arquivo_entrada = Path(parametros["arquivo_entrada"])
        if not arquivo_entrada.is_absolute():
            arquivo_entrada = RAIZ / arquivo_entrada
        arquivo_entrada = arquivo_entrada.resolve()
        if not arquivo_entrada.is_file() or not arquivo_entrada.is_relative_to(RAIZ.resolve()):
            self.responder(400, json.dumps({"erro": "Selecione um arquivo de entrada existente no projeto."}), "application/json; charset=utf-8")
            return
        parametros["arquivo_entrada"] = str(arquivo_entrada)
        with TRAVA_ESTADO:
            if ESTADO["executando"]:
                self.responder(409, json.dumps({"erro": "A análise já está em andamento."}), "application/json; charset=utf-8")
                return
            ESTADO["executando"] = True
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", encoding="utf-8", delete=False) as config:
            json.dump(parametros, config, ensure_ascii=False)
            caminho_configuracao = config.name
        threading.Thread(target=executar_analise, args=(caminho_configuracao,), daemon=True).start()
        self.responder(202, '{"status":"iniciado"}', "application/json; charset=utf-8")

    def log_message(self, formato, *argumentos):
        """Evita imprimir no terminal cada solicitação normal do navegador."""


def iniciar_interface():
    """Inicia o servidor na máquina local e abre a página no navegador."""
    servidor = ServidorInterface(("127.0.0.1", 0), Manipulador)
    endereco = f"http://127.0.0.1:{servidor.server_address[1]}"
    print(f"Interface disponível em {endereco} (Ctrl+C para encerrar)")
    webbrowser.open(endereco)
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        print("\nInterface encerrada.")
    finally:
        servidor.server_close()


if __name__ == "__main__":
    iniciar_interface()
