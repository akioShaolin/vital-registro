# VitalRegistro

Aplicativo Android open source desenvolvido em Python/Kivy para registrar medições independentes de pressão arterial (com pulso), peso, saturação e glicemia, cada uma com data, horário e observações. Funciona offline, com armazenamento local em SQLite.

## Sobre o projeto

O VitalRegistro surgiu de uma necessidade pessoal: após algumas semanas com dores frequentes na nuca, o autor comprou um aparelho de pressão arterial e decidiu organizar as medições em um histórico. Esse foi o motivo para começar o acompanhamento; não foi estabelecida uma relação entre o sintoma e pressão arterial elevada. Registra pressão sistólica/diastólica e pulso, peso, saturação e glicemia em mg/dL, em registros separados. **Data e horário são editáveis** e representam o momento real da medição, mesmo quando ela é inserida posteriormente.

**Versão atual · [VitalRegistro v0.4.0](https://github.com/akioShaolin/vital-registro/releases/tag/v0.4.0)** · [Guia de uso](docs/V040.md) · [Validação](docs/VALIDATION.md)

## Instalação e atualização

**Atualização direta bloqueada entre os APKs publicados da v0.3.0 e da v0.4.0.** O pacote é igual, mas os certificados debug são diferentes. Antes de qualquer mudança, exporte o histórico, guarde uma cópia fora do aparelho e confira o conteúdo. Não desinstale nem limpe os dados para contornar o bloqueio. Mantenha a instalação anterior até ter um APK assinado com a chave correspondente ou use outro aparelho com a v0.4.0 para importar e conferir o CSV 2.

Em um dispositivo ARM64 com Android 7 ou superior sem instalação anterior, baixe o [APK debug](https://github.com/akioShaolin/vital-registro/releases/download/v0.4.0/vitalregistro-0.4.0-arm64-v8a-debug.apk). Compare o SHA-256 com `9dbc6e61d8fa0ee21028b1dc8885e0083b4373c914efdd5f091eb0c2d6781298` usando `Get-FileHash` no PowerShell ou `sha256sum` no Linux. Abra o arquivo e confirme no instalador Android. Caso precise autorizar a origem, remova a autorização depois. A distribuição é de desenvolvimento, fora da Play Store.

Em atualizações com assinatura compatível, a primeira abertura cria uma cópia local e migra o banco das versões 0.2 e 0.3 do schema 2 para 3. Versões anteriores não leem o banco novo. Preserve o CSV externo. O histórico da v0.1.0 continua separado.

Funciona offline, sem anúncios, conta, assinatura ou telemetria. Os dados ficam no dispositivo. O histórico editável e os gráficos ajudam a apresentar medições organizadas a um médico ou outro profissional de saúde. **O VitalRegistro registra, organiza, apresenta e exporta dados; não realiza diagnóstico, não classifica automaticamente condições médicas e não substitui avaliação profissional.**

## Funcionalidades

- Criar, consultar, editar todos os campos e excluir registros com confirmação.
- Escolher Pressão arterial, Peso, Glicemia ou Saturação antes de abrir um formulário com apenas os campos pertinentes.
- Selecionar data e hora em colunas rolantes, com encaixe no valor central, sem teclado; inclui datas históricas e anos bissextos.
- Meus Registros permite combinar as cinco grandezas, período e contextos de glicemia. Cada UUID aparece uma vez.
- Peso decimal com vírgula ou ponto e observações de até 5000 caracteres.
- Gráficos de pressão, pulso, peso, saturação e glicemia: últimos 7 dias, 30 dias, todo o histórico ou **Período personalizado**. Horários diferentes no mesmo dia têm posições temporais distintas.
- Selecione até duas grandezas em ordem de eixo. Pressão reúne sistólica e diastólica. Pulso combina pressão e oxímetro. Use pinça, toque duplo, arraste e a casa para restaurar a visão.
- Toque em um ponto para ver a medição e os demais registros visíveis do mesmo minuto. Toque fora ou use Voltar para fechar.
- Observações curtas aparecem no painel; textos que excedem três linhas renderizadas oferecem **Ver mais** em diálogo rolável. A mesma apresentação é usada nos detalhes.
- Use os ícones de lua/sol e alto-falante na tela inicial e em Gráficos. Tema e som ficam salvos no aparelho. Os botões dão retorno visual ao toque.
- Observações solicitam teclado textual com sugestões; disponibilidade e autocorreção dependem do IME Android e ainda precisam de validação real.
- Contextos de glicemia: Jejum, Antes da refeição, Após a refeição e Outro; sem interpretação ou cálculo pós-prandial.
- Exportação e importação de CSV UTF-8, com UUID, prévia, confirmação e prevenção de duplicatas. Observações preservam aspas, vírgulas e quebras de linha.
- Confirmação antes de descartar um formulário alterado.

As validações numéricas apenas evitam erros de digitação; não classificam resultados nem fazem diagnóstico.

## Período personalizado nos gráficos

Selecione **Período personalizado**, escolha **Data inicial** e **Data final** pelos seletores rolantes e toque em **Aplicar**. Os dois dias são incluídos integralmente; datas iguais mostram um único dia. Uma data inicial posterior à final é recusada. **Cancelar**, Voltar ou fechar o diálogo preservam o filtro anterior.

O intervalo aplicado aparece abaixo do seletor, com **Alterar intervalo**, e permanece ao trocar entre pressão, pulso, peso, saturação e glicemia. Os três períodos predefinidos continuam disponíveis. Nenhuma medição é interpolada ou criada para preencher dias vazios.

## Capturas Android da v0.4.0

Dados fictícios. Da esquerda para a direita, tela inicial no tema escuro, comparação de glicemia e pressão e filtro de jejum.

<img src="docs/screenshots/v0.4.0/escuro.png" width="210" alt="Tela inicial escura">
<img src="docs/screenshots/v0.4.0/dois-eixos.png" width="210" alt="Glicemia à esquerda e pressão à direita">
<img src="docs/screenshots/v0.4.0/jejum.png" width="210" alt="Glicemia em jejum no intervalo escolhido">

[Galeria atual](docs/screenshots/v0.4.0/README.md) · [Desktop v0.3.0](docs/screenshots/v0.3.0/README.md) · [Android v0.2.0](docs/screenshots/v0.2.0/README.md) · [v0.1.0](docs/screenshots/README.md)

## Tecnologias

- Python 3.12 ou 3.13 para execução local.
- Kivy 2.3.1 para interface, gráficos e seletores.
- SQLite, `decimal`, `csv` e `unittest` da biblioteca padrão.
- Buildozer e python-for-android para empacotamento Android.
- Pyjnius para exportar pelo seletor de documentos Android.

Não utiliza KivyMD, Matplotlib, servidor ou conta de usuário.

## Estrutura do projeto

```text
main.py                     # Entrada do aplicativo
vitalregistro/
  app.py                    # Telas e ações da interface
  models.py                 # Modelo e validação
  database.py               # Persistência SQLite / CRUD
  export.py                 # Geração e gravação CSV formato 3
  import_csv.py             # Validação, prévia e UUIDs de importação
  android_export.py         # Exportação pelo Storage Access Framework
  android_import.py         # Leitura pelo Storage Access Framework
  picker_logic.py           # Datas válidas e encaixe das colunas
  chart_logic.py            # Projeção temporal e seleção por proximidade
  periods.py                # Filtros por dias
  ui/                       # Widgets, gráficos e theme.kv
assets/icons/icone.png      # Ícone oficial
tests/test_core.py          # Testes com dados fictícios
scripts/                    # Smoke da interface e preparação Linux
docs/                       # Build, publicação, validação e Colab
.github/workflows/tests.yml # CI de lógica Python
buildozer.spec              # Configuração Android
requirements.txt            # Execução
requirements-build.txt      # Ferramentas de compilação Linux
```

## Executando localmente

Clone o repositório:

```bash
git clone https://github.com/akioShaolin/vital-registro.git
cd vital-registro
```

Windows (PowerShell):

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Linux/macOS, com Python 3.12 ou 3.13 instalado:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Se `ensurepip` falhar ao criar o ambiente no Windows, uma instalação existente do pip pode prepará-lo com `py -3.13 -m pip --python .venv install pip`; depois execute os comandos acima. A interface precisa de sessão gráfica e suporte OpenGL.

### Testes

Os testes da lógica não precisam do Kivy nem de dependências extras:

```bash
python -m unittest discover -s tests -v
python -m compileall -q main.py vitalregistro scripts tests
```

No Windows, utilize `.\.venv\Scripts\python.exe` no lugar de `python`. Para um teste de integração da interface, com Kivy instalado e sessão gráfica, execute `python scripts/smoke_ui.py`. Ele abre a janela brevemente e usa uma pasta temporária com dados fictícios. Execute também `python scripts/smoke_v3.py` para navegação, painéis, dois eixos, campos e animações.

## Compilar para Android

Abra o [notebook do Colab](docs/build_colab.ipynb) em uma sessão Linux limpa, confira a revisão clonada e execute as células em ordem. Revise as licenças do SDK antes de aceitar. Baixe o APK e o JSON de bin/. Para Linux e detalhes de versões, consulte o [guia Android](docs/ANDROID.md). O build documentado usou kernel Python 3.13.18, CPython isolado 3.14.7, API 36 e NDK 29. O [registro do build](docs/releases/v0.4.0/build-info.json) identifica a origem da tag.

## Armazenamento dos dados

O arquivo `vitalregistro-v2.sqlite3` (schema 3) fica no diretório retornado por `App.user_data_dir`, fora do código. No Windows, normalmente `%APPDATA%\vitalregistro`; no Linux, `~/.config/vitalregistro`; no Android, no armazenamento privado do aplicativo. O nome exato da pasta Android depende do pacote instalado.

O banco pessoal **não faz parte do repositório**. As gravações são transacionais e registros têm UUID permanente. Uma falha de leitura não provoca recriação destrutiva do banco. Desinstalar o aplicativo ou limpar seus dados pode remover o histórico: exporte antes se quiser preservá-lo. O SQLite não é criptografado pelo aplicativo.

**Armazenamento exclusivamente local:** não há conta online, sincronização ou backup em nuvem. Perder ou danificar o aparelho, formatá-lo ou remover o aplicativo com seus dados pode resultar na perda do histórico. A exportação CSV é o mecanismo disponível para manter uma cópia externa; guarde essa cópia fora do aparelho se quiser protegê-la também contra perda do dispositivo. A v0.4.0 permite reimportar seu próprio CSV mediante seleção, prévia e confirmação; a cópia da migração fica no próprio dispositivo.

## Exportação e importação CSV

Use **Exportar Dados** para copiar todo o histórico em [CSV 3](docs/CSV.md), com UUID, horário local, peso decimal exato e coluna spo2. A importação aceita também o CSV 2 das versões 0.2 e 0.3.

- **Desktop:** exporta para `exports/` na pasta de dados. **Importar CSV** abre um seletor de arquivos, inicialmente nessa pasta de dados; navegue até o CSV desejado.
- **Android:** exporta com `ACTION_CREATE_DOCUMENT` e importa com `ACTION_OPEN_DOCUMENT` (SAF), sem permissões amplas de armazenamento. Provedores de nuvem podem aparecer se instalados; só são usados por escolha explícita do usuário.

A importação valida o arquivo antes de gravar e apresenta novos registros, duplicatas idênticas, conflitos de UUID e erros. Duplicatas idênticas são ignoradas. Qualquer erro ou UUID com conteúdo diferente bloqueia **todo o lote**; não há sobrescrita nem importação parcial. Confirmar grava os registros novos em uma transação com rollback em falha. Cancelar não grava nada. UUIDs são mantidos na edição e no round-trip banco → CSV → novo banco.

Limites de leitura: 10 MiB e 20.000 linhas de dados por arquivo. CSV da v0.1.0 não é aceito. Importar acrescenta registros, não sincroniza alterações/exclusões; um registro excluído pode reaparecer ao importar uma cópia antiga. Detalhes e exemplos em [docs/CSV.md](docs/CSV.md).

Observações são preservadas literalmente. Ao abrir CSV em planilhas, importe observações como texto, inclusive se começarem com `=`, `+`, `-` ou `@`.

## Privacidade

- Funcionamento local, sem telemetria, analytics, publicidade ou login.
- Nenhum envio automático a servidores e nenhuma sincronização implementada.
- Dados de saúde permanecem no dispositivo; exportação somente por ação do usuário.
- Logs persistentes do Kivy desativados no ponto de entrada do aplicativo.
- Banco, exportações de runtime, credenciais e builds excluídos pelo `.gitignore`.

## Limitações conhecidas

- O proprietário aprovou a v0.4.0 no Galaxy M55. Faltam resultados individuais para o SAF, Voltar, teclado, gestos e ciclo de vida.
- Sem sincronização ou criptografia própria. Timestamp representa data/hora local, sem conversão de fuso e com precisão de minuto.
- Bancos e CSVs v0.1.0 não são convertidos. Importações com conflitos devem ser resolvidas pelo usuário antes de tentar novamente.
- Gráficos mostram todas as medições do período; históricos grandes podem ficar densos. A lista limita widgets por lote, mas lê o histórico completo do banco.
- Formulário não salvo pode se perder se o sistema encerrar o processo; registros já salvos permanecem no SQLite.
- APK debug é para instalação e testes; publicação na Play Store exige assinatura e revisão dos requisitos vigentes.

## Possibilidades futuras

Ideias ainda não implementadas: melhorias de acessibilidade baseadas em testes de uso. Sincronização ou backup em nuvem exigiriam uma decisão futura explícita sobre privacidade; não fazem parte da versão atual.

## Aviso

O VitalRegistro é uma ferramenta de registro e organização de dados pessoais e não substitui avaliação, diagnóstico ou orientação de profissionais de saúde.

## Contribuindo e publicando

Veja [CONTRIBUTING.md](CONTRIBUTING.md), [CHANGELOG.md](CHANGELOG.md) e o [guia de publicação](docs/PUBLISHING.md). Não envie dados pessoais em issues, testes ou capturas.

## Licença

Disponível sob a [MIT License](LICENSE).

### Galeria-2048

Conheça a história do VitalRegistro, sua motivação, desenvolvimento e evolução na Galeria-2048.

O link também aparece ao final da Home. Ele só abre mediante toque, no navegador externo, sem WebView, conexões automáticas ou envio de registros/identificadores. O aplicativo continua offline e sem permissão de internet; somente o navegador precisará de conexão para carregar a página. Falhas ao abrir o navegador são informadas no aplicativo.

[Conheça o projeto na Galeria-2048](https://www.galeria-2048.com.br/projetos/vital-registro/)
