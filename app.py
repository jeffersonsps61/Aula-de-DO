import io
import json
import os
import random
import time
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Game Show: Doenças Ocupacionais",
    page_icon="🩺",
    layout="centered"
)

# ============================================================
# CONFIGURAÇÃO
# ============================================================
TEMPO_LIMITE = 180  # 3 minutos (180 segundos) por caso clínico
ARQUIVO_RANKING = "ranking.json"
ARQUIVO_GRUPOS_ATIVOS = "grupos_ativos.json"

# ============================================================
# CASOS CLÍNICOS CONTEXTUALIZADOS (10 casos)
# ============================================================
CASOS = [
    {
        "id": 1,
        "caso": """**Caso 1 – A poeira no fim da galeria**
        João, 54 anos, trabalhou por 28 anos em minas subterrâneas, onde o ar costuma ficar bem carregado de poeira de pedra e nem sempre usou máscara de proteção em todas as etapas. Ele também fumou por muitos anos. Nos últimos 6 meses, vem perdendo peso sem fazer regime, suando à noite, tossindo com catarro e sentindo falta de ar até para caminhar em ritmo normal ou subir pequenos aclives. O médico pediu exames de pulmão: a radiografia mostra manchas espalhadas que se juntam em áreas maiores na parte de cima do pulmão, o teste de sopro (espirometria) indica dificuldade para expandir bem o pulmão e o exame de catarro para tuberculose deu negativo. A dúvida da equipe é saber o que explica esse problema pulmonar ligado à poeira da mina.
        
        **Classificação da relação trabalho-doença (para a silicose):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A silicose só acontece quando há inalação de poeira de sílica — sem essa exposição, a doença não existe. O cigarro pode piorar o fôlego no geral e a perda de peso pede atenção para outras doenças associadas, mas o quadro específico da silicose depende diretamente da exposição na mina."
    },
    {
        "id": 2,
        "caso": """**Caso 2 – O ritmo das máquinas e as mãos dormentes**
        Maria, 36 anos, trabalha há 12 anos na costura. Há cerca de 8 meses, começou a sentir formigamento e dormência nas mãos principalmente à noite, além de dor nos punhos e cotovelos e rigidez nas articulações logo ao acordar, que costuma passar em cerca de meia hora. Nos últimos meses, a empresa apertou as metas de produção e diminuiu o tempo das pausas. Exames de sangue mostraram um marcador de artrite levemente alterado, mas outro exame mais específico deu negativo, e um exame dos nervos apontou aperto no punho (síndrome do túnel do carpo) dos dois lados. O grupo precisa avaliar qual o papel do trabalho nesse quadro.
        
        **Classificação da relação trabalho-doença (para a LER/DORT):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "Existe um sinal leve de possível tendência articular a ser acompanhada, mas o movimento repetitivo e o ritmo mais acelerado das metas contribuíram de forma importante para o surgimento e a piora dos sintomas nas mãos e braços."
    },
    {
        "id": 3,
        "caso": """**Caso 3 – A meta impossível e o esgotamento**
        Carlos, 42 anos, trabalha há 11 anos em banco. Teve um quadro forte de depressão há 10 anos, fez tratamento e passou vários anos bem, levando uma vida estável. No último ano, após mudanças internas, passou a trabalhar até 13 ou 14 horas por dia, lidar com metas muito pesadas e enfrentar conflitos frequentes com a chefia. Hoje sente um cansaço mental extremo, não consegue mais se importar com o trabalho como antes, caiu muito de rendimento e também está triste quase todos os dias, sem vontade de fazer o que gostava e com pensamentos ruins. Como interpretar o papel do trabalho nesse momento?
        
        **Classificação da relação trabalho-doença (para o quadro desencadeado/agravado):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Carlos já tinha um histórico antigo de depressão que estava controlado, mas o ambiente de pressão extrema e jornadas longas funcionou como gatilho/provocador para que o problema voltasse a se manifestar com força agora."
    },
    {
        "id": 4,
        "caso": """**Caso 4 – As luvas do plantão**
        Ana, 44 anos, é técnica de enfermagem na UTI e desde criança tem a pele mais sensível e ressecada, com episódios antigos de alergia de pele. Há 5 meses, em plantões de 12 horas usando luvas o tempo todo, começaram a aparecer vermelhidão, pequenas bolinhas e descamação nas mãos — piora sempre depois das sequências de plantão e melhora quando folga. Um teste de contato na pele mostrou reação apenas ao látex. A dúvida é entender o que o trabalho provocou nesse quadro.
        
        **Classificação da relação trabalho-doença (para a dermatite de contato):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Ana já tinha uma pele sensível desde a infância, mas o contato constante com o látex durante o trabalho provocou/desencadeou a reação alérgica nas mãos, que melhora quando ela se afasta da exposição."
    },
    {
        "id": 5,
        "caso": """**Caso 5 – A oficina barulhenta e a conversa perdida**
        Pedro, 48 anos, trabalha há 20 anos com solda em um galpão barulhento, onde nem sempre usou protetor de ouvido direito. Ele conta que escuta um apito constante no ouvido e tem dificuldade para entender conversas quando há muito barulho em volta ou quando a TV está ligada. O exame de audição mostra perda auditiva dos dois lados de forma parecida, com uma queda mais marcada na faixa de 4 kHz. Considerando a idade dele e a rotina no galpão, como classificar essa perda auditiva ligada ao ruído?
        
        **Classificação da relação trabalho-doença (para a PAIR):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A perda auditiva provocada por barulho intenso no trabalho (PAIR) só ocorre por causa da exposição ao ruído — sem o excesso de som, ela não acontece. Aos 48 anos, o padrão observado aponta para o efeito do barulho da oficina."
    },
    {
        "id": 6,
        "caso": """**Caso 6 – Seis horas de pé na sala de aula**
        Lúcia, 49 anos, é professora há 25 anos e passa cerca de 6 horas por dia em pé dando aula. No fim do dia, sente as pernas pesadas e inchadas, notou a pele escurecida perto do tornozelo e está com uma ferida difícil de fechar na perna direita. Na família, a mãe e a avó também tiveram varizes. O exame de ultrassom das veias mostrou insuficiência venosa crônica avançada. Qual é a relação do trabalho com esse problema nas pernas?
        
        **Classificação da relação trabalho-doença (para a IVC):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "Problemas nas veias das pernas costumam ter influência da família e de vários fatores ao longo da vida, mas ficar tantas horas em pé durante anos de trabalho contribuiu bastante para piorar o quadro."
    },
    {
        "id": 7,
        "caso": """**Caso 7 – O volante, o relógio e a pressão no limite**
        Rafael, 36 anos, dirige por aplicativo fazendo jornadas de até 14 horas e, para bater metas, muitas vezes pula refeições e não faz pausas. Ele já sabia que tinha pressão alta leve e tomava remédio de vez em quando. Depois de 6 meses nesse ritmo pesado, foi parar no pronto-socorro com dor de cabeça forte, visão embaçada, enjoo e pressão em 200/120 mmHg, precisando ficar internado, com alteração nos olhos e piora temporária da função dos rins. Como o trabalho entrou nessa crise?
        
        **Classificação da relação trabalho-doença (para a crise hipertensiva):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Rafael já tinha pressão alta antes, mas o excesso de horas ao volante, a falta de pausas e o estresse do dia a dia funcionaram como um gatilho/provocador para a crise de pressão muito elevada."
    },
    {
        "id": 8,
        "caso": """**Caso 8 – A lavoura pulverizada e o formigamento**
        José, 52 anos, trabalha há 18 anos aplicando agrotóxicos na lavoura, muitas vezes misturando e pulverizando produtos sem equipamento de proteção completo. Ele procurou atendimento por sentir formigamento e fraqueza nas mãos e nos pés, esquecimentos frequentes, dificuldade de concentração e batimentos do coração mais lentos que o normal. Um exame de sangue mostrou queda importante da enzima colinesterase (ligada a esses agrotóxicos), enquanto os exames de açúcar no sangue (glicemia e hemoglobina glicada) vieram normais, afastando diabetes. Como classificar essa intoxicação?
        
        **Classificação da relação trabalho-doença (para a intoxicação):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A intoxicação por organofosforados só ocorre por causa do contato com esses produtos químicos. A queda da enzima no exame e a ausência de diabetes reforçam que o trabalho é a causa necessária desse quadro."
    },
    {
        "id": 9,
        "caso": """**Caso 9 – O peso do material e a dor que desce pela perna**
        Antônio, 45 anos, trabalha há 20 anos na construção civil. Já teve algumas crises leves de dor nas costas ao longo da vida, mas há 1 ano passou a carregar sacos e peças pesadas com frequência. Nos últimos meses, a dor na lombar virou rotina, passou a descer pela perna direita até o pé e veio acompanhada de formigamento e leve perda de força para levantar o pé. A ressonância mostrou hérnia de disco na coluna lombar encostando no nervo. Como analisar a relação com o trabalho?
        
        **Classificação da relação trabalho-doença (para a hérnia de disco):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "A hérnia de disco lombar envolve desgaste natural e outros fatores ao longo do tempo, com histórico prévio de dor nas costas, mas o esforço pesado e frequente no trabalho contribuiu para o agravamento dos sintomas."
    },
    {
        "id": 10,
        "caso": """**Caso 10 – O cheiro forte no corredor hospitalar**
        Fernanda, 38 anos, trabalha na limpeza de um hospital. Na adolescência, teve crises leves e raras de chiado no peito, sem precisar internar. Há 3 meses, passou a usar produtos de limpeza com cloro e amônia em locais fechados, sem proteção respiratória adequada. Desde então, passou a ter falta de ar, aperto no peito e tosse seca que pioram durante o plantão e aliviam quando fica longe daquele setor. O exame de sopro mostra melhora após broncodilatador e o teste específico reage ao produto. Qual é o papel do trabalho nesse caso?
        
        **Classificação da relação trabalho-doença (para a asma ocupacional):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Fernanda já tinha uma leve sensibilidade respiratória desde a adolescência, mas o contato com os produtos de limpeza no trabalho provocou/desencadeou as crises atuais, com melhora quando sai da exposição."
    }
]

