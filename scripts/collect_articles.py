# ============================================================
# GenoTrend - Coleta de artigos científicos do PubMed
#
# Objetivo:
# Coletar artigos relacionados à genética por país e ano.
#
# Fonte:
# PubMed - API NCBI E-utilities
#
# Países:
# Estados Unidos, Brasil, Alemanha, China e África do Sul.
#
# Período configurado: 2015 a 2024
#
# Saída:
# data/articles.csv
#
# Formato: CSV delimitado por ponto e vírgula
# ============================================================


# ============================================================
# 1. IMPORTAÇÃO DAS BIBLIOTECAS
# ============================================================

import os                                       # Permite interagir com o sistema operacional.
import traceback                                # Permite rastrear e imprimir o histórico de erros do código
import re                                       # Permite utilizar expressões regulares para localizar padrões de texto.
import json                                     # Importa a biblioteca que interpreta respostas JSON.
import csv                                      # Importa a biblioteca para trabalhar com arquivos CSV (dados em tabela)
import time                                     # Permite manipular tempo, adicionar pausas e medir intervalos.
import ssl                                      # Fornece recursos de criptografia e conexões seguras para requisições.
import certifi                                  # Fornece certificados para validar conexões HTTPS.
import urllib.parse                             # Permite transformar parâmetros em um formato adequado para URLs.
import urllib.request                           # Permite fazer requisições HTTP para acessar a API do PubMed.
import xml.etree.ElementTree as ET              # Permite interpretar o XML retornado pelo PubMed.
import random                                   # Permite selecionar uma amostra aleatória de artigos.

from pathlib import Path                        # Path facilita a criação e a manipulação de caminhos de arquivos.
from datetime import datetime                   # datetime permite registrar a data em que os dados foram coletados.
from urllib.error import HTTPError, URLError    # Importa erros que podem ocorrer durante as requisições HTTP.

# ============================================================
# 2. CONFIGURAÇÕES 
# ============================================================


PASTA = Path("data")                                          # Cria a pasta onde os dados serão armazenados.
PASTA.mkdir(exist_ok=True)                                    # Cria a pasta caso ela ainda não exista
ARQUIVO = PASTA / "articles.csv"                              # Define o caminho do arquivo CSV consolidado.
ANO_INICIAL = 2015
ANO_FINAL = 2026
MAX_ARTIGOS_POR_ANO = 100  
SEMENTE_AMOSTRAGEM = 42
TAMANHO_PAGINA = 500
TAMANHO_LOTE = 100
BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
CONTEXTO_SSL = ssl.create_default_context(                     # Configura a validação dos certificados de segurança HTTPS.
    cafile=certifi.where()
)
CAMPOS = [
    "pmid",              # Identificador único do artigo no PubMed.
    "country_search",    # País utilizado na busca.
    "search_year",       # Ano pesquisado pelo programa.
    "publication_year",  # Ano de publicação extraído do registro.
    "title",             # Título do artigo.
    "abstract",          # Resumo do artigo.
    "mesh_terms",        # Termos de indexação MeSH.
    "affiliations",      # Afiliações institucionais dos autores.
    "pubmed_url",        # Link para consultar o artigo no PubMed.
    "collected_at",      # Data em que o registro foi coletado.
]
PAISES = {
    "United States": [
        '"United States"[Affiliation]',
        '"USA"[Affiliation]',
        '"U.S.A."[Affiliation]',
    ],
    "Brazil": [
        '"Brazil"[Affiliation]',
    ],
    "Germany": [
        '"Germany"[Affiliation]',
        '"Deutschland"[Affiliation]',
    ],
    "China": [
        '"China"[Affiliation]',
    ],
    "South Africa": [
        '"South Africa"[Affiliation]',
    ],
}

