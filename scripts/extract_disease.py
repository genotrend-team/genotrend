
# ============================================================
# GENOTREND — EXTRAÇÃO INICIAL DE DOENÇAS GENÉTICAS
# Arquivo: extrair_doencas.py
#
# OBJETIVO:
# Ler os artigos coletados no PubMed e procurar doenças
# genéticas conhecidas nos termos MeSH, nos títulos e nos
# resumos dos artigos.
#
# ENTRADA:
# data/articles.csv
#
# SAÍDAS:
# data/article_diseases.csv
# data/articles_without_detected_disease.csv
#
# IMPORTANTE:
# Esta é uma primeira versão baseada em um dicionário de
# doenças e seus nomes alternativos. Ela não identifica
# automaticamente todas as doenças existentes.
# Os resultados precisam ser validados antes de serem
# usados em análises científicas.
# ============================================================

# ------------------------------------------------------------
# 1. IMPORTAÇÃO DAS BIBLIOTECAS
# ------------------------------------------------------------

import csv                         # Importa a biblioteca para trabalhar com arquivos CSV (dados em tabela)
import re                          # Permite utilizar expressões regulares para localizar padrões de texto.
import unicodedata                 # Permite manipular dados de caracteres Unicode e normalizar textos.

from pathlib import Path           # Path facilita a criação e a manipulação de caminhos de arquivos.

# ------------------------------------------------------------
# 2. CONFIGURAÇÃO DOS ARQUIVOS
# ------------------------------------------------------------

PASTA_DADOS = Path("data")
PASTA_DADOS.mkdir(parents=True, exist_ok=True)
ARQUIVO_ENTRADA = PASTA_DADOS/"articles.csv"
ARQUIVO_DOENCAS = PASTA_DADOS/"articles_diseases.csv"
ARQUIVO_SEM_DOENCA = PASTA_DADOS/"articles_without_diseases.csv"

CAMPOS_DOENCAS = [
    "pmid",
    "country_search",
    "search_year",
    "publication_year",
    "disease",
    "detection_source",
    "title",
    "pubmed_url",
]

CAMPOS_SEM_DOENCA = [
    "pmid",
    "country_search",
    "search_year",
    "publication_year",
    "title",
    "pubmed_url",
]

# ------------------------------------------------------------
# 3. DICIONÁRIO DE DOENÇAS E NOMES ALTERNATIVOS
# ------------------------------------------------------------
# Os valores são nomes alternativos, abreviações ou expressões
# em inglês que podem aparecer nos artigos científicos.

DOENCAS = {
    "Fibrose cística": [
        "cystic fibrosis",
    ],

    "Doença de Huntington": [
        "huntington disease",
        "huntington's disease",
    ],

    "Síndrome de Down": [
        "down syndrome",
        "trisomy 21",
    ],

    "Anemia falciforme": [
        "sickle cell disease",
        "sickle cell anemia",
        "sickle cell anaemia",
    ],

    "Hemofilia": [
        "hemophilia",
        "haemophilia",
    ],

    "Distrofia muscular de Duchenne": [
        "duchenne muscular dystrophy",
    ],

    "Atrofia muscular espinhal": [
        "spinal muscular atrophy",
    ],

    "Síndrome do X frágil": [
        "fragile x syndrome",
    ],

    "Fenilcetonúria": [
        "phenylketonuria",
        "phenylketonuria disease",
    ],

    "Doença de Tay-Sachs": [
        "tay-sachs disease",
        "tay sachs disease",
    ],

    "Síndrome de Marfan": [
        "marfan syndrome",
    ],

    "Síndrome de Ehlers-Danlos": [
        "ehlers-danlos syndrome",
        "ehlers danlos syndrome",
    ],

    "Talassemia": [
        "thalassemia",
        "thalassaemia",
        "beta thalassemia",
        "alpha thalassemia",
    ],

    "Doença de Wilson": [
        "wilson disease",
        "wilson's disease",
    ],

    "Doença renal policística": [
        "polycystic kidney disease",
        "autosomal dominant polycystic kidney disease",
        "autosomal recessive polycystic kidney disease",
    ],

    "Neurofibromatose": [
        "neurofibromatosis",
        "neurofibromatosis type 1",
        "neurofibromatosis type 2",
    ],

    "Esclerose tuberosa": [
        "tuberous sclerosis",
    ],

    "Doença de Gaucher": [
        "gaucher disease",
    ],

    "Doença de Fabry": [
        "fabry disease",
    ],

    "Doença de Pompe": [
        "pompe disease",
    ],

    "Síndrome de Rett": [
        "rett syndrome",
    ],

    "Síndrome de Angelman": [
        "angelman syndrome",
    ],

    "Síndrome de Prader-Willi": [
        "prader-willi syndrome",
        "prader willi syndrome",
    ],

    "Retinoblastoma hereditário": [
        "hereditary retinoblastoma",
        "familial retinoblastoma",
    ],

    "Retinoblastoma": [
        "retinoblastoma",
    ],

    "Câncer hereditário de mama e ovário": [
        "hereditary breast and ovarian cancer",
        "hereditary breast ovarian cancer",
    ],

    "Câncer de mama associado ao BRCA": [
        "brca1",
        "brca2",
        "brca-associated breast cancer",
    ],

    "Síndrome de Lynch": [
        "lynch syndrome",
        "hereditary nonpolyposis colorectal cancer",
    ],

    "Polipose adenomatosa familiar": [
        "familial adenomatous polyposis",
    ],

    "Esclerose lateral amiotrófica familiar": [
        "familial amyotrophic lateral sclerosis",
        "familial als",
    ],

    "Doença de Charcot-Marie-Tooth": [
        "charcot-marie-tooth disease",
        "charcot marie tooth disease",
    ],

    "Osteogênese imperfeita": [
        "osteogenesis imperfecta",
    ],

    "Acondroplasia": [
        "achondroplasia",
    ],

    "Albinismo": [
        "albinism",
    ],

    "Doença de Huntington juvenil": [
        "juvenile huntington disease",
        "juvenile huntington's disease",
    ],

    "Síndrome de Noonan": [
        "noonan syndrome",
    ],

    "Síndrome de Williams": [
        "williams syndrome",
    ],

    "Síndrome de DiGeorge": [
        "digeorge syndrome",
        "22q11.2 deletion syndrome",
    ],

    "Síndrome de Klinefelter": [
        "klinefelter syndrome",
    ],

    "Síndrome de Turner": [
        "turner syndrome",
    ],

    "Doença de células falciformes": [
        "sickle cell disorders",
    ],
}