# ============================================================
# PERSISTÊNCIA DO RANKING E GRUPOS EM TEMPO REAL
# ============================================================
def _ler_json_lista(caminho):
    if os.path.exists(caminho):
        try:
            with open(caminho, "r", encoding="utf-8") as f:
                dados = json.load(f)
                return dados if isinstance(dados, list) else []
        except Exception:
            return []
    return []

def _salvar_json_lista(caminho, dados):
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

def carregar_ranking():
    return _ler_json_lista(ARQUIVO_RANKING)

def salvar_ranking(ranking):
    _salvar_json_lista(ARQUIVO_RANKING, ranking)

def formatar_integrantes(integrantes):
    return ", ".join([linha.strip() for linha in integrantes.splitlines() if linha.strip()])

def registrar_ou_atualizar_grupo_ativo(sessao_id, nome_grupo, integrantes, status, caso_atual, total_casos, acertos, pontos):
    ativos = _ler_json_lista(ARQUIVO_GRUPOS_ATIVOS)
    agora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
    integrantes_limpos = formatar_integrantes(integrantes)

    registro = {
        "sessao_id": sessao_id,
        "grupo": nome_grupo,
        "integrantes": integrantes_limpos,
        "status": status,
        "caso_atual": f"{min(caso_atual, total_casos)}/{total_casos}",
        "acertos": f"{acertos}/{total_casos}",
        "pontos": pontos,
        "atualizado_em": agora
    }

    encontrado = False
    for i, item in enumerate(ativos):
        if item.get("sessao_id") == sessao_id:
            ativos[i] = registro
            encontrado = True
            break

    if not encontrado:
        ativos.append(registro)

    _salvar_json_lista(ARQUIVO_GRUPOS_ATIVOS, ativos)
    return ativos