CONSULTA_GENETICA = """
(
    "genetics"[MeSH Terms]
    OR "genetic disease"[Title/Abstract]
    OR "genetic diseases"[Title/Abstract]
    OR "genetic disorder"[Title/Abstract]
    OR "genetic disorders"[Title/Abstract]
    OR "hereditary disease"[Title/Abstract]
    OR "hereditary diseases"[Title/Abstract]
)
"""
# Define os termos que caracterizam o tema de genética.
# [MeSH Terms] pesquisa termos controlados do PubMed.
# [Title/Abstract] pesquisa palavras no título ou resumo.

# ============================================================
# 3. FUNÇÃO PARA CONSULTAR A API
# ============================================================

def consultar_pubmed(endpoint, parametros, tentativas=5):
    # Define uma função que realiza uma requisição ao PubMed.
    # endpoint indica o serviço desejado.
    # parametros contém os dados enviados à API.
    # tentativas determina quantas vezes tentar em caso de erro.

    parametros = parametros.copy()
    # Copia os parâmetros para não modificar
    # o dicionário original recebido pela função.

    url = BASE_URL + endpoint + "?" + urllib.parse.urlencode(parametros)
    # Monta a URL completa

    for tentativa in range (tentativas):
        try:
            requisicao = urllib.request.Request(
                url, headers={"User-Agent": "GenoTrend/1.0"}
            )
            # Cria a requisição HTTP.
            # User-Agent identifica o programa que está fazendo a consulta.

            with urllib.request.urlopen(
                requisicao,
                context= CONTEXTO_SSL,
                timeout=60
            ) as resposta:
                # Abre a conexão HTTPS com validação SSL.
                # timeout=60 limita a espera por uma resposta a 60 segundos.

                conteudo = resposta.read()

            time.sleep(0.4)

            return conteudo
        
        except(HTTPError, URLError, TimeoutError, OSError) as erro:
            espera = 2 ** tentativa
            print(f"Erro na API: {erro}. ")
            print(f"Nova tentativa em {espera}s...")
            time.sleep(espera)

    raise RuntimeError(
        f"Falha ao consultar a API: {endpoint}"
    )

# ============================================================
# 4. PESQUISA POR PAÍS E ANO
# ============================================================

def montar_consultas(pais, ano):
    # Recebe o país e o ano que serão pesquisados.

    termos_pais = " OR ".join(PAISES[pais])
    # Junta as alternativas de identificação do país com OR.
    # Para os Estados Unidos, por exemplo, aceita três expressões.

    data_inicio = f"{ano}/01/01"
    data_fim = f"{ano}/12/31"
    filtro_data = (
        f'("{data_inicio}"[Date - Publication] : ' 
        f'"{data_fim}"[Date - Publication])'
    )
    # Cria um intervalo de datas de publicação para o PubMed.

    return (
        f"({CONSULTA_GENETICA}) "
        f"AND ({termos_pais}) "
        f"AND {filtro_data}"
    )
    # Combina as três condições:
    # 1. O artigo precisa corresponder à consulta de genética.
    # 2. Precisa corresponder aos termos de país.
    # 3. Precisa estar no intervalo de datas definido.

# ============================================================
# 5. ENCONTRAR OS IDENTIFICADORES DOS ARTIGOS
# ============================================================