# ------------------------------------------------------------
# 4. PADRONIZAÇÃO DO TEXTO
# ------------------------------------------------------------

def normalizar_texto(texto):
    # Prepara o texto para facilitar a comparação
    # de textos com pequenas diferenças:
    #
    # - transforma letras maiúsculas em minúsculas;
    # - remove diferenças de acentuação;
    # - substitui pontuação por espaços;
    # - elimina espaços repetidos.

    if texto is None:
        texto = ""
    elif not isinstance(texto, str):
        texto = str(texto)
    # Garante que o valor recebido seja uma string
    
    texto = str(texto or "")
    texto = texto.lower()

    texto = unicodedata.normalize("NFKD", texto)  
    # Separa letras de seus sinais de acentuação.
    
    texto = "".join(
        caractere
        for caractere in texto
        if not unicodedata.combining(caractere)
    )
    # Remove os sinais de acentuação.

    texto = re.sub(r"[^\w\s]", " ", texto)
    texto = re.sub(r"\s+", " ", texto).strip()
    # Mantém letras e números e transforma pontuação em espaços.

    return texto

# ------------------------------------------------------------
# 5. PREPARAÇÃO DO DICIONÁRIO PARA A BUSCA
# ------------------------------------------------------------

def preparar_dicionario():
    # Normaliza todos os nomes das doenças e seus sinônimos.

    dicionario_preparado = {}

    for nome_doenca, sinonimos in DOENCAS.items():
        todos_os_termos = [nome_doenca] + sinonimos

        termos_normalizados = {
            normalizar_texto(termo)
            for termo in todos_os_termos
            if normalizar_texto(termo)
        }

        dicionario_preparado[nome_doenca] = termos_normalizados

    return dicionario_preparado

DICIONARIO_PREPARADO = preparar_dicionario()

# ------------------------------------------------------------
# 6. VERIFICAR SE UM TERMO APARECE NO TEXTO
# ------------------------------------------------------------

def termo_encontrado(termo, texto_normalizado):
    # Verifica se o nome de uma doença aparece no texto.

    if not termo:
        return False

    padrao = r"\b" + re.escape(termo) + r"\b"
    # Adiciona limites de palavra à expressão de busca.

    return re.search(padrao, texto_normalizado) is not None

# ------------------------------------------------------------
# 7. IDENTIFICAR DOENÇAS EM UM ARTIGO
# ------------------------------------------------------------

def identificar_doencas(artigo):
    # Procura doenças no registro de um artigo
    # e registra a doença encontrada e a fonte em que
    # ela apareceu.
    #
    # Fontes examinadas:
    # 1. Termos MeSH.
    # 2. Título.
    # 3. Resumo.

    mesh = artigo.get("mesh_terms", "")
    titulo = artigo.get("title", "")
    resumo = artigo.get("abstract", "")

    mesh_normalizado = normalizar_texto(mesh)
    titulo_normalizado = normalizar_texto(titulo)
    resumo_normalizado = normalizar_texto(resumo)

    texto_completo = (titulo_normalizado + " " + resumo_normalizado).strip()

    resultados = []

    for nome_doenca, termos in DICIONARIO_PREPARADO.items():
        fontes = []

        if any(
            termo_encontrado(termo, mesh_normalizado)
            for termo in termos
        ):
            fontes.append("MeSH")

        if any(
            termo_encontrado(termo, titulo_normalizado)
            for termo in termos
        ):
            fontes.append("Título")

        if any(
            termo_encontrado(termo, resumo_normalizado)
            for termo in termos
        ):
            fontes.append("Resumo")

        if fontes:
            resultados.append({
                "disease": nome_doenca,
                "detection_source": " | ".join(fontes),
            })

    return resultados