def adicionar_ao_ranking(nome_grupo, integrantes, acertos, pontos, historico):
    ranking = carregar_ranking()
    integrantes_limpos = formatar_integrantes(integrantes)
    ranking.append({
        "grupo": nome_grupo,
        "integrantes": integrantes_limpos,
        "acertos": acertos,
        "pontos": pontos,
        "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
        "justificativas": [
            {
                "caso": item["caso"],
                "escolha": item["escolha"],
                "correta": item["correta"],
                "acertou": item["acertou"],
                "justificativa": item["justificativa"]
            }
            for item in historico
        ]
    })
    ranking.sort(key=lambda x: (x["pontos"], x["acertos"]), reverse=True)
    salvar_ranking(ranking)
    return ranking

def gerar_tabela_tempo_real():
    ativos = _ler_json_lista(ARQUIVO_GRUPOS_ATIVOS)
    if ativos:
        linhas = []
        for item in reversed(ativos):
            linhas.append({
                "Status": item.get("status", "Em jogo"),
                "Grupo": item.get("grupo", ""),
                "Integrantes": item.get("integrantes", ""),
                "Caso": item.get("caso_atual", f"1/{len(CASOS)}"),
                "Acertos": item.get("acertos", f"0/{len(CASOS)}"),
                "Pontos": item.get("pontos", 0),
                "Atualizado": item.get("atualizado_em", "")
            })
        return pd.DataFrame(linhas)

    ranking = carregar_ranking()
    if ranking:
        linhas = []
        for item in ranking:
            linhas.append({
                "Status": "Finalizado",
                "Grupo": item.get("grupo", ""),
                "Integrantes": item.get("integrantes", ""),
                "Caso": f"{len(CASOS)}/{len(CASOS)}",
                "Acertos": f"{item.get('acertos', 0)}/{len(CASOS)}",
                "Pontos": item.get("pontos", 0),
                "Atualizado": item.get("data", "")
            })
        return pd.DataFrame(linhas)

    return pd.DataFrame(columns=["Status", "Grupo", "Integrantes", "Caso", "Acertos", "Pontos", "Atualizado"])

