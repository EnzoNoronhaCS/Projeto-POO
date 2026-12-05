# Gerenciador de Contratos

Projeto Computacional — Programação Orientada a Objetos
Prof. Wesin Alves — UniCEUB
Análise e Desenvolvimento de Sistemas

## Descrição

O Gerenciador de Contratos é uma aplicação desktop em Python para o cadastro e
o acompanhamento de contratos de prestação de serviço.

O sistema registra clientes (pessoa física ou jurídica), vincula contratos a
esses clientes, calcula reajustes conforme o tipo de contrato, identifica quais
estão próximos do vencimento e gera alertas classificados por urgência. Também
emite um relatório consolidado com o total de contratos por situação, o
faturamento mensal previsto e as pendências que exigem ação.

Nesta versão, o sistema passou a ter interface gráfica, construída com
`tkinter`, e persistência de dados em arquivos CSV. Os contratos cadastrados
permanecem salvos entre uma execução e outra. A interface em linha de comando
da primeira versão foi mantida como modo alternativo.

## Justificativa

A escolha do tema partiu da convivência com ambientes administrativos que
lidam com contratos no dia a dia. Por já ter familiaridade com esse tipo de
rotina, optei por desenvolver algo próximo do que conheço na prática, o que
permitiu concentrar o esforço na modelagem orientada a objetos em vez de na
compreensão do problema.

O controle de contratos em pequenas e médias organizações costuma ser feito em
planilhas ou anotações avulsas, método que apresenta três falhas recorrentes:
não há validação dos dados inseridos, o vencimento só é percebido quando já
ocorreu, e o cálculo de reajuste é refeito manualmente a cada consulta. A perda
de um prazo de renovação tem custo direto, seja pela interrupção do serviço,
seja pela renovação em condições piores.

O domínio também se mostrou adequado ao paradigma orientado a objetos:
contratos compartilham atributos e comportamentos comuns, mas divergem na forma
de calcular reajuste, o que torna a herança e o polimorfismo soluções naturais
e não artificiais.

As melhorias desta versão respondem a duas limitações da primeira. Sem
persistência, todo cadastro era perdido ao fechar o programa, o que tornava o
sistema inviável para uso real. Sem interface gráfica, o uso dependia de
memorizar opções numéricas de um menu de terminal, o que afastava usuários sem
familiaridade técnica, justamente o público de um setor administrativo.

## Funcionalidades

- Interface gráfica com abas de Contratos, Alertas e Relatório
- Cadastro de contratos mensais e anuais em formulário com validação de cada campo no momento do preenchimento
- Reconhecimento automático de cliente já cadastrado pelo CPF ou CNPJ
- Cálculo automático de reajuste conforme o tipo de contrato
- Tabela de contratos colorida por gravidade (vencido, urgente, atenção)
- Busca por número do contrato, nome ou documento do cliente
- Filtro por situação: ativos, vencendo em 45 dias, vencidos e não iniciados
- Janela de detalhes com dados do cliente, vigência e valores
- Renovação de contrato com extensão da data de término
- Remoção de contratos com confirmação
- Alertas ordenados por gravidade
- Relatório com indicadores, faturamento mensal previsto e pendências
- Gravação automática dos dados em CSV a cada alteração
- Carga automática dos dados salvos ao abrir o programa
- Tolerância a arquivos danificados: linhas inválidas são ignoradas e informadas ao usuário
- Botão para carregar dados de exemplo para demonstração
- Modo terminal alternativo, que usa os mesmos dados

## Temas abordados

**Classes e objetos**

O sistema é composto por dez classes, organizadas em três camadas, além da
exceção própria `OperacaoCancelada`, usada no modo terminal. O diretório
`models` contém as regras de negócio (`Cliente`, `Contrato`, `ContratoMensal`,
`ContratoAnual` e `Alerta`). O diretório `services` contém a coordenação
(`GerenciadorContratos`) e a persistência (`RepositorioCSV`). O diretório `gui`
contém a interface gráfica (`JanelaPrincipal`, `FormularioContrato` e
`JanelaDetalhes`). As camadas de modelo não conhecem a interface nem os
arquivos, o que permite trocar a forma de exibição ou de armazenamento sem
alterar as regras.

**Encapsulamento**

Todos os atributos são privados, declarados com duplo underscore, e o acesso
externo ocorre exclusivamente por métodos `get` e `set`. Os setters validam o
dado antes de atribuí-lo e levantam `ValueError` quando o valor é inválido,
impedindo que um objeto exista em estado inconsistente. O método
`listar_todos()` devolve uma cópia da lista interna, evitando que código
externo altere a coleção do gerenciador.

