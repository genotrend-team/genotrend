from genotrend.data_loader import load_data, validate
df = load_data('data/raw/genetic_publications.csv')

erros = validate(df)
print("Lista de erros encontrados:", erros)

if len(erros) == 0:
    print("Sucesso: O CSV passou na validação")
else:
    print("Atenção: Foram encontrados problemas no CSV")