def buscar_pmids(pais, ano):
    # Pesquisa os identificadores dos artigos de um país e ano.

    consulta = montar_consultas(pais, ano)

    conteudo = consultar_pubmed(
        "esearch.fcgi",            # Chama o serviço ESearch.
        {                
            "db": "pubmed",        # db indica que a base pesquisada é o PubMed.
            "term": consulta,      # term contém os critérios da pesquisa.
            "retmode": "json",     # retmode=json pede uma resposta em JSON.
            "retmax": 0,           # retmax=0 solicita a contagem sem listar os identificadores.
            "usehistory": "n",     # userhistory=n indica que não será usada a sessão de histórico.
        }
    )

    resultado = json.loads(conteudo.decode("utf-8"))
    # Converte os bytes recebidos em texto e depois em um dicionário Python.

    total = int(resultado["esearchresult"]["count"])
    print(f"Resultados encontrados: {total}")

    if total == 0:
        return []
    
    pmids = []

    for inicio in range(0, total, TAMANHO_PAGINA):
        # Percorre os resultados em páginas de até 500 IDs.
        # Isso permite pesquisar mais do que uma única página.

        pagina = consultar_pubmed(
            "esearch.fcgi",
            {
                "db": "pubmed",
                "term": consulta,
                "retmode": "json",
                "retmax": TAMANHO_PAGINA,
                "retstart": inicio,
            },
        )
        # Solicita uma página de resultados.
        # retstart indica a posição a partir da qual a busca continua.

        dados = json.loads(pagina.decode("utf-8"))
        ids = dados["esearchresult"].get("idlist", [])
        pmids.extend(ids)
         # Converte a resposta JSON da página em um dicionário e
         # adiciona os IDs encontrados à lista principal.

        print(f"  PMIDs recuperados: {len(pmids)}/{total}", end="\r",)
    print()

    pmids_unicos = list(dict.fromkeys(pmids))
    # Remove identificadores duplicados.

    quantidade = min(MAX_ARTIGOS_POR_ANO, len(pmids_unicos))

    semente = (
        SEMENTE_AMOSTRAGEM
        + int(ano)
        + sum(ord(letra) for letra in pais)
    )
    # Cria uma semente específica para cada país e ano.
    # Isso permite repetir a coleta e obter a mesma amostra.

    gerador = random.Random(semente)
    # Seleciona aleatoriamente até 100 artigos.

    amostra = gerador.sample(
        pmids_unicos,
        quantidade
    )

    print(f"Artigos selecionados para download: {len(amostra)}")

    return amostra

# ============================================================
# 6. LEITURA DOS DADOS RETORNADOS PELO PUBMED
# ============================================================

def texto(elemento):
    # Define uma função auxiliar para extrair texto de um elemento XML.

    if elemento is None:
        return ""
    # Verifica se o elemento não existe no XML.
    # Se sim, devolve um texto vazio em vez de gerar erro.
    
    return " ".join(parte.strip()
                    for parte in elemento.itertext()
                    if parte.strip()
                )
    # Extrai os textos internos do elemento.

def extrair_ano_publicacao(artigo):
    # Tenta identificar o ano de publicação do artigo.

    pub_date = artigo.find(".//JournalIssue/PubDate")
    # Procura a data associada ao fascículo da revista.

    if pub_date is not None:
        ano = texto(pub_date.find("Year"))
        if ano.isdigit():
            return ano

        data_medline = texto(pub_date.find("MedlineDate"))
        # Algumas publicações registram a data como texto livre.

        correspondencia = re.search(r"\b(19|20)\d{2}\b", data_medline)
        if correspondencia:
            return correspondencia.group(0)
        # Procura um ano de quatro dígitos iniciado por 19 ou 20.
        
    article_date = artigo.find(".//ArticleDate/Year")
    # Se não encontrou o ano anterior, procura a data eletrônica.

    ano = texto(article_date)
    if ano.isdigit():
        return ano

    for data in artigo.findall(".//PubmedData/History/PubMedPubDate"):
        # Procura outras datas registradas no histórico do PubMed.

        ano = texto(data.find("Year"))
        if ano.isdigit():
            return ano
        
    return ""
    # Se não encontrou um ano, devolve texto vazio. 

# ============================================================
# 7. EXTRACAO DOS CAMPOS DE CADA ARTIGO
# ============================================================

