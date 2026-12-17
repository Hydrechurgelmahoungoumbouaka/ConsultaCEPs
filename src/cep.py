import csv
import json
import os
import requests
import time

# Constantes com os nomes dos arquivos e as colunas desejadas no CSV
ARQUIVO_JSON = "cep.json"
ARQUIVO_CSV = "cep.csv"
ARQUIVO_ENTRADA = "entrada.csv"
COLUNAS_CSV = [
    "cep",
    "logradouro",
    "numero",
    "complemento",
    "bairro",
    "localidade",
    "uf",
]


def carregar_historico():
    """Lê o arquivo JSON existente e retorna os dados em formato de lista."""
    # Verifica se o arquivo JSON já existe na pasta antes de tentar abrir
    if os.path.exists(ARQUIVO_JSON):
        with open(ARQUIVO_JSON, "r", encoding="utf-8") as arquivo:
            try:
                dados = json.load(arquivo)
                # Garante que o retorno seja sempre uma lista, mesmo que haja só 1 objeto
                return dados if isinstance(dados, list) else [dados]
            except json.JSONDecodeError:
                # Se o arquivo estiver vazio ou corrompido, retorna uma lista vazia sem quebrar o código
                return []
    # Se o arquivo ainda não existir, inicia com uma lista vazia
    return []


def reescrever_arquivos(historico):
    """Sobrescreve os arquivos JSON e CSV com a lista atualizada de endereços."""
    # 1. Atualiza o arquivo JSON completo
    with open(ARQUIVO_JSON, "w", encoding="utf-8") as f_json:
        # indent=4 deixa o arquivo formatado; ensure_ascii=False preserva acentos (ex: Vitória)
        json.dump(historico, f_json, indent=4, ensure_ascii=False)

    # 2. Atualiza o arquivo CSV completo (fora do bloco 'with' anterior para fechar o JSON antes)
    # newline="" evita linhas em branco extras entre os registros no Windows
    # encoding="utf-8-sig" garante que o Excel abra os acentos corretamente
    with open(ARQUIVO_CSV, "w", newline="", encoding="utf-8-sig") as f_csv:
        escritor = csv.DictWriter(
            f_csv,
            fieldnames=COLUNAS_CSV,
            delimiter=";",  # Ponto e vírgula é o padrão do Excel em português
            extrasaction="ignore",  # Ignora campos do JSON que não estão na lista COLUNAS_CSV
        )
        escritor.writeheader()  # Escreve a primeira linha com os nomes das colunas
        escritor.writerows(
            historico
        )  # Escreve todos os endereços da lista de uma só vez


def cadastrar_cep(historico):
    """Consulta um CEP na API ViaCEP, solicita número/complemento e salva nos arquivos."""
    # 1. Entrada e limpeza do CEP (remove traços, pontos e espaços nas pontas)
    cep = input("\nInforme o CEP: ")
    cep_limpo = cep.replace("-", "").replace(".", "").strip()

    # 2. Validação: garante que restaram exatamente 8 dígitos numéricos
    if len(cep_limpo) != 8 or not cep_limpo.isdigit():
        print("Erro: O CEP deve conter exatamente 8 dígitos numéricos.")
        return

    # 3. Verifica se o CEP já está salvo no histórico para evitar duplicidade acidental
    cep_formatado = f"{cep_limpo[:5]}-{cep_limpo[5:]}"
    for item in historico:
        if item.get("cep") == cep_formatado:
            print(
                f"Aviso: O CEP {cep_formatado} ({item.get('logradouro')}) já está cadastrado!"
            )
            opcao = (
                input("Deseja cadastrar mesmo assim (ex: outro número)? (s/n): ")
                .lower()
                .strip()
            )
            if opcao != "s":
                return  # Cancela o cadastro se o usuário não digitar 's'
            break  # Sai do loop e continua o cadastro se o usuário confirmar

    # 4. Consulta à API gratuita do ViaCEP com proteção contra falha de conexão
    url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
    try:
        resposta = requests.get(url, timeout=5)
    except requests.exceptions.RequestException:
        print("Erro de conexão: Verifique sua internet e tente novamente.")
        return

    # 5. Tratamento da resposta da API
    if resposta.status_code == 200:
        dados = resposta.json()

        # A API ViaCEP retorna status 200 com {"erro": true} quando o CEP tem 8 dígitos mas não existe
        if dados.get("erro"):
            print("CEP não encontrado na base de dados dos Correios.")
        else:
            print(
                f"Endereço encontrado: {dados.get('logradouro')}, "
                f"{dados.get('bairro')} - {dados.get('localidade')}/{dados.get('uf')}"
            )

            # Solicita os dados específicos da residência (que não vêm na API)
            dados["numero"] = input("Número da residência: ").strip()
            dados["complemento"] = input("Complemento (opcional): ").strip()

            # Adiciona o novo dicionário à lista e atualiza os arquivos JSON e CSV
            historico.append(dados)
            reescrever_arquivos(historico)
            print("Endereço salvo com sucesso no JSON e no CSV!")
    else:
        print(f"Erro na consulta. Código HTTP: {resposta.status_code}")


