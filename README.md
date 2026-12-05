# Gerenciador de Contratos

Projeto desenvolvido para a disciplina de Programação Orientada a Objetos (POO), UniCEUB.

## Descrição

Aplicação desktop em Python para cadastro e acompanhamento de contratos. Registra
contratos vinculados a clientes, calcula reajustes, acompanha prazos de vencimento
e gera alertas para contratos próximos do fim da vigência. Os dados ficam salvos
em arquivos CSV e são carregados automaticamente a cada execução.

## Funcionalidades

- Interface gráfica com abas de Contratos, Alertas e Relatório
- Cadastro de contratos mensais e anuais com validação de cada campo
- Cálculo de reajuste conforme o tipo de contrato
- Busca e filtro por situação
- Alertas ordenados por gravidade
- Relatório com faturamento mensal previsto e pendências
- Persistência automática em CSV
- Modo terminal alternativo

## Tecnologias

- Python 3, apenas biblioteca padrão
- Tkinter para a interface gráfica
- CSV para a persistência de dados

## Estrutura do projeto

```
src/
  main.py        ponto de entrada
  cli.py         modo terminal
  models/        regras de negócio
  services/      gerenciamento e persistência
  gui/           interface gráfica
docs/
  relatorio.md
  diagrama-classes.png
data/            criada na primeira execução
```

## Como executar

```
python3 src/main.py
```

No Windows: `python src\main.py`

Na primeira execução, clique em **Carregar exemplos** para ver o sistema com oito contratos de demonstração.

Modo terminal: `python3 src/main.py --terminal`

No Linux, se o tkinter não estiver instalado: `sudo apt install python3-tk`

## Documentação

- [Relatório do projeto](docs/relatorio.md)
- [Diagrama de classes](docs/diagrama-classes.png)

## Autor

Enzo Noronha Costa Sousa