def gerar_tabela_participantes(ranking):
    linhas = []
    for pos, entry in enumerate(ranking, start=1):
        medalha = "🥇 1º" if pos == 1 else "🥈 2º" if pos == 2 else "🥉 3º" if pos == 3 else f"🏅 {pos}º"
        linhas.append({
            "Posição": medalha,
            "Grupo": entry["grupo"],
            "Integrantes": entry["integrantes"],
            "Acertos": f"{entry['acertos']}/{len(CASOS)}",
            "Pontos": entry["pontos"],
            "Data/Hora": entry["data"]
        })
    return pd.DataFrame(linhas)

def formatar_tempo(segundos):
    segundos = max(0, int(segundos))
    minutos, seg = divmod(segundos, 60)
    return f"{minutos:02d}:{seg:02d}"

def renderizar_aba_grupos_tempo_real(chave_prefixo):
    st.subheader("📡 Grupos em Tempo Real")
    st.caption("Acompanhe os grupos cadastrados, quem está jogando agora e os integrantes.")

    col_btn, col_auto = st.columns([1, 2])
    with col_btn:
        if st.button("Atualizar agora 🔄", key=f"btn_atualizar_{chave_prefixo}"):
            st.rerun()
    with col_auto:
        auto_refresh = st.checkbox(
            "Atualizar automaticamente a cada 5s",
            value=False,
            key=f"chk_auto_{chave_prefixo}"
        )

    df_live = gerar_tabela_tempo_real()
    if df_live.empty:
        st.info("Nenhum grupo entrou na partida ainda. Assim que um grupo iniciar, ele aparecerá aqui.")
    else:
        st.dataframe(df_live, use_container_width=True, hide_index=True)

        csv_live = io.StringIO()
        df_live.to_csv(csv_live, index=False, sep=";", encoding="utf-8-sig")
        st.download_button(
            label="📥 Baixar Tabela em Tempo Real (CSV)",
            data=csv_live.getvalue().encode("utf-8-sig"),
            file_name="grupos_tempo_real.csv",
            mime="text/csv",
            key=f"dl_live_{chave_prefixo}"
        )

    if auto_refresh:
        time.sleep(5)
        st.rerun()