def listar_enderecos(historico):
    """Exibe no terminal todos os endereços cadastrados de forma numerada e organizada."""
    # 1. Verifica se a lista está vazia antes de tentar imprimir
    if not historico:
        print("\nNenhum endereço cadastrado ainda.")
        return

    # 2. Cabeçalho visual da listagem
    print("\n==========================================")
    print("           ENDEREÇOS SALVOS")
    print("==========================================")

    # 3. Percorre a lista gerando um índice numérico a partir do 1 (facilita se o usuário quiser excluir depois)
    for indice, item in enumerate(historico, start=1):
        # Monta o texto do complemento apenas se o campo não estiver vazio
        comp = f" ({item.get('complemento')})" if item.get("complemento") else ""

        # Exibe os dados formatados em duas linhas para facilitar a leitura no terminal
        print(
            f"{indice}. {item.get('logradouro')}, {item.get('numero')}{comp} - "
            f"{item.get('bairro')}, {item.get('localidade')}/{item.get('uf')} "
            f"[CEP: {item.get('cep')}]"
        )

    print("==========================================")


def excluir_endereco(historico):
    """Lista os endereços, solicita o índice ao usuário e remove o registro escolhido."""
    # 1. Exibe a lista numerada para o usuário saber qual número digitar
    listar_enderecos(historico)

    # Se a lista estiver vazia, encerra a função imediatamente
    if not historico:
        return

    try:
        # 2. Solicita o número correspondente ao índice exibido na listagem
        escolha = int(
            input(
                "\nDigite o número do endereço que deseja excluir (ou 0 para cancelar): "
            )
        )

        # Opção de saída segura sem alterar nada
        if escolha == 0:
            print("Operação cancelada.")
            return

        # 3. Verifica se o número digitado existe dentro do intervalo da lista
        if 1 <= escolha <= len(historico):
            # Como a lista começa no índice 0 e a exibição no 1, subtrai 1 para remover o item certo
            removido = historico.pop(escolha - 1)

            # Atualiza tanto o arquivo JSON quanto o CSV sem o item removido
            reescrever_arquivos(historico)
            print(f"Endereço '{removido.get('logradouro')}' removido com sucesso!")
        else:
            print("Número inválido. Escolha um número da lista.")

    # 4. Captura erro caso o usuário digite letras ou deixe em branco
    except ValueError:
        print("Erro: Digite apenas números inteiros.")


def importar_csv(historico):
    """Lê o arquivo entrada.csv, consulta cada CEP na API e salva o progresso em lotes."""
    if not os.path.exists(ARQUIVO_ENTRADA):
        print(f"\nErro: O arquivo '{ARQUIVO_ENTRADA}' não foi encontrado na pasta.")
        return

    print(f"\nIniciando importação de '{ARQUIVO_ENTRADA}'...")
    print("Dica: O progresso é salvo automaticamente a cada 50 CEPs.\n")
    adicionados = 0

    with open(ARQUIVO_ENTRADA, "r", encoding="utf-8-sig") as f_entrada:
        leitor = csv.DictReader(f_entrada, delimiter=";")

        for linha in leitor:
            cep_limpo = linha.get("cep", "").replace("-", "").replace(".", "").strip()
            numero = linha.get("numero", "").strip()
            complemento = linha.get("complemento", "").strip()

            if len(cep_limpo) != 8 or not cep_limpo.isdigit():
                print(f"CEP inválido ignorado: {linha.get('cep')}")
                continue

            cep_formatado = f"{cep_limpo[:5]}-{cep_limpo[5:]}"

            # Evita cadastrar novamente se o mesmo CEP e número já existirem
            if any(
                item.get("cep") == cep_formatado and item.get("numero") == numero
                for item in historico
            ):
                continue

            url = f"https://viacep.com.br/ws/{cep_limpo}/json/"
            try:
                resposta = requests.get(url, timeout=5)
                if resposta.status_code == 200:
                    dados = resposta.json()
                    if dados.get("erro"):
                        print(f"CEP não encontrado na API: {cep_formatado}")
                    else:
                        dados["numero"] = numero
                        dados["complemento"] = complemento
                        historico.append(dados)
                        adicionados += 1
                        print(
                            f"[{adicionados}] {cep_formatado} - {dados.get('logradouro')}, {numero}"
                        )

                        # Salva automaticamente a cada 50 novos registros importados
                        if adicionados % 50 == 0:
                            reescrever_arquivos(historico)
                            print(
                                f"--> Checkpoint: {adicionados} endereços salvos nos arquivos!"
                            )
            except requests.exceptions.RequestException:
                print(f"Erro de conexão ao consultar {cep_formatado}.")

            # Pausa reduzida para acelerar lotes grandes (1.000 CEPs em ~2 minutos)
            time.sleep(0.1)

    # Salva o restante final nos arquivos JSON e CSV
    if adicionados > 0:
        reescrever_arquivos(historico)
        print(f"\nImportação concluída! Total de {adicionados} novos endereços salvos.")
    else:
        print("\nNenhum endereço novo foi adicionado.")


#### PROGRAMA PRINCIPAL ####


def menu():
    """Controla o fluxo principal e a interação do usuário com o sistema."""
    # Carrega os endereços já salvos no arquivo JSON ao iniciar o programa
    historico_enderecos = carregar_historico()

    while True:
        print("\n==========================================")
        print("           SISTEMA DE ENDEREÇOS")
        print("==========================================")
        print("1 - Consultar e Cadastrar novo CEP")
        print("2 - Listar endereços salvos")
        print("3 - Excluir um endereço")
        print("4 - Importar CEPs em lote (entrada.csv)")
        print("0 - Sair")
        print("==========================================")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_cep(historico_enderecos)
        elif opcao == "2":
            listar_enderecos(historico_enderecos)
        elif opcao == "3":
            excluir_endereco(historico_enderecos)
        elif opcao == "4":
            importar_csv(historico_enderecos)
        elif opcao == "0":
            print("Encerrando o sistema. Até logo!")
            break
        else:
            print("Opção inválida. Tente novamente.")


# Garante que o programa só execute o menu se este arquivo for rodado diretamente
if __name__ == "__main__":
    menu()