def extrair_artigos(xml_conteudo, pais, ano_busca):
    # Recebe o XML, o país pesquisado e o ano da pesquisa
    # para extrair os campos de cada artigo.

    raiz = ET.fromstring(xml_conteudo)
    # Converte o XML recebido em uma estrutura que o Python consegue percorrer.

    artigos = []

    for registro in raiz.findall(".//PubmedArticle"):
        # Percorre cada artigo presente no XML.

        artigo = registro.find("./MedlineCitation/Article")       
        # Localiza a parte do XML que contém os dados bibliográficos.

        if artigo is None:
            continue

        pmid = texto(registro.find("./MedlineCitation/PMID"))
        titulo = texto (artigo.find("./ArticleTitle"))

        resumo_partes = []

        for parte in artigo.findall("./Abstract/AbstractText"):
            # Percorre as partes do resumo.

            conteudo = texto(parte)

            if conteudo:
                rotulo = parte.attrib.get("Label", "")
                if rotulo:
                    resumo_partes.append(f"{rotulo}: {conteudo}")
                else:
                    resumo_partes.append(conteudo)
            # Obtém um possível rótulo, como BACKGROUND ou METHODS
            # e junta o rótulo ao texto correspondente.

        resumo = " ".join(resumo_partes)
        # Junta todas as partes em um único resumo.

        termos_mesh = []
        for descritor in registro.findall( "./MedlineCitation/MeshHeadingList/MeshHeading/DescriptorName"):
            termo = texto(descritor)
            if termo:
                termos_mesh.append(termo)
        # Percorre os descritores MeSH do artigo e armazena.

        afiliacoes = []
        for afiliacao in artigo.findall( ".//Author/AffiliationInfo/Affiliation"):
            valor = texto(afiliacao)
            if valor:
                afiliacoes.append(valor)
        # Percorre as afiliações encontradas nos autores e armazena.

        for afiliacao in registro.findall( ".//InvestigatorList/Investigator/AffiliationInfo/Affiliation"):
            valor = texto(afiliacao)
            if valor:
                afiliacoes.append(valor)
        # Também procura afiliações de investigadores,
        # quando esses dados estão disponíveis e armazena.

        artigos.append({
            "pmid": pmid,
            "country_search": pais,
            "search_year": ano_busca,
            "publication_year": extrair_ano_publicacao(registro),
            "title": titulo,
            "abstract": resumo,
            "mesh_terms": " | ".join(dict.fromkeys(termos_mesh)),
            "affiliations": " | ".join(dict.fromkeys(afiliacoes)),
            "pubmed_url": (
                f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
                if pmid else ""
            ),
            "collected_at": datetime.now().date().isoformat(),
        })
        # Cria um dicionário com os campos do artigo.

    return artigos

# ============================================================
# 8. DOWNLOAd DOS ARTIGOS EM LOTES
# ============================================================

def baixar_artigos(pmids, pais, ano):
    # Recebe a lista de PMIDs, o país e o ano da busca
    # para baixar os artigos em lotes.

    todos = []
    # Lista para armazenar os artigos baixados.

    for inicio in range(0, len(pmids), TAMANHO_LOTE):
        lote = pmids[inicio:inicio + TAMANHO_LOTE]
       # Divide os identificadores em lotes de até 100
       # e seleciona o lote atual de identificadores.
    
        xml_conteudo = consultar_pubmed(
            "efetch.fcgi",
            {
                "db": "pubmed",
                "id": ",".join(lote),
                "retmode": "xml",
            }
        )
        # Usa EFetch para baixar os registros completos em XML.
        # Os PMIDs do lote são enviados separados por vírgulas.
    
        artigos = extrair_artigos(xml_conteudo, pais, ano,)
        todos.extend(artigos)
        # Converte o XML em uma lista de dicionários e
        # acrescenta os artigos encontrados à lista geral.

        print(f"  Artigos baixados: {min(inicio + len(lote), len(pmids))}/{len(pmids)}",end="\r",)
    print()

    return todos

# ============================================================
# 9. SALVAMENTO DOS DADOS EM CSV
# ============================================================