# ============================================================
# ESTADO DA SESSÃO
# ============================================================
def init_state():
    defaults = {
        "tela": "cadastro",
        "rodada_id": 1,
        "sessao_id": f"sessao_{int(time.time() * 1000)}_{random.randint(100, 999)}",
        "nome_grupo": "",
        "integrantes": "",
        "indice": 0,
        "acertos": 0,
        "pontos": 0,
        "respondido": False,
        "escolha": None,
        "justificativa_atual": "",
        "tempo_inicio": None,
        "ordem": list(range(len(CASOS))),
        "historico": [],
        "ranking_salvo": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()

def iniciar_nova_partida(nome_grupo, integrantes):
    rodada_atual = st.session_state.rodada_id + 1
    novo_sessao_id = f"sessao_{int(time.time() * 1000)}_{random.randint(100, 999)}"
    ordem_embaralhada = list(range(len(CASOS)))
    random.shuffle(ordem_embaralhada)

    nome_limpo = nome_grupo.strip()
    integrantes_limpos = integrantes.strip()

    st.session_state.clear()
    st.session_state.tela = "jogo"
    st.session_state.rodada_id = rodada_atual
    st.session_state.sessao_id = novo_sessao_id
    st.session_state.nome_grupo = nome_limpo
    st.session_state.integrantes = integrantes_limpos
    st.session_state.indice = 0
    st.session_state.acertos = 0
    st.session_state.pontos = 0
    st.session_state.respondido = False
    st.session_state.escolha = None
    st.session_state.justificativa_atual = ""
    st.session_state.tempo_inicio = time.time()
    st.session_state.ordem = ordem_embaralhada
    st.session_state.historico = []
    st.session_state.ranking_salvo = False

    registrar_ou_atualizar_grupo_ativo(
        sessao_id=novo_sessao_id,
        nome_grupo=nome_limpo,
        integrantes=integrantes_limpos,
        status="🟢 Jogando",
        caso_atual=1,
        total_casos=len(CASOS),
        acertos=0,
        pontos=0
    )
    st.rerun()

def resetar_para_cadastro():
    rodada_atual = st.session_state.rodada_id + 1
    novo_sessao_id = f"sessao_{int(time.time() * 1000)}_{random.randint(100, 999)}"
    st.session_state.clear()
    st.session_state.tela = "cadastro"
    st.session_state.rodada_id = rodada_atual
    st.session_state.sessao_id = novo_sessao_id
    st.rerun()

# ============================================================
# TELA 1: CADASTRO + ABA EM TEMPO REAL
# ============================================================
if st.session_state.tela == "cadastro":
    st.title("🩺 Game Show: Doenças Ocupacionais")

    aba_cadastro, aba_tempo_real = st.tabs(["📝 Cadastro do Grupo", "📡 Grupos em Tempo Real"])

    with aba_cadastro:
        st.subheader("Cadastre seu grupo para começar!")

        with st.form("cadastro"):
            nome_grupo = st.text_input("Nome do Grupo (ex: Grupo A, Enfermagem 2024)", max_chars=50)
            integrantes = st.text_area("Nome dos Integrantes (um por linha)", height=100)
            submitted = st.form_submit_button("Iniciar Jogo 🚀", type="primary")

            if submitted:
                if not nome_grupo.strip():
                    st.error("Por favor, digite o nome do grupo.")
                elif not integrantes.strip():
                    st.error("Por favor, digite o nome dos integrantes.")
                else:
                    iniciar_nova_partida(nome_grupo, integrantes)

        st.markdown("---")
        st.markdown("**Como funciona:**")
        st.markdown("- Você terá **3 minutos (180 segundos)** para analisar cada caso clínico.")
        st.markdown("- É obrigatório **selecionar a classificação e escrever uma justificativa** antes de ver o gabarito.")
        st.markdown("- Quanto mais rápido responder, **mais pontos** ganha (até 150 pontos por caso).")
        st.markdown("- Ao final, você verá a revisão dos casos que errou ou deixou estourar o tempo e o ranking será salvo. Boa sorte! 🍀")

    with aba_tempo_real:
        renderizar_aba_grupos_tempo_real("cadastro")

    st.stop()

# ============================================================
# TELA 2: JOGO
# ============================================================
if st.session_state.tela == "jogo":
    total = len(CASOS)
    st.progress(st.session_state.indice / total)

    idx_real = st.session_state.ordem[st.session_state.indice]
    caso = CASOS[idx_real]
    titulo_caso = caso["caso"].splitlines()[0].replace("**", "").strip()

    st.markdown(f"### {st.session_state.nome_grupo} | Caso {st.session_state.indice + 1} de {total}")

    tempo_restante = 0
    if not st.session_state.respondido:
        if st.session_state.tempo_inicio is None:
            st.session_state.tempo_inicio = time.time()
        tempo_decorrido = time.time() - st.session_state.tempo_inicio
        tempo_restante = max(0, TEMPO_LIMITE - tempo_decorrido)

        if tempo_restante <= 0:
            rascunho = st.session_state.get(
                f"just_{st.session_state.rodada_id}_{st.session_state.indice}", ""
            ).strip()
            st.session_state.respondido = True
            st.session_state.escolha = "TEMPO ESGOTADO"
            st.session_state.justificativa_atual = rascunho if rascunho else "(Não preenchida antes do tempo esgotar)"
            st.session_state.historico.append({
                "caso": titulo_caso,
                "escolha": "TEMPO ESGOTADO",
                "correta": caso["correta"],
                "acertou": False,
                "pontos_ganhos": 0,
                "justificativa": st.session_state.justificativa_atual,
                "explicacao": caso["explicacao"]
            })
            registrar_ou_atualizar_grupo_ativo(
                sessao_id=st.session_state.sessao_id,
                nome_grupo=st.session_state.nome_grupo,
                integrantes=st.session_state.integrantes,
                status="🟢 Jogando",
                caso_atual=st.session_state.indice + 1,
                total_casos=total,
                acertos=st.session_state.acertos,
                pontos=st.session_state.pontos
            )
            st.rerun()

        icone_tempo = "⚠️" if tempo_restante <= 20 else "⏱️"
        st.markdown(f"{icone_tempo} **Tempo restante:** {formatar_tempo(tempo_restante)}")
        st.progress(min(1.0, tempo_decorrido / TEMPO_LIMITE))
    else:
        st.markdown("⏱️ **Tempo encerrado para este caso**")

    st.info(caso["caso"])

    if not st.session_state.respondido:
        opcao = st.radio(
            "Classifique a relação entre o trabalho e a doença:",
            caso["opcoes"],
            index=None,
            key=f"radio_{st.session_state.rodada_id}_{st.session_state.indice}"
        )

        justificativa = st.text_area(
            "Justificativa crítica do grupo (obrigatória para confirmar):",
            placeholder="Explique por que se enquadra nessa classificação, considerando o contexto, os fatores fora do trabalho e o papel da rotina laboral...",
            height=110,
            key=f"just_{st.session_state.rodada_id}_{st.session_state.indice}"
        )

        pode_confirmar = (opcao is not None) and (len(justificativa.strip()) >= 10)
        if opcao is not None and len(justificativa.strip()) < 10:
            st.caption("Escreva pelo menos 10 caracteres na justificativa para liberar a confirmação.")

        if st.button("Confirmar resposta e justificativa", type="primary", disabled=not pode_confirmar):
            tempo_decorrido = time.time() - st.session_state.tempo_inicio
            st.session_state.escolha = opcao
            st.session_state.justificativa_atual = justificativa.strip()
            st.session_state.respondido = True

            acertou = opcao == caso["correta"]
            pontos_ganhos = 0
            if acertou:
                st.session_state.acertos += 1
                bonus = int(max(0, (TEMPO_LIMITE - tempo_decorrido) / TEMPO_LIMITE * 50))
                pontos_ganhos = 100 + bonus
                st.session_state.pontos += pontos_ganhos

            st.session_state.historico.append({
                "caso": titulo_caso,
                "escolha": opcao,
                "correta": caso["correta"],
                "acertou": acertou,
                "pontos_ganhos": pontos_ganhos,
                "justificativa": st.session_state.justificativa_atual,
                "explicacao": caso["explicacao"]
            })
            registrar_ou_atualizar_grupo_ativo(
                sessao_id=st.session_state.sessao_id,
                nome_grupo=st.session_state.nome_grupo,
                integrantes=st.session_state.integrantes,
                status="🟢 Jogando",
                caso_atual=st.session_state.indice + 1,
                total_casos=total,
                acertos=st.session_state.acertos,
                pontos=st.session_state.pontos
            )
            st.rerun()

        if tempo_restante > 0:
            time.sleep(1)
            st.rerun()
    else:
        if st.session_state.escolha == caso["correta"]:
            st.success(f"✅ Correto! A resposta é **{caso['correta']}**.")
        elif st.session_state.escolha == "TEMPO ESGOTADO":
            st.error(f"⏰ Tempo esgotado! A resposta correta era **{caso['correta']}**.")
        else:
            st.error(f"❌ Não foi dessa vez. A resposta correta é **{caso['correta']}**.")

        st.markdown(f"**Justificativa enviada pelo grupo:** {st.session_state.justificativa_atual}")
        st.info(f"**Gabarito / Explicação:** {caso['explicacao']}")

        if st.session_state.indice < total - 1:
            if st.button("Próximo caso ➡️", type="primary"):
                st.session_state.indice += 1
                st.session_state.respondido = False
                st.session_state.escolha = None
                st.session_state.justificativa_atual = ""
                st.session_state.tempo_inicio = time.time()
                registrar_ou_atualizar_grupo_ativo(
                    sessao_id=st.session_state.sessao_id,
                    nome_grupo=st.session_state.nome_grupo,
                    integrantes=st.session_state.integrantes,
                    status="🟢 Jogando",
                    caso_atual=st.session_state.indice + 1,
                    total_casos=total,
                    acertos=st.session_state.acertos,
                    pontos=st.session_state.pontos
                )
                st.rerun()
        else:
            if st.button("Ver resultado final 🏁", type="primary"):
                registrar_ou_atualizar_grupo_ativo(
                    sessao_id=st.session_state.sessao_id,
                    nome_grupo=st.session_state.nome_grupo,
                    integrantes=st.session_state.integrantes,
                    status="🏁 Finalizado",
                    caso_atual=total,
                    total_casos=total,
                    acertos=st.session_state.acertos,
                    pontos=st.session_state.pontos
                )
                st.session_state.tela = "resultado"
                st.rerun()

    st.caption(f"Acertos: {st.session_state.acertos} | Pontos: {st.session_state.pontos}")
    st.stop()

# ============================================================
# TELA 3: RESULTADO FINAL
# ============================================================
if st.session_state.tela == "resultado":
    st.balloons()
    st.title("🏁 Fim do Jogo!")
    st.subheader(f"Grupo: {st.session_state.nome_grupo}")

    lista_integrantes = [i.strip() for i in st.session_state.integrantes.splitlines() if i.strip()]
    col1, col2, col3 = st.columns(3)
    col1.metric("Acertos", f"{st.session_state.acertos}/{len(CASOS)}")
    col2.metric("Pontos", st.session_state.pontos)
    col3.metric("Integrantes", len(lista_integrantes))

    st.success(
        f"Vocês acertaram **{st.session_state.acertos} de {len(CASOS)}** casos "
        f"e fizeram **{st.session_state.pontos} pontos**!"
    )

    casos_para_revisar = [item for item in st.session_state.historico if not item["acertou"]]

    st.markdown("### 📚 Revisão de Casos (Erros e Tempo Esgotado)")
    if not casos_para_revisar:
        st.success("🎉 Excelente análise crítica! Vocês não erraram nenhum caso e não estouraram o tempo.")
    else:
        st.warning(
            f"Vocês tiveram **{len(casos_para_revisar)}** caso(s) com erro ou tempo esgotado. "
            "Revise sua justificativa e a explicação abaixo:"
        )
        for item in casos_para_revisar:
            motivo = "⏰ Tempo esgotado" if item["escolha"] == "TEMPO ESGOTADO" else f"❌ Resposta: {item['escolha']}"
            with st.container(border=True):
                st.markdown(f"**{item['caso']}**")
                st.markdown(f"**Status:** {motivo} | **Correta:** **{item['correta']}**")
                st.markdown(f"**Sua justificativa:** {item['justificativa']}")
                st.markdown(f"**Explicação:** {item['explicacao']}")

    with st.expander("📋 Ver histórico completo e justificativas de todos os 10 casos"):
        for item in st.session_state.historico:
            status = "✅ Correto" if item["acertou"] else ("⏰ Tempo esgotado" if item["escolha"] == "TEMPO ESGOTADO" else "❌ Incorreto")
            st.markdown(f"**{item['caso']}** — {status}")
            st.markdown(
                f"- Escolha: **{item['escolha']}** | Correta: **{item['correta']}** "
                f"(+{item['pontos_ganhos']} pts)"
            )
            st.markdown(f"- Justificativa: *{item['justificativa']}*")
            st.caption(item["explicacao"])

    if not st.session_state.ranking_salvo:
        if st.button("Salvar no Ranking e Ver Placar 🏆", type="primary"):
            adicionar_ao_ranking(
                st.session_state.nome_grupo,
                st.session_state.integrantes,
                st.session_state.acertos,
                st.session_state.pontos,
                st.session_state.historico
            )
            registrar_ou_atualizar_grupo_ativo(
                sessao_id=st.session_state.sessao_id,
                nome_grupo=st.session_state.nome_grupo,
                integrantes=st.session_state.integrantes,
                status="🏆 Salvo no Ranking",
                caso_atual=len(CASOS),
                total_casos=len(CASOS),
                acertos=st.session_state.acertos,
                pontos=st.session_state.pontos
            )
            st.session_state.ranking_salvo = True
            st.session_state.tela = "ranking"
            st.rerun()
    else:
        if st.button("Ver Placar 🏆", type="primary"):
            st.session_state.tela = "ranking"
            st.rerun()

    st.stop()

# ============================================================
# TELA 4: RANKING + ABA EM TEMPO REAL
# ============================================================
if st.session_state.tela == "ranking":
    st.title("🏆 Ranking e Participantes")

    aba_ranking, aba_tempo_real = st.tabs(["🏆 Ranking Final", "📡 Grupos em Tempo Real"])

    with aba_ranking:
        ranking = carregar_ranking()

        if not ranking:
            st.info("Nenhum grupo no ranking ainda.")
        else:
            st.subheader("📋 Tabela de Grupos e Integrantes")
            df_ranking = gerar_tabela_participantes(ranking)
            st.dataframe(df_ranking, use_container_width=True, hide_index=True)

            csv_buffer = io.StringIO()
            df_ranking.to_csv(csv_buffer, index=False, sep=";", encoding="utf-8-sig")
            st.download_button(
                label="📥 Baixar Tabela de Grupos e Integrantes (CSV)",
                data=csv_buffer.getvalue().encode("utf-8-sig"),
                file_name="grupos_integrantes_ranking.csv",
                mime="text/csv"
            )

            st.markdown("---")
            with st.expander("📝 Ver justificativas enviadas por cada grupo"):
                for entry in ranking:
                    st.markdown(f"#### {entry['grupo']} ({entry['integrantes']})")
                    for j in entry.get("justificativas", []):
                        icone = "✅" if j["acertou"] else "❌"
                        st.markdown(f"- {icone} **{j['caso']}** — Resposta: *{j['escolha']}* (Gabarito: *{j['correta']}*)")
                        st.caption(f"Justificativa: {j['justificativa']}")

    with aba_tempo_real:
        renderizar_aba_grupos_tempo_real("ranking")

    st.markdown("---")
    if st.button("Jogar novamente (novo grupo)", type="primary"):
        resetar_para_cadastro()

    st.caption("O ranking e as justificativas ficam salvos na sessão do servidor; baixe o CSV ao final da aula para manter registro permanente.")
