import csv
import random
import time
import requests

# Buscas por ruas/avenidas comuns nas principais capitais para coletar centenas de CEPs reais
BUSCAS = [
    ("ES", "Vitoria", "Rua"),
    ("ES", "Vitoria", "Avenida"),
    ("ES", "Vila Velha", "Rua"),
    ("ES", "Serra", "Rua"),
    ("ES", "Cariacica", "Rua"),
    ("SP", "Sao Paulo", "Avenida Paulista"),
    ("SP", "Sao Paulo", "Rua Augusta"),
    ("SP", "Sao Paulo", "Avenida Brasil"),
    ("SP", "Sao Paulo", "Rua Vergueiro"),
    ("RJ", "Rio de Janeiro", "Avenida Atlantica"),
    ("RJ", "Rio de Janeiro", "Rua Voluntarios"),
    ("RJ", "Rio de Janeiro", "Avenida Rio Branco"),
    ("MG", "Belo Horizonte", "Avenida Afonso Pena"),
    ("MG", "Belo Horizonte", "Rua da Bahia"),
    ("PR", "Curitiba", "Rua XV"),
    ("PR", "Curitiba", "Avenida Sete"),
    ("RS", "Porto Alegre", "Avenida Borges"),
    ("BA", "Salvador", "Avenida Sete"),
    ("PE", "Recife", "Avenida Boa Viagem"),
    ("CE", "Fortaleza", "Avenida Beira Mar"),
    ("DF", "Brasilia", "Quadra"),
    ("SC", "Florianopolis", "Avenida Beira"),
    ("GO", "Goiania", "Avenida Goias"),
    ("AM", "Manaus", "Avenida Eduardo"),
    ("PA", "Belem", "Avenida Nazare"),
]

COMPLEMENTOS = [
    "",
    "Apt 101",
    "Apt 202",
    "Bloco B",
    "Sala 305",
    "Loja 01",
    "Casa 2",
    "Andar 4",
]
META = 1000

ceps_coletados = {}

print(f"Coletando até {META} CEPs reais na API ViaCEP...")

for uf, cidade, logradouro in BUSCAS:
    if len(ceps_coletados) >= META:
        break

    url = f"https://viacep.com.br{uf}/{cidade}/{logradouro}/json/"
    try:
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            resultados = resp.json()
            for item in resultados:
                cep = item.get("cep")
                if cep and cep not in ceps_coletados:
                    ceps_coletados[cep] = {
                        "cep": cep,
                        "numero": str(random.randint(10, 2500)),
                        "complemento": random.choice(COMPLEMENTOS),
                    }
                    if len(ceps_coletados) >= META:
                        break
            print(
                f"{cidade}/{uf} ({logradouro}): total acumulado = {len(ceps_coletados)} CEPs"
            )
    except requests.exceptions.RequestException:
        print(f"Falha ao consultar {cidade}/{uf}")

    time.sleep(0.5)

# Salva no arquivo entrada.csv
with open("entrada.csv", "w", newline="", encoding="utf-8-sig") as f:
    escritor = csv.DictWriter(
        f, fieldnames=["cep", "numero", "complemento"], delimiter=";"
    )
    escritor.writeheader()
    escritor.writerows(ceps_coletados.values())

print(
    f"\nConcluído! Arquivo 'entrada.csv' gerado com {len(ceps_coletados)} CEPs reais."
)