**Herança**

A classe `Contrato` concentra os atributos e comportamentos comuns: número,
cliente, valor base, período de vigência e índice de reajuste. As classes
`ContratoMensal` e `ContratoAnual` herdam essa estrutura e chamam o construtor
da superclasse por meio de `super().__init__()`, reaproveitando integralmente
a validação já implementada.

A interface gráfica também usa herança, agora de classes de uma biblioteca:
`JanelaPrincipal` herda de `tkinter.Tk`, e `FormularioContrato` e
`JanelaDetalhes` herdam de `tkinter.Toplevel`. Cada janela é um objeto que
estende o comportamento padrão de uma janela do sistema.

**Polimorfismo**

Os métodos `calcular_reajuste()`, `valor_atual()`, `valor_mensal_equivalente()`
e `tipo()` são sobrescritos nas subclasses. O contrato mensal aplica juros
simples; o anual aplica juros compostos e admite desconto por pagamento
antecipado. O método `faturamento_mensal_previsto()` do gerenciador percorre
uma lista que mistura os dois tipos e invoca o mesmo método em todos os
objetos, sem verificar a classe de cada um.

A persistência segue o mesmo princípio. O método `para_registro()` é
sobrescrito em `ContratoAnual`, que chama a versão da superclasse com
`super()` e acrescenta o campo de pagamento antecipado. Na leitura, o método
`aplicar_registro()` não faz nada na classe base e, em `ContratoAnual`,
recupera o pagamento antecipado. O método `detalhes_especificos()` permite que
a janela de detalhes exiba informações próprias de cada tipo de contrato sem
testar a classe do objeto.

**Abstração**

A classe `Contrato` não é instanciável na prática: seus métodos de cálculo
levantam `NotImplementedError`, e o gerenciador recusa objetos dessa classe
base. Ela define o contrato de comportamento que as subclasses concretas devem
cumprir.

**Reaproveitamento da validação**

As regras de validação ficam em funções no início dos arquivos dos modelos:
`validar_nome()`, `validar_documento()`, `validar_email()` e
`validar_telefone()` em `cliente.py`, e `validar_numero()`, `validar_valor()`,
`validar_data()`, `validar_periodo()` e `validar_indice()` em `contrato.py`.
Os setters das classes usam essas funções, e o formulário da interface gráfica
e o modo terminal as importam para validar cada campo antes de o objeto ser
criado. Assim, cada regra existe em um único lugar e vale da mesma forma em
todas as telas.

**Sobrecarga de operadores e métodos especiais**

As classes implementam `__str__` e `__repr__` para representação textual,
`__eq__` e `__hash__` para comparação por identidade de negócio (documento do
cliente, número do contrato) e `__lt__` na classe `Alerta`, que permite ordenar
alertas por gravidade com a função nativa `sorted()`. A classe
`GerenciadorContratos` implementa `__len__`, `__iter__` e `__contains__`,
comportando-se como uma coleção nativa do Python.

**Persistência de dados**

A classe `RepositorioCSV` grava e lê os dados em dois arquivos, `clientes.csv`
e `contratos.csv`, na pasta `data`. Cada contrato guarda apenas o documento do
cliente, e não os dados completos, evitando repetição. Na leitura, os clientes
são carregados primeiro e associados aos contratos pelo documento, de modo que
dois contratos do mesmo cliente apontam para o mesmo objeto `Cliente`.

A escrita usa `csv.DictWriter` e a leitura usa `csv.DictReader`, com os nomes
das colunas definidos na própria classe. Na leitura, cada objeto é recriado
pelo seu construtor normal, o que faz os dados do arquivo passarem pelas mesmas
validações de um cadastro feito na tela. Os arquivos são abertos com o bloco
`with`, que garante o fechamento mesmo em caso de erro. A gravação é feita
primeiro em um arquivo temporário, que só substitui o arquivo definitivo ao
final, para que uma falha no meio da escrita não corrompa os dados já salvos.
As datas são gravadas no formato ISO (aaaa-mm-dd).

O tipo de cada contrato é gravado como um código (`mensal` ou `anual`), e o
repositório mantém um dicionário que associa cada código à sua classe. Depois
de criar o objeto da classe correta, o repositório chama `aplicar_registro()`
para completar os dados próprios daquele tipo. Uma
linha com dado inválido não interrompe a carga: ela é ignorada, e o problema
é registrado e exibido ao usuário.

**Interface gráfica**

