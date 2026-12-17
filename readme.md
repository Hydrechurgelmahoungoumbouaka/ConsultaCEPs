# 📍 Sistema de Gerenciamento e Consulta de CEPs

Aplicação de linha de comando (CLI) desenvolvida em **Python** para consulta automatizada de endereços brasileiros por meio da API pública **ViaCEP**, com suporte a cadastro individual ou **importação em lote via CSV**, mantendo persistência local sincronizada nos formatos **JSON** e **CSV**.

---

## ✨ Funcionalidades

* 🌐 **Consulta via API REST:** Integração com o webservice ViaCEP com tratamento de exceções de rede e *timeout*.
* 🏠 **Enriquecimento de Registros:** Coleta de número residencial e complemento antes da persistência.
* 📥 **Importação em Lote (`entrada.csv`):** Processamento automatizado de múltiplos CEPs a partir de um arquivo CSV, com controle de intervalo entre requisições e prevenção de duplicidades.
* 🛡️ **Validação e Integridade:** Verificação de formato (8 dígitos numéricos) e alerta preventivo contra CEPs duplicados no histórico.
* 💾 **Persistência Dupla Sincronizada:**
  * `cep.json`: Armazena a estrutura completa de dados retornada pela API.
  * `cep.csv`: Gera um arquivo tabular delimitado por ponto e vírgula (`;`) com codificação `utf-8-sig` (suporte nativo a acentuação no Excel).
* 🗂️ **Gerenciamento de Registros:** Listagem indexada e exclusão de endereços com atualização automática dos arquivos.

---

## 📂 Estrutura do Projeto

```text
.
├── readme.md          # Documentação do projeto
└── src/
    ├── cep.py         # Código-fonte principal da aplicação
    ├── entrada.csv    # Arquivo de entrada para importação em lote (opcional)
    ├── cep.json       # Base de dados persistida em JSON
    └── cep.csv        # Exportação tabular (gerada automaticamente)
```

---

## 🛠️ Pré-requisitos

* 🐍 **Python 3.7** ou superior
* 📦 Biblioteca `requests`

---

## 🚀 Instalação e Execução

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/Hydrechurgelmahoungoumbouaka/ConsultaCEPs
   cd ConsultaCEPs
   ```

2. **Instale a dependência externa:**
   ```bash
   pip install requests
   ```

3. **Acesse a pasta `src` e execute o sistema:**
   ```bash
   cd src
   python3 cep.py
   ```

---

## 💻 Demonstração

### 📋 Menu Principal
```text
==========================================
           SISTEMA DE ENDEREÇOS
==========================================
1 - Consultar e Cadastrar novo CEP
2 - Listar endereços salvos
3 - Excluir um endereço
4 - Importar CEPs em lote (entrada.csv)
0 - Sair
==========================================
Escolha uma opção: 
```

### 📥 Formato do Arquivo de Entrada (`src/entrada.csv`)
Para utilizar a **opção 4**, crie um arquivo `entrada.csv` dentro da pasta `src/` seguindo o padrão:

```csv
cep;numero;complemento
29075-080;141;Apt 101
29060-010;450;Bloco B, Apt 302
29055-240;1280;Sala 504
```

### 📑 Listagem de Registros
```text
==========================================
           ENDEREÇOS SALVOS
==========================================
1. Rua José Alves, 141 (Apt 101) - Goiabeiras, Vitória/ES [CEP: 29075-080]
==========================================
```

### 📊 Saída Exportada (`src/cep.csv`)
```csv
cep;logradouro;numero;complemento;bairro;localidade;uf
29075-080;Rua José Alves;141;Apt 101;Goiabeiras;Vitória;ES
```

---

## 🧰 Tecnologias Utilizadas

* 🐍 **Python 3** (`csv`, `json`, `os`, `time`)
* 🔌 **Requests**
* 📮 **ViaCEP API**

---

## 👨‍💻 Autor

Desenvolvido por **Hydrech Mahoungou**
---

## 📄 Licença

Este projeto está sob a licença **MIT**. Sinta-se livre para usar, modificar e distribuir.