# ------------------------------------------------------------
# 8. FUNÇÃO PRINCIPAL
# ------------------------------------------------------------

def main():
    #Coordena a execução do programa:
    #
    # - verifica se o arquivo de entrada existe;
    # - lê os artigos;
    # - identifica as doenças;
    # - salva os resultados;
    # - apresenta um resumo da execução.

    if not ARQUIVO_ENTRADA.exists():
        print("ERRO: o arquivo de artigos não foi encontrado.")
        print(f"Arquivo esperado: {ARQUIVO_ENTRADA}")
        print("Verifique se a coleta do PubMed já gerou o CSV.")
        return

    print("=" * 60)
    print("GENOTREND — EXTRAÇÃO DE DOENÇAS")
    print("=" * 60)

    linhas_doencas = []
    artigos_sem_doenca = []
    total_artigos = 0

    with open(
        ARQUIVO_ENTRADA, "r", newline="", encoding="utf-8-sig"
    ) as arquivo:
        
        TOTAL_ARTIGOS = sum(1 for _ in csv.DictReader(arquivo, delimiter=";"))

        arquivo.seek(0) 
        # Volta ao início do arquivo

        leitor = csv.DictReader(arquivo, delimiter=";")

        colunas_obrigatorias = {
            "pmid",
            "country_search",
            "search_year",
            "publication_year",
            "title",
            "abstract",
            "mesh_terms",
            "pubmed_url",
        }

        colunas_encontradas = set(leitor.fieldnames or [])
        colunas_faltantes = (colunas_obrigatorias - colunas_encontradas)

        if colunas_faltantes:
            print("ERRO: faltam colunas no arquivo de entrada:")
            for coluna in sorted(colunas_faltantes):
                print(f" - {coluna}")
            return
        # Confere se o arquivo tem as colunas necessárias.

        for artigo in leitor:
            total_artigos += 1
            doencas_encontradas = identificar_doencas(artigo)
 
            if doencas_encontradas:
                for resultado in doencas_encontradas:
                    linhas_doencas.append({
                        "pmid": artigo.get("pmid", ""),
                        "country_search": artigo.get("country_search", ""),
                        "search_year": artigo.get("search_year", ""),
                        "publication_year": artigo.get("publication_year", ""),
                        "disease": resultado["disease"],
                        "detection_source": resultado["detection_source"],
                        "title": artigo.get("title", ""),
                        "pubmed_url": artigo.get("pubmed_url", ""),
                    })
 
            else:
                artigos_sem_doenca.append({
                    "pmid": artigo.get("pmid", ""),
                    "country_search": artigo.get("country_search", ""),
                    "search_year": artigo.get("search_year", ""),
                    "publication_year": artigo.get("publication_year", ""),
                    "title": artigo.get("title", ""),
                    "pubmed_url": artigo.get("pubmed_url", ""),
                })
 
            if total_artigos % 100 == 0:
                print(f"\rArtigos Analisados: {total_artigos}/{TOTAL_ARTIGOS}", end="", flush=True)

    # Lê o CSV usando ponto e vírgula como separador
    # e percorre cada artigo, procurando doenças.


    with open(
        ARQUIVO_DOENCAS, "w", newline="", encoding="utf-8-sig",
    ) as arquivo:

        escritor = csv.DictWriter(
            arquivo,
            fieldnames=CAMPOS_DOENCAS,
            delimiter=";",
        )

        escritor.writeheader()
        escritor.writerows(linhas_doencas)
    # Grava o arquivo de doenças.

    with open(
            ARQUIVO_SEM_DOENCA, "w", newline="", encoding="utf-8-sig",
        ) as arquivo:
    
            escritor = csv.DictWriter(
                arquivo,
                fieldnames=CAMPOS_SEM_DOENCA,
                delimiter=";",
            )
    
            escritor.writeheader()
            escritor.writerows(artigos_sem_doenca)
    # Grava o arquivo de doenças.

    pmids_com_doencas = {
        linha["pmid"]
        for linha in linhas_doencas
        if linha["pmid"]
    }

    print("\n" + "-" * 60)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 60)

    print(f"Registros de artigos analisados: {total_artigos}")
    print(f"Associações artigo-doença: {len(linhas_doencas)}")
    print(f"PMIDs distintos com doença identificada: {len(pmids_com_doencas)}")
    print(f"Registros sem doença reconhecida: {len(artigos_sem_doenca)}")
    print("-"*60)

    print("\nArquivos gerados:")
    print(f"- {ARQUIVO_DOENCAS}")
    print(f"- {ARQUIVO_SEM_DOENCA}")


if __name__ == "__main__":
    main()