A interface usa `tkinter` com os componentes temáticos do módulo `ttk`. A
janela principal é organizada em abas (`Notebook`), e as listas são exibidas
em tabelas (`Treeview`) com linhas coloridas conforme o nível de alerta. Na
aba de contratos, a primeira linha reúne os botões de ação (Novo contrato,
Detalhes, Renovar, Remover e Carregar exemplos), e a segunda reúne a busca e o
filtro por situação.

A interface é orientada a eventos: cada botão está ligado a um método pelo
parâmetro `command`, e o `mainloop()` aguarda as ações do usuário. A busca
reage a cada tecla digitada, e o formulário valida cada campo quando o usuário
sai dele. O formulário é uma janela modal, que bloqueia a janela principal até
ser salvo ou cancelado.

**Tratamento de exceções**

As validações levantam exceções nas classes de modelo. Na interface gráfica,
os erros são exibidos abaixo do campo correspondente. No modo terminal, o
tratamento é centralizado no laço principal. Em ambos os casos, erros de
entrada resultam em mensagens legíveis ao usuário, sem interromper a execução
do programa. Falhas de gravação (`OSError`) são tratadas separadamente e
informadas ao usuário.

## Tecnologias

- Python 3
- Tkinter, para a interface gráfica
- Arquivos CSV, para a persistência de dados
- Git e GitHub, para versionamento
- Visual Studio Code, como ambiente de desenvolvimento
- Mermaid, para o diagrama de classes

## Bibliotecas

O projeto utiliza apenas módulos da biblioteca padrão do Python, sem
dependências externas:

- `tkinter` e `tkinter.ttk`: janelas, abas, tabelas, formulários e caixas de diálogo (`messagebox` e `simpledialog`)
- `csv`: leitura e escrita dos arquivos de dados com `DictReader` e `DictWriter`
- `pathlib`: montagem dos caminhos da pasta de dados e dos arquivos
- `datetime`: manipulação de datas, cálculo de prazos e vigência
- `sys`: resolução do caminho de importação dos módulos e leitura de argumentos

A ausência de bibliotecas externas foi uma decisão de projeto: o sistema é
executável em qualquer instalação padrão do Python 3, sem etapa de instalação
de dependências. No Linux, algumas distribuições instalam o `tkinter`
separadamente, pelo pacote `python3-tk`.

## Repositório

O código-fonte, a documentação e o histórico de desenvolvimento estão em:

https://github.com/EnzoNoronhaCs/Projeto-POO

Estrutura do repositório:

```
Projeto-POO/
  README.md                    apresentação e instruções de uso
  requirements.txt             dependências (nenhuma externa)
  .gitignore                   arquivos excluídos do versionamento
  src/
    main.py                    ponto de entrada
    cli.py                     modo terminal
    models/
      cliente.py               dados e validação do cliente
      contrato.py              classe base dos contratos
      contrato_mensal.py       contrato com reajuste simples
      contrato_anual.py        contrato com reajuste composto
      alerta.py                classificação de urgência
    services/
      gerenciador.py           coordenação, consultas e relatório
      repositorio.py           persistência em CSV
      dados_exemplo.py         contratos de demonstração
    gui/
      janela_principal.py      janela com as abas
      formulario_contrato.py   cadastro com validação
      janela_detalhes.py       detalhes de um contrato
      formatacao.py            formatação de moeda, datas e situações
  docs/
    relatorio.md
    diagrama-classes.png
    diagrama-classes.mmd       código-fonte do diagrama
  data/                        criada na primeira execução
    clientes.csv
    contratos.csv
```

A pasta `data` não é versionada, pois contém os dados de uso de cada máquina.
Ela é criada automaticamente na primeira gravação. O histórico de commits
registra a evolução do projeto, da estrutura inicial à versão com interface
gráfica e persistência.

## Distribuição das tarefas

Projeto desenvolvido individualmente. Todas as etapas — levantamento do
problema, modelagem das classes, implementação, interface gráfica,
persistência, testes e documentação — foram executadas pelo autor.

## Como executar

Na raiz do projeto:

```
python3 src/main.py
```

No Windows:

```
python src\main.py
```

Na primeira execução não há dados. O botão Carregar exemplos, no canto direito
da aba Contratos, adiciona oito contratos que cobrem todas as situações do sistema: vencidos,
próximos do vencimento, ainda não iniciados e em vigência normal. Os dados
passam a ser salvos automaticamente e reaparecem ao abrir o programa de novo.

Para usar o modo terminal:

```
python3 src/main.py --terminal
```

## Autor

Enzo Noronha Costa Sousa — UniCEUB, Análise e Desenvolvimento de Sistemas
