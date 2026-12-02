import html
import dados
import streamlit as st

st.set_page_config(page_title="CineVibe", page_icon="🎬", layout="wide")

st.markdown(
    """
    <style>
    [data-testid="stImage"] img {
        aspect-ratio: 2 / 3;
        object-fit: cover;
        border-radius: 8px;
    }
    .titulo-card {
        font-size: 1.15rem;
        font-weight: 700;
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        margin-top: 0.4rem;
        margin-bottom: 0.1rem;
    }
    .subtitulo-card {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.85rem;
        opacity: 0.75;
        margin-bottom: 0.4rem;
    }
    .generos-card {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
        font-size: 0.9rem;
        margin-bottom: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "lista_de_desejos" not in st.session_state:
    st.session_state.lista_de_desejos = []

if "anotacoes_filmes" not in st.session_state:
    st.session_state.anotacoes_filmes = dados.ler_anotacoes()

filmes = dados.carregar_filmes()
objetos_filmes = [dados.FilmeItem(filme) for filme in filmes]

st.title("🎬 CineVibe")
st.caption("Explore a biblioteca de filmes, pesquise por titulo, filtre por genero e gerencie sua watchlist!")


def calcular_media_notas(lista_filmes):
    if len(lista_filmes) == 0:
        return 0.0
    soma = 0
    for filme in lista_filmes:
        soma = soma + filme["nota"]
    return soma / len(lista_filmes)


def encontrar_mais_popular(lista_filmes):
    if len(lista_filmes) == 0:
        return "N/A"
    mais_popular = lista_filmes[0]
    for filme in lista_filmes:
        if filme["popularidade"] > mais_popular["popularidade"]:
            mais_popular = filme
    return mais_popular["titulo"]


def menor_e_maior_nota(lista_filmes):
    if len(lista_filmes) == 0:
        return 0.0, 0.0
    menor = lista_filmes[0]["nota"]
    maior = lista_filmes[0]["nota"]
    for filme in lista_filmes:
        if filme["nota"] < menor:
            menor = filme["nota"]
        if filme["nota"] > maior:
            maior = filme["nota"]
    return menor, maior


def classificar_nota(nota):
    if nota >= 8.0:
        return "Obra-Prima (8.0+)"
    elif nota >= 6.5:
        return "Muito Bom (6.5 - 7.9)"
    elif nota >= 5.0:
        return "Regular (5.0 - 6.4)"
    else:
        return "Ruim (< 5.0)"


def listar_generos_unicos(lista_filmes):
    conjunto_generos = set()
    for filme in lista_filmes:
        if filme["generos"] != "Desconhecido":
            partes = filme["generos"].split(", ")
            for genero in partes:
                conjunto_generos.add(genero)
    generos = list(conjunto_generos)
    generos.sort()
    return generos


def buscar_por_titulo(lista_filmes, busca):
    if not busca:
        return lista_filmes
    termo_busca = dados.remover_acentos(busca).lower()
    return [filme for filme in lista_filmes if termo_busca in filme["titulo_busca"]]


def filtrar_por_genero(lista_filmes, genero):
    if genero == "Todos":
        return lista_filmes
    return [filme for filme in lista_filmes if genero.lower() in filme["generos"].lower()]


def ordenar_filmes(lista_filmes, criterio_ordenacao):
    if criterio_ordenacao == "Maior Nota":
        return sorted(lista_filmes, key=lambda filme: filme["nota"], reverse=True)
    elif criterio_ordenacao == "Menor Nota":
        return sorted(lista_filmes, key=lambda filme: filme["nota"])
    elif criterio_ordenacao == "Mais Populares":
        return sorted(lista_filmes, key=lambda filme: filme["popularidade"], reverse=True)
    elif criterio_ordenacao == "Mais Recentes":
        return sorted(lista_filmes, key=lambda filme: filme["ano"], reverse=True)
    elif criterio_ordenacao == "Titulo (A-Z)":
        return sorted(lista_filmes, key=lambda filme: filme["titulo_busca"])
    return lista_filmes


def montar_tabela(lista_filmes):
    tabela = []
    for filme in lista_filmes:
        linha = {
            "Titulo": filme["titulo"],
            "Ano": filme["ano"] if filme["ano"] > 0 else "Desconhecido",
            "Generos": filme["generos"],
            "Nota Media": filme["nota"],
            "Faixa de Avaliacao": classificar_nota(filme["nota"]),
            "Popularidade": filme["popularidade"],
        }
        tabela.append(linha)
    return tabela


def exibir_poster_filme(filme):
    caminho_poster = filme["caminho_poster"]
    if caminho_poster and str(caminho_poster).strip() != "" and str(caminho_poster).lower() != "nan":
        url_capa = f"https://image.tmdb.org/t/p/w500{caminho_poster}"
        st.image(url_capa, use_container_width=True)
    else:
        st.image(
            "https://via.placeholder.com/500x750?text=Sem+Capa",
            use_container_width=True,
        )


def exibir_botao_watchlist(filme, chave_unica):
    id_filme = filme["id"]
    esta_na_lista = id_filme in st.session_state.lista_de_desejos
    if esta_na_lista:
        if st.button("✅ Watchlist", key=f"btn_rem_{chave_unica}", use_container_width=True):
            st.session_state.lista_de_desejos.remove(id_filme)
            st.rerun()
    else:
        if st.button("➕ Watchlist", key=f"btn_add_{chave_unica}", use_container_width=True):
            st.session_state.lista_de_desejos.append(id_filme)
            st.rerun()


def renderizar_card_filme(filme, chave_unica, modo_watchlist=False):
    filme_obj = dados.FilmeItem(filme)
    titulo_seguro = html.escape(str(filme["titulo"]))
    resumo_seguro = html.escape(filme_obj.resumo_curto())
    generos_seguros = html.escape(str(filme["generos"]))
    ano = filme["ano"] if filme["ano"] > 0 else "Desconhecido"

    with st.container(border=True):
        exibir_poster_filme(filme)

        st.markdown(
            f"<div class='titulo-card' title='{titulo_seguro}'>{titulo_seguro}</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            f"<div class='subtitulo-card' title='{resumo_seguro}'>{resumo_seguro}</div>",
            unsafe_allow_html=True,
        )

        st.write(f"📅 Ano: {ano} | ⭐ Nota: {filme['nota']}")
        st.markdown(
            f"<div class='generos-card' title='{generos_seguros}'>🎬 {generos_seguros}</div>",
            unsafe_allow_html=True,
        )

        if modo_watchlist:
            if st.button("❌ Remover", key=f"btn_w_rem_{chave_unica}", use_container_width=True):
                st.session_state.lista_de_desejos.remove(filme["id"])
                st.rerun()
        else:
            exibir_botao_watchlist(filme, chave_unica)

        with st.expander("Ver Sinopse"):
            st.write(filme["sinopse"])


if len(filmes) == 0:
    st.error("Erro ao carregar os dados do arquivo CSV.")
else:
    qtd_watchlist = len(st.session_state.lista_de_desejos)
    qtd_anotacoes = len(st.session_state.anotacoes_filmes)
    aba_explorar, aba_watchlist, aba_anotacoes = st.tabs(
        [
            "🔍 Explorar Filmes",
            f"🔖 Watchlist ({qtd_watchlist})",
            f"📝 Minhas Anotacoes ({qtd_anotacoes})",
        ]
    )

    with aba_explorar:
        st.subheader("📊 Visao Geral da Biblioteca")
        menor_nota, maior_nota = menor_e_maior_nota(filmes)

        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total de Filmes", len(filmes))
        col2.metric("Media Geral de Notas", f"{calcular_media_notas(filmes):.2f} / 10")
        col3.metric("Filme Mais Popular", encontrar_mais_popular(filmes))
        col4.metric("Menor / Maior Nota", f"{menor_nota:.1f} / {maior_nota:.1f}")

        st.markdown("---")

        st.sidebar.header("🔍 Painel de Controle")
        busca = st.sidebar.text_input("Buscar por titulo:")

        opcoes_generos = ["Todos"] + listar_generos_unicos(filmes)
        genero_selecionado = st.sidebar.selectbox(
            "Filtrar por Estilo de Filme (Genero)", opcoes_generos
        )

        ordenacao_selecionada = st.sidebar.selectbox(
            "Ordenar por",
            [
                "Padrao do Dataset",
                "Maior Nota",
                "Menor Nota",
                "Mais Populares",
                "Mais Recentes",
                "Titulo (A-Z)",
            ],
        )

        encontrados = filtrar_por_genero(filmes, genero_selecionado)
        encontrados = buscar_por_titulo(encontrados, busca)
        encontrados = ordenar_filmes(encontrados, ordenacao_selecionada)

        st.sidebar.markdown(f"**Filmes encontrados:** {len(encontrados)}")

        ids_filtrados = {filme["id"] for filme in encontrados}
        ids_na_watchlist = set(st.session_state.lista_de_desejos)
        ids_nao_salvos = ids_filtrados - ids_na_watchlist
        st.sidebar.caption(f"Ainda nao salvos na Watchlist (neste filtro): {len(ids_nao_salvos)}")

        contagem_faixas = {}
        for filme in encontrados:
            faixa = classificar_nota(filme["nota"])
            if faixa in contagem_faixas:
                contagem_faixas[faixa] = contagem_faixas[faixa] + 1
            else:
                contagem_faixas[faixa] = 1

        contagem_exibicao = contagem_faixas.copy()
        if len(contagem_exibicao) > 0:
            resumo_texto = " | ".join(
                [f"{chave}: {valor}" for chave, valor in contagem_exibicao.items()]
            )
            st.caption(f"Faixas nos resultados ({len(contagem_exibicao.keys())} categorias): {resumo_texto}")
            st.caption(f"Soma por .values(): {sum(contagem_exibicao.values())} filmes")

        FILMES_POR_PAGINA = 24
        total_paginas = max(1, (len(encontrados) - 1) // FILMES_POR_PAGINA + 1)

        if "num_pagina" in st.session_state and st.session_state.num_pagina > total_paginas:
            st.session_state.num_pagina = 1

        pagina_atual = st.sidebar.number_input(
            "Pagina", min_value=1, max_value=total_paginas, value=1, key="num_pagina"
        )

        inicio = (pagina_atual - 1) * FILMES_POR_PAGINA
        fim = inicio + FILMES_POR_PAGINA
        filmes_exibidos = encontrados[inicio:fim]

        st.subheader(
            f"Exibindo pagina {pagina_atual} de {total_paginas} (Total filtrado: {len(encontrados)} filmes)"
        )

        if len(filmes_exibidos) == 0:
            st.warning("Nenhum filme foi encontrado com esse titulo. Tente ajustar os parametros!")
        else:
            num_colunas = 4
            for inicio_linha in range(0, len(filmes_exibidos), num_colunas):
                colunas = st.columns(num_colunas)
                for offset in range(num_colunas):
                    indice_atual = inicio_linha + offset
                    if indice_atual < len(filmes_exibidos):
                        filme = filmes_exibidos[indice_atual]
                        with colunas[offset]:
                            renderizar_card_filme(filme, f"exp_{filme['id']}_{indice_atual}")

        with st.expander("Ver dados em formato de tabela completa"):
            st.dataframe(montar_tabela(encontrados), use_container_width=True)

    with aba_watchlist:
        st.subheader("🔖 Filmes Salvos na sua Watchlist")

        if len(st.session_state.lista_de_desejos) == 0:
            st.info(
                "Sua Watchlist esta vazia! Explore os filmes e clique em **➕ Watchlist** para adicionar."
            )
        else:
            filmes_watchlist = [
                filme for filme in filmes if filme["id"] in st.session_state.lista_de_desejos
            ]

            st.write(f"Voce tem **{len(filmes_watchlist)}** filme(s) na sua lista:")

            num_colunas = 4
            colunas_watchlist = st.columns(num_colunas)
            for i in range(len(filmes_watchlist)):
                filme = filmes_watchlist[i]
                coluna_atual = colunas_watchlist[i % num_colunas]
                with coluna_atual:
                    caminho_poster = filme["caminho_poster"]
                    if caminho_poster and str(caminho_poster).strip() != "":
                        url_capa = f"https://image.tmdb.org/t/p/w500{caminho_poster}"
                        st.image(url_capa, use_container_width=True)
                    else:
                        st.image(
                            "https://via.placeholder.com/500x750?text=Sem+Capa",
                            use_container_width=True,
                        )

                    st.markdown(f"### {filme['titulo']}")

                    ano = filme["ano"] if filme["ano"] > 0 else "Desconhecido"
                    st.write(f"📅 Ano: {ano} | ⭐ Nota: {filme['nota']}")
                    st.write(f"🎬 {filme['generos']}")

                    id_filme = filme["id"]
                    if st.button("❌ Remover", key=f"btn_w_rem_{id_filme}_{i}"):
                        st.session_state.lista_de_desejos.remove(id_filme)
                        st.rerun()

                    with st.expander("Ver Sinopse"):
                        st.write(filme["sinopse"])
                    st.markdown("---")

    with aba_anotacoes:
        st.subheader("📝 Minhas Anotacoes e Avaliacoes")
        st.caption("Crie, altere ou exclua suas notas pessoais e comentarios salvos em JSON.")

        opcoes_filmes = {
            f"{filme['titulo']} ({filme['ano'] if filme['ano'] > 0 else 'Ano desc.'}) #{indice + 1}": filme
            for indice, filme in enumerate(filmes)
        }

        escolha_rotulo = st.selectbox(
            "Escolha um filme para avaliar ou editar:", list(opcoes_filmes.keys())
        )
        filme_escolhido = opcoes_filmes[escolha_rotulo]
        id_escolhido = filme_escolhido["id"]

        anotacao_existente = st.session_state.anotacoes_filmes.get(id_escolhido, {})
        nota_padrao = float(anotacao_existente.get("nota_pessoal", 8.0))
        comentario_padrao = str(anotacao_existente.get("comentario", ""))

        col_poster, col_form = st.columns([1, 2])

        with col_poster:
            exibir_poster_filme(filme_escolhido)
            st.caption(f"⭐ Nota TMDB: {filme_escolhido['nota']} | 🎬 {filme_escolhido['generos']}")

        with col_form:
            st.markdown(f"### {filme_escolhido['titulo']}")
            nova_nota = st.slider("Sua nota pessoal (0.0 a 10.0)", 0.0, 10.0, nota_padrao, 0.5)
            novo_comentario = st.text_area("Seu comentario ou anotacao", value=comentario_padrao)

            if st.button("💾 Salvar Anotacao (Criar / Alterar)"):
                st.session_state.anotacoes_filmes = dados.criar_ou_atualizar_anotacao(
                    id_escolhido,
                    filme_escolhido["titulo"],
                    nova_nota,
                    novo_comentario,
                )
                st.success("Anotacao salva com sucesso!")
                st.rerun()

        st.markdown("---")

        if len(st.session_state.anotacoes_filmes) == 0:
            st.info("Nenhuma anotacao salva ainda.")
        else:
            st.write("**Anotacoes cadastradas:**")
            for id_item, registro in st.session_state.anotacoes_filmes.items():
                comentario_exibicao = (
                    registro["comentario"] if registro["comentario"] else "(sem comentario)"
                )
                st.write(
                    f"- **{registro['titulo']}** | Nota pessoal: **{registro['nota_pessoal']}** | Comentario: {comentario_exibicao}"
                )
                if st.button("🗑️ Excluir anotacao", key=f"excluir_anot_{id_item}"):
                    st.session_state.anotacoes_filmes = dados.excluir_anotacao(id_item)
                    st.rerun()