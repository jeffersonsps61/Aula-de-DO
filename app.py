import csv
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

# ============================================================
# CASOS CLÍNICOS COMPLEXOS (10 casos)
# ============================================================
CASOS = [
    {
        "id": 1,
        "caso": """**Caso 1 – O Minerador (Silicose vs. Tuberculose)**
        João, 54 anos, minerador de subsolo por 28 anos. Tabagista (20 anos-maço). Apresenta tosse produtiva crônica, dispneia progressiva (mMRC 3), perda ponderal de 8 kg em 6 meses e sudorese noturna. Radiografia de tórax: opacidades nodulares difusas com conglomerados em lobos superiores, sugestivas de **silicose complicada (fibrose maciça progressiva)**. BAAR no escarro: negativo (2 amostras). Espirometria: distúrbio ventilatório restritivo moderado. O médico do trabalho questiona se a **tuberculose** (pela sudorese e perda de peso) ou a **silicose** é a causa primária.
        
        **Classificação da relação trabalho-doença (para a silicose):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A silicose é causada exclusivamente pela inalação de sílica cristalina. Mesmo com tabagismo e suspeita de TB, a fibrose maciça progressiva é consequência direta da exposição ocupacional. A TB pode ser uma complicação associada (a silicose aumenta o risco de TB), mas a silicose exige a exposição à sílica (Slide 17)."
    },
    {
        "id": 2,
        "caso": """**Caso 2 – A Costureira (LER/DORT vs. Artrite Reumatoide)**
        Maria, 36 anos, costureira há 12 anos. Apresenta dor bilateral nos punhos e cotovelos, com edema matinal, rigidez que dura cerca de 30 minutos e formigamento noturno em mãos. Fator reumatoide: positivo (1:80). Anti-CCP: negativo. Eletroneuromiografia: síndrome do túnel do carpo bilateral moderada. Ela relata que os sintomas pioraram após a empresa implementar **metas de produção** e reduzir pausas. O médico do trabalho precisa diferenciar **LER/DORT ocupacional** de **artrite reumatoide inicial**.
        
        **Classificação da relação trabalho-doença (para a LER/DORT):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "Há possibilidade de predisposição ou condição reumatológica associada, mas o trabalho repetitivo, a sobrecarga biomecânica e o aumento de ritmo contribuíram para o adoecimento. O trabalho atua como fator contributivo no quadro (Slide 18)."
    },
    {
        "id": 3,
        "caso": """**Caso 3 – O Bancário (Burnout vs. Depressão Maior)**
        Carlos, 42 anos, bancário. Histórico de episódio depressivo maior há 10 anos, em remissão. Após reestruturação na empresa, passou a cumprir metas abusivas, sofrer assédio moral e trabalhar 14h por dia. Apresenta exaustão emocional, despersonalização e redução da realização pessoal (critérios de **Burnout**), mas também preenche critérios para **episódio depressivo maior** (humor deprimido, anedonia, ideação suicida). O psiquiatra questiona se o trabalho é a causa ou o gatilho.
        
        **Classificação da relação trabalho-doença (para o quadro desencadeado/agravado):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Carlos já apresentava histórico prévio de depressão em remissão, e os estressores laborais intensos atuaram como gatilho/provocador do episódio atual, exigindo avaliação psiquiátrica cuidadosa pela gravidade dos sintomas (Slide 19)."
    },
    {
        "id": 4,
        "caso": """**Caso 4 – A Técnica de Enfermagem (Dermatite de Contato vs. Dermatite Atópica)**
        Ana, 44 anos, técnica de enfermagem em UTI. Tem diagnóstico de dermatite atópica desde a infância. Passou a usar luvas de látex 12h por dia. Apresenta eritema, vesículas e descamação nas mãos, com piora após plantões. Teste de contato (patch test): positivo para látex e negativo para outros componentes. O médico do trabalho diagnostica **dermatite de contato alérgica ao látex**.
        
        **Classificação da relação trabalho-doença (para a dermatite de contato):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Ana já tinha barreira cutânea fragilizada por dermatite atópica prévia, e a exposição ao látex provocou/desencadeou a dermatite de contato alérgica ocupacional, confirmada pelo patch test positivo (Slide 19)."
    },
    {
        "id": 5,
        "caso": """**Caso 5 – O Soldador (PAIR vs. Presbiacusia)**
        Pedro, 48 anos, soldador há 20 anos. Trabalha em ambiente com ruído intenso (105 dB) sem protetor auricular. Relata zumbido constante, dificuldade para ouvir conversas em ambientes ruidosos e necessidade de aumentar o volume da TV. Audiometria: perda auditiva neurossensorial bilateral, com notch em 4 kHz, simétrica. Idade: 48 anos. O médico do trabalho precisa diferenciar **PAIR** de **presbiacusia** (perda auditiva por idade).
        
        **Classificação da relação trabalho-doença (para a PAIR):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A PAIR é causada pela exposição ao ruído ocupacional. O entalhe (notch) em 3–6 kHz (aqui em 4 kHz) e a simetria reforçam o nexo com o ruído, enquanto a idade de 48 anos não explica isoladamente o quadro como presbiacusia típica (Slide 17)."
    },
    {
        "id": 6,
        "caso": """**Caso 6 – A Professora (Varizes vs. Insuficiência Venosa Crônica)**
        Lúcia, 49 anos, professora há 25 anos. Apresenta varizes bilaterais em membros inferiores, edema vespertino, hiperpigmentação e úlcera venosa em perna direita. Histórico familiar: mãe e avó com varizes. Passa 6 horas por dia em pé. Ultrassom Doppler: insuficiência venosa crônica (IVC) grave.
        
        **Classificação da relação trabalho-doença (para a IVC):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "A insuficiência venosa crônica tem forte componente hereditário e multifatorial, e a postura ortostática prolongada no trabalho contribuiu para o agravamento do quadro (Slide 18)."
    },
    {
        "id": 7,
        "caso": """**Caso 7 – O Motorista de Aplicativo (Hipertensão vs. Estresse Ocupacional)**
        Rafael, 36 anos, motorista de aplicativo. Trabalha 14h por dia, sem pausas, para atingir metas. Histórico de hipertensão estágio 1 controlada com losartana. Após 6 meses, teve pico hipertensivo grave (PA 200/120) com cefaleia, escotomas e náuseas, necessitando internação. Exames: fundo de olho com papiledema, creatinina 1,8 mg/dL (prévia 1,0). O médico do trabalho investiga a relação com o trabalho.
        
        **Classificação da relação trabalho-doença (para a crise hipertensiva):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Rafael já tinha hipertensão prévia, e o estresse, a jornada prolongada e a falta de pausas atuaram como fator provocador/desencadeador da descompensação hipertensiva grave (Slide 19)."
    },
    {
        "id": 8,
        "caso": """**Caso 8 – O Trabalhador Rural (Intoxicação por Organofosforados vs. Neuropatia Diabética)**
        José, 52 anos, trabalhador rural. Aplica agrotóxicos sem EPI há 18 anos. Apresenta neuropatia periférica (parestesias em mãos e pés, fraqueza distal), alterações cognitivas (déficit de memória e atenção) e bradicardia. Exames: colinesterase plasmática reduzida (1.200 U/L; VR: 3.000-8.000), glicemia de jejum 98 mg/dL, HbA1c 5,4%. O médico do trabalho precisa diferenciar **intoxicação crônica por organofosforados** de **neuropatia diabética**.
        
        **Classificação da relação trabalho-doença (para a intoxicação):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Causa Necessária",
        "explicacao": "A intoxicação por organofosforados decorre da exposição aos agrotóxicos, apoiada pela queda da colinesterase e pela ausência de diabetes (glicemia e HbA1c normais) que justificasse neuropatia diabética (Slide 17)."
    },
    {
        "id": 9,
        "caso": """**Caso 9 – O Trabalhador da Construção Civil (DORT vs. Hérnia de Disco)**
        Antônio, 45 anos, pedreiro há 20 anos. Apresenta dor lombar crônica irradiada para membro inferior direito, com parestesia e fraqueza no pé. Ressonância magnética: hérnia de disco L4-L5 com compressão radicular. Ele relata que a dor piorou após iniciar trabalho de carregamento de materiais pesados. Histórico de episódios prévios de lombalgia. O médico do trabalho questiona se a hérnia é **ocupacional** ou **degenerativa**.
        
        **Classificação da relação trabalho-doença (para a hérnia de disco):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Fator Contributivo",
        "explicacao": "A doença discal lombar costuma envolver fatores degenerativos e mecânicos multifatoriais, e o carregamento frequente de cargas pesadas contribuiu para o agravamento/sintomatologia (Slide 18)."
    },
    {
        "id": 10,
        "caso": """**Caso 10 – A Auxiliar de Limpeza (Asma Ocupacional vs. Asma Brônquica)**
        Fernanda, 38 anos, auxiliar de limpeza hospitalar. Tem histórico de asma brônquica leve desde a adolescência. Passou a usar produtos de limpeza à base de cloro e amônia sem EPI adequado. Apresenta crises de dispneia, sibilância e tosse seca, com piora durante o turno de trabalho. Espirometria: distúrbio ventilatório obstrutivo reversível. Teste de broncoprovocação com metabissulfito: positivo. O médico do trabalho diagnostica **asma ocupacional**.
        
        **Classificação da relação trabalho-doença (para a asma ocupacional):**""",
        "opcoes": ["Causa Necessária", "Fator Contributivo", "Provocador"],
        "correta": "Provocador",
        "explicacao": "Fernanda já apresentava asma brônquica prévia, e os agentes irritantes/sensibilizantes da limpeza sem EPI atuaram como provocadores/desencadeadores das crises ocupacionais (Slide 19)."
    }
]

# ============================================================
# PERSISTÊNCIA DO RANKING
# ============================================================
def carregar_ranking():
    if os.path.exists(ARQUIVO_RANKING):
        try:
            with open(ARQUIVO_RANKING, "r", encoding="utf-8") as f:
                dados = json.load(f)
                return dados if isinstance(dados, list) else []
        except Exception:
            return []
    return []

def salvar_ranking(ranking):
    with open(ARQUIVO_RANKING, "w", encoding="utf-8") as f:
        json.dump(ranking, f, ensure_ascii=False, indent=2)

def adicionar_ao_ranking(nome_grupo, integrantes, acertos, pontos, historico):
    ranking = carregar_ranking()
    integrantes_limpos = ", ".join(
        [linha.strip() for linha in integrantes.splitlines() if linha.strip()]
    )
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

# ============================================================
# ESTADO DA SESSÃO
# ============================================================
def init_state():
    defaults = {
        "tela": "cadastro",
        "rodada_id": 1,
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
    ordem_embaralhada = list(range(len(CASOS)))
    random.shuffle(ordem_embaralhada)
    st.session_state.clear()
    st.session_state.tela = "jogo"
    st.session_state.rodada_id = rodada_atual
    st.session_state.nome_grupo = nome_grupo.strip()
    st.session_state.integrantes = integrantes.strip()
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
    st.rerun()

def resetar_para_cadastro():
    rodada_atual = st.session_state.rodada_id + 1
    st.session_state.clear()
    st.session_state.tela = "cadastro"
    st.session_state.rodada_id = rodada_atual
    st.rerun()

# ============================================================
# TELA 1: CADASTRO
# ============================================================
if st.session_state.tela == "cadastro":
    st.title("🩺 Game Show: Doenças Ocupacionais")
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

    ranking_existente = carregar_ranking()
    if ranking_existente:
        st.markdown("---")
        with st.expander(f"👥 Ver grupos já cadastrados e placar atual ({len(ranking_existente)} grupo(s))"):
            df_inicio = gerar_tabela_participantes(ranking_existente)
            st.dataframe(df_inicio, use_container_width=True, hide_index=True)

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
            placeholder="Explique por que se enquadra nessa classificação, considerando história clínica, exames e relação com o trabalho...",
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
                st.rerun()
        else:
            if st.button("Ver resultado final 🏁", type="primary"):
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
            st.session_state.ranking_salvo = True
            st.session_state.tela = "ranking"
            st.rerun()
    else:
        if st.button("Ver Placar 🏆", type="primary"):
            st.session_state.tela = "ranking"
            st.rerun()

    st.stop()

# ============================================================
# TELA 4: RANKING
# ============================================================
if st.session_state.tela == "ranking":
    st.title("🏆 Ranking e Participantes")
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

    st.markdown("---")
    if st.button("Jogar novamente (novo grupo)", type="primary"):
        resetar_para_cadastro()

    st.caption("O ranking e as justificativas ficam salvos na sessão do servidor; baixe o CSV ao final da aula para manter registro permanente.")