def carregar_chaves_existentes():
    # Função para identificar registros que já estão no CSV.

    chaves = set()
    if not ARQUIVO.exists():
        return chaves

    with open(
        ARQUIVO, "r", newline="", encoding="utf-8-sig",
    ) as arquivo:
        leitor = csv.DictReader(arquivo, delimiter=";")
        # Abre o CSV para leitur e lê cada linha 
        # como um dicionário.

        for linha in leitor:
            chaves.add((
                linha.get("pmid", ""),
                linha.get("country_search", ""),
                linha.get("search_year", ""),
            ))
            # Percorre as linhas existentes e guarda
            # a combinação de identificador, país e ano.
    return chaves

def salvar_artigos(artigos):
    # Recebe uma lista de artigos para adicionar ao CSV.

    if not artigos:
        return 0

    PASTA.mkdir(parents=True, exist_ok=True)
    chaves = carregar_chaves_existentes()
    novos = []

    for artigo in artigos:
        chave = (
            artigo["pmid"],
            artigo["country_search"],
            artigo["search_year"],
        )
        # Cria a combinação que identifica esse registro na coleta.

        if artigo["pmid"] and chave not in chaves:
            novos.append(artigo)
            chaves.add(chave)
            # Verifica se o registro PMID e a combinação
            # já estão noo arquivo. Se não, adiciona.

    if not novos:
        return 0

    PASTA.mkdir(parents=True, exist_ok=True)
    arquivo_existe = ARQUIVO.exists()

    with open(
        ARQUIVO, "a", newline="", encoding="utf-8-sig"
    ) as arquivo:
        escritor = csv.DictWriter(
            arquivo,
            fieldnames=CAMPOS,
            delimiter=";",
            extrasaction="ignore",
        )
        # Abre o arquivo no modo de acréscimo, sem apagar o conteúdo,
        # e configura o gravador de dicionários para CSV. 

        if not arquivo_existe or ARQUIVO.stat().st_size == 0:   
            escritor.writeheader()
        # Cria o cabeçalho apenas quando o arquivo é novo ou vazio.

        escritor.writerows(novos)

    return len(novos)
    # Informa quantos registros foram adicionados.

# ============================================================
# 10. FUNÇÃO PRINCIPAL
# ============================================================

def main():

    PASTA.mkdir(parents=True, exist_ok=True)
    # Garante que a pasta de dados exista.

    print("="*60)
    print("GENOTREND - COLETA DE ARTIGOS DO PUBMED")
    print("="*60)
    print(f"Periodo: {ANO_INICIAL}-{ANO_FINAL}")
    print(f"Arquivo: {ARQUIVO.resolve()}")
    print()


    total_novos = 0
    for pais in PAISES:
        # Percorre todos os países definidos na configuração.

        print(f"\nPAIS: {pais}")

        for ano in range(ANO_INICIAL, ANO_FINAL + 1):
            print(f"\nAno: {ano}")

            try:
                # Tratamento de possíveis erros

                pmids = buscar_pmids(pais, ano)

                if not pmids:
                    print("Nenhum resultado encontrado.")
                    continue

                artigos = baixar_artigos(pmids, pais, ano,)
                # Baixa e extrai os detalhes dos artigos encontrados.

                novos = salvar_artigos(artigos)
                # Salva os registros que ainda não estavam no CSV.

                total_novos += novos
    
                print(f"Registros recebidos: {len(artigos)}")
                print(f"Novos registros salvos: {novos}")

            except Exception as erro:
                print(f"\nERRO em {pais}, {ano}: {erro}")
                traceback.print_exc()
                print("A coleta continuara no proximo ano. Execute novamente depois para retomar.")
                continue
            
    print("="*60)
    print("COLETA FINALIZADA")
    print(f"Novos registros adicionados: {total_novos}")
    print(f"Arquivo: {ARQUIVO.resolve()}")
    print("="*60)


if __name__ == "__main__":
    main()