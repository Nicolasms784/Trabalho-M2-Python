import csv
import json
import os
import unicodedata

CAMINHO_FILMES = "tmdb_2000_filmes.csv"
CAMINHO_ANOTACOES = "anotacoes_filmes.json"

MAPA_GENEROS = {
    "28": "Acao",
    "12": "Aventura",
    "16": "Animacao",
    "35": "Comedia",
    "80": "Crime",
    "99": "Documentario",
    "18": "Drama",
    "10751": "Familia",
    "14": "Fantasia",
    "36": "Historia",
    "27": "Terror",
    "10402": "Musica",
    "9648": "Misterio",
    "10749": "Romance",
    "878": "Ficcao Cientifica",
    "10770": "Cinema TV",
    "53": "Suspense",
    "10752": "Guerra",
    "37": "Faroeste",
}


class FilmeItem:
    def __init__(self, dados_filme):
        self.id = dados_filme["id"]
        self.titulo = dados_filme["titulo"]
        self.ano = dados_filme["ano"]
        self.nota = dados_filme["nota"]
        self.popularidade = dados_filme["popularidade"]
        self.generos = dados_filme["generos"]
        self.sinopse = dados_filme["sinopse"]
        self.caminho_poster = dados_filme["caminho_poster"]

    def resumo_curto(self):
        ano_texto = self.ano if self.ano > 0 else "Ano desc."
        return f"{self.titulo} ({ano_texto}) - Nota: {self.nota}"

    def tem_genero(self, genero_alvo):
        if genero_alvo == "Todos":
            return True
        return genero_alvo.lower() in self.generos.lower()

    def __str__(self):
        return f"{self.titulo} [{self.generos}] - {self.nota}/10"


def ler_filmes(caminho=CAMINHO_FILMES):
    if not os.path.exists(caminho):
        return []
    filmes = []
    with open(caminho, encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            filmes.append(linha)
    return filmes


def converter_numero(texto):
    if not texto:
        return 0.0
    try:
        return float(texto)
    except ValueError:
        return 0.0


def converter_ano(texto):
    if not texto or len(texto) < 4:
        return 0
    try:
        return int(texto[:4])
    except ValueError:
        return 0


def converter_generos(texto_ids):
    if not texto_ids:
        return "Desconhecido"

    texto_limpo = texto_ids.replace("[", "").replace("]", "").replace(" ", "")
    if not texto_limpo:
        return "Desconhecido"

    ids_lista = texto_limpo.split(",")
    nomes = []
    for id_g in ids_lista:
        if id_g in MAPA_GENEROS:
            nomes.append(MAPA_GENEROS[id_g])

    if len(nomes) == 0:
        return "Desconhecido"
    return ", ".join(nomes)


def remover_acentos(texto):
    if not texto:
        return ""
    normalizado = unicodedata.normalize("NFD", texto)
    apenas_letras = []
    for caractere in normalizado:
        if unicodedata.category(caractere) != "Mn":
            apenas_letras.append(caractere)
    return "".join(apenas_letras)


def preparar_sinopse(valor_sinopse):
    if valor_sinopse is None:
        return "Sem sinopse disponivel."
    texto = str(valor_sinopse).strip()
    if texto == "" or texto.lower() == "nan":
        return "Sem sinopse disponivel."
    return texto


def preparar_filmes(linhas):
    filmes = []
    for indice in range(len(linhas)):
        linha = linhas[indice]
        id_original = str(linha.get("id", "")).strip()
        if not id_original:
            id_original = f"filme_{indice}"

        titulo_original = linha.get("title", "Sem Titulo")

        filme = {
            "id": id_original,
            "titulo": titulo_original,
            "titulo_busca": remover_acentos(titulo_original).lower(),
            "ano": converter_ano(linha.get("release_date", "")),
            "nota": converter_numero(linha.get("vote_average", 0)),
            "popularidade": converter_numero(linha.get("popularity", 0)),
            "generos": converter_generos(linha.get("genre_ids", "")),
            "sinopse": preparar_sinopse(linha.get("overview", "")),
            "caminho_poster": linha.get("poster_path", ""),
        }
        filmes.append(filme)
    return filmes


def carregar_filmes(caminho=CAMINHO_FILMES):
    return preparar_filmes(ler_filmes(caminho))


def ler_anotacoes(caminho=CAMINHO_ANOTACOES):
    try:
        with open(caminho, "r", encoding="utf-8") as arquivo:
            conteudo = json.load(arquivo)
            if isinstance(conteudo, dict):
                return conteudo
            return {}
    except FileNotFoundError:
        return {}


def salvar_anotacoes(anotacoes, caminho=CAMINHO_ANOTACOES):
    with open(caminho, "w", encoding="utf-8") as arquivo:
        json.dump(anotacoes, arquivo, ensure_ascii=False, indent=2)


def criar_ou_atualizar_anotacao(
    id_filme, titulo_filme, nota_pessoal, comentario, caminho=CAMINHO_ANOTACOES
):
    anotacoes = ler_anotacoes(caminho)
    registro = {
        "titulo": titulo_filme,
        "nota_pessoal": float(nota_pessoal),
        "comentario": comentario.strip(),
    }
    if id_filme in anotacoes:
        anotacoes[id_filme].update(registro)
    else:
        anotacoes[id_filme] = registro
    salvar_anotacoes(anotacoes, caminho)
    return anotacoes


def excluir_anotacao(id_filme, caminho=CAMINHO_ANOTACOES):
    anotacoes = ler_anotacoes(caminho)
    if id_filme in anotacoes:
        del anotacoes[id_filme]
        salvar_anotacoes(anotacoes, caminho)
    return anotacoes


if __name__ == "__main__":
    dados_brutos = ler_filmes()
    print("Total de linhas lidas:", len(dados_brutos))
    if len(dados_brutos) > 0:
        primeiro_item = FilmeItem(carregar_filmes()[0])
        print("Primeiro filme preparado:", str(primeiro_item))