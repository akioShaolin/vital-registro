# Validação da v0.4.0

Em 15/12/2026, Windows, Python 3.13.3 e Kivy 2.3.1. Os 107 testes passaram, inclusive cópia e migração do schema 2, rollback com timestamp inválido, CRUD de saturação, CSV 2 e 3, filtros, eixos, seleção e janela temporal. Os exemplos de CSV foram lidos pelo importador.

scripts/smoke_ui.py e scripts/smoke_v3.py passaram com dados temporários. Incluem cadastro de saturação, feedback, troca de tema, gravação de preferências, reprodução simulada, pinça e toque duplo simulados. O teste de Build Tools usa versões simuladas. O APK fornecido foi inspecionado sem recompilação. O proprietário aprovou manualmente a versão no Samsung Galaxy M55. O relato não discrimina cada cenário do [roteiro](V040.md). As [capturas](screenshots/v0.4.0/README.md) mostram dados fictícios e prévia de importação, sem demonstrar a confirmação.

## Auditoria de 15/12/2026

| Evidência | v0.3.0 | v0.4.0 |
| --- | --- | --- |
| JSON original | [GitHub](releases/v0.3.0/build-info.json) | [dist](releases/v0.4.0/build-info.json) |
| Commit | 95dfe4b518e1b0601ed3bdcb379640f71aae2540 | e4bff3c71c3d0878513a020c9eff5488b68ad7ba |
| versionCode | 1024300 | 1024400 |
| Bytes | 26.425.298 | 26.449.370 |
| SHA-256 do certificado |  d29336b6ad6fb1ac4cc2446b66f818c86cc1f85c26c7837d841cd9d74dd0c7e5 | 78f459a3e27d47866573efd0f88ba1d25f924e09e8ae6836a22c9843d8eedabc |

SHA-256 dos APKs recalculados e iguais aos respectivos JSONs. aapt confirmou versões, pacote org.vitalregistro.vitalregistro, modo depurável, ARM64, mínimo 24 e alvo 36. apksigner verificou as duas assinaturas v2. As chaves diferentes impedem a atualização direta. Ambos os manifestos têm uma declaração incompleta android.permission. sem INTERNET ou armazenamento amplo. Revisar a emissão dessa entrada em build futuro.

Os arquivos private.tar contêm os módulos compilados esperados, versão interna, tema e ícone correspondentes. O WAV da v0.4.0 confere com o original. O JSON e a inspeção sustentam a procedência, sem comprovar reprodução byte a byte do código compilado. A tag identifica o build, a documentação consolidada é posterior.

O exportador extraído da tag v0.3.0 gerou CSV 2 com pressão, peso, glicemia e nota multilinha fictícios. A v0.4.0 recuperou os três registros e detectou três duplicatas ao repetir. O smoke desktop da tag também passou e gerou a [galeria histórica](screenshots/v0.3.0/README.md).

# Validação — v0.3.0

Revisão local em **09/12/2026**, Windows, Python **3.13.3**, Kivy **2.3.1**. Dados de teste exclusivamente fictícios e temporários; nenhum banco pessoal foi aberto ou convertido. As seções v0.2.0/v0.1.0 abaixo permanecem históricas.

| Verificação | Resultado |
| --- | --- |
| `python -m unittest discover -s tests -q` | **97 testes aprovados**, incluindo 31 novas regressões em relação à v0.2.0 (13 para os requisitos complementares) |
| `python -m compileall -q main.py vitalregistro scripts tests` | Aprovada |
| `python scripts/smoke_ui.py --screenshot` | PASS: fluxo existente de CRUD, CSV, gráficos e wheels |
| `python scripts/smoke_v3.py` | PASS: navegação, modais, seleção UUID, dois eixos, notas, campos/IME simulado, animações e requisitos complementares |
| `python scripts/check_repository.py` | PASS; notebook, ícone, permissões e arquivos candidatos |
| `git diff --check` | Sem erros |
| Preservação | LICENSE, modelos, banco, CSV, requisitos, scripts de build e células de código Colab inalterados; spec muda somente 0.2.0 → 0.3.0 |

A fixture SQL foi gerada com a implementação v0.2.0 e registros fictícios fixos. A regressão compara linhas e esquema antes/depois de abrir na implementação atual, preserva UUIDs/observações e faz round-trip CSV. Testes de lógica cobrem escalas independentes, proximidade, sobreposição, mesmo timestamp com UUIDs distintos, seleção das três séries, painel completo e pilha sem duplicações.

Os smokes usam widgets Kivy reais no desktop e toques simulados. Incluem observações vazias, curtas e longas, abrir/fechar Ver mais, limite de 5000 quebras de linha, descarte confirmado/cancelado, prioridade de popup/seletor/teclado, confirmação de saída, retorno da edição e gravação, animação interrompida e cliques cancelados/desabilitados. Capturas em `runtime/` (ignoradas) foram inspecionadas em 420 e 360 px de largura. A animação não altera geometria nem dispara callbacks sozinha; não foi medido consumo no Android.

O Kivy instalado confirma `TextInput.input_type` padrão `null`. `NoteField` solicita texto e sugestões; o smoke exercita composição simulada com acento e substituição multilinha. **Isso não valida Samsung Keyboard, Gboard, autocorreção nem gesto Voltar reais.** Ver [investigação IME e checklist](V030.md).

## Requisitos complementares v0.3.0

Os 13 testes adicionais cobrem intervalos válidos/iguais/invertidos, tipos inválidos, meses/anos/bissexto, datas extremas, meia-noite/último minuto, exclusão fora do intervalo, vazio/um registro, rascunho cancelado e retorno aos predefinidos. O adaptador de navegador foi testado com mocks para URL fixa sem extras pessoais, sucesso, retorno negativo e exceção desktop/Android. Nenhum teste abriu o site nem transmitiu dados.

O smoke adicional, chamado por `smoke_v3.py`, exercita o seletor rolante dentro do editor, Voltar em dois níveis, cancelamento por fechamento, validação de intervalo invertido, aplicação imediata, edição posterior, intervalo vazio/um registro, troca das quatro métricas mantendo o filtro e retorno aos três predefinidos. Também testa que navegar à Home não chama o navegador, que somente o toque chama o adaptador, que ações concorrentes são bloqueadas e que falhas mostram mensagem e reabilitam o botão. Capturas do editor, intervalo aplicado e link ficam em `runtime/`, ignorado pelo Git.

## Publicação e CI em 09/12/2026

A [Release normal v0.3.0](https://github.com/akioShaolin/vital-registro/releases/tag/v0.3.0) recebeu também APK e JSON em 09/12/2026. A tag anotada permanece em `95dfe4b518e1b0601ed3bdcb379640f71aae2540`. O CI da tag revelou um falso positivo no teste antigo de bootstrap: ele rejeitava o caminho do próprio runner Python 3.12. A correção exclusivamente de teste foi enviada à main em `4c47835`, sem alterar o aplicativo nem mover a tag.

O [CI após a correção](https://github.com/akioShaolin/vital-registro/actions/runs/48355823772) passou na matriz Python 3.12/3.13/3.14. A [publicação pontual via Actions](https://github.com/akioShaolin/vital-registro/actions/runs/48355988101) também passou; seu workflow temporário foi removido após o uso. Isso não comprova build ou execução Android.

## Pendências v0.3.0

- Build Linux/Colab, novo APK e build-info, tamanho/hash, manifesto e assinatura de upgrade compatível com o APK instalado.
- Instalação por cima da v0.2.0, sem desinstalar/limpar dados; conferir histórico real preservado após exportação de segurança.
- Checklist completo no Samsung Galaxy M55/Android 16: teclado/IME, gesto/botão Voltar, seleção e leitura, insets, ciclo de vida, CSV/SAF, intervalos personalizados e abertura/retorno do navegador externo, inclusive indisponibilidade e falta de rede.
- Desempenho/consumo no aparelho ainda não medidos. A matriz CI de lógica passou na main após a correção descrita acima; não equivale a validação Android.

Nenhum APK v0.3.0 foi compilado ou validado nesta tarefa. Nenhuma data de publicação ou hash v0.3.0 foi inventado. O primeiro smoke novo teve uma falha no próprio seletor de botão (encontrava o título do popup); corrigido para selecionar VitalButton. Uma geração da fixture encontrou conexão SQLite temporária ainda aberta na limpeza do Windows; foi fechada e o teste usa `closing`. As verificações finais acima passaram; não há falha conhecida de teste pendente.

---

# Validação — v0.2.0 em preparação

A v0.1.0 é o marco já publicado informado pelo autor. Sua evidência histórica está preservada abaixo. O autor forneceu metadados de um build v0.2.0 e capturas Android. Nesta revisão documental não foi executado build, inspecionado o APK ou realizado teste em aparelho.

## Verificação local da v0.2.0

Verificações em **05/10/2026**, no Windows, Python **3.13.3** e Kivy **2.3.1**:

| Verificação | Resultado |
| --- | --- |
| `python -m unittest discover -s tests -v` | 66 testes aprovados |
| `python -m compileall -q main.py vitalregistro scripts tests` | Aprovada |
| `python scripts/check_repository.py` | PASS; sintaxe do notebook, ícone e permissões preservadas |
| `python scripts/smoke_ui.py --screenshot` | PASS; CRUD dos três tipos, filtros, gráficos/toque simulado, round-trip e wheels |
| `git diff --check` | Sem erros |

O smoke inclui arraste simulado de um wheel, ano bissexto, mudança de mês/ano e limites 00:00/23:59. As capturas desktop dos wheels e do tooltip foram inspecionadas; ficam em `runtime/`, ignorado pelo Git. As versões 3.12 e 3.14 da matriz CI não foram executadas nesta rodada local.

A suíte cobre três tipos, edição/exclusão, ordem cronológica, horários distintos no mesmo dia, round-trip com valores/UUIDs/contextos/observações, UTF-8, duplicatas e conflitos, CSV inválido, rollback, banco antigo preservado, lógica dos wheels e hit-testing de pontos próximos/sobrepostos e séries distintas. SAF é exercitado com mocks, incluindo leitura/escrita, cancelamento, repetição, limites, fechamento de streams e falhas.

O smoke usa somente dados fictícios temporários. Exercita formulários específicos, CRUD, filtros, métricas/períodos, exportação repetida, prévia/confirmar e round-trip, renderização dos wheels, encaixe e mudança de mês/ano, além de toque simulado no gráfico dentro do ScrollView. Isso não comprova ergonomia de touchscreen nem integração real do SAF.

## Revisão documental para publicação

Em **06/10/2026**, no Windows/Python **3.13.3**, foram repetidos os **66 testes** (aprovados), `compileall`, `scripts/check_repository.py` (**PASS, 70 arquivos candidatos**) e as verificações de whitespace dos diffs de trabalho e do índice. O histórico v0.1.0 do changelog foi conferido sem alterações e o JSON v0.2.0 foi copiado byte a byte do arquivo fornecido. O smoke visual não foi repetido nesta revisão; seu resultado acima pertence a 05/10. Nenhum build ou teste Android foi executado.

## Evidência fornecida da v0.2.0

O [build-info.json](releases/v0.2.0/build-info.json) registra o commit `0835bab79306bbf44bf21954dff897d4f936a562`, kernel Colab 3.13.16, Python de build 3.14.7 e APK debug ARM64 de 26.326.438 bytes. O SHA-256 informado está nas [notas da release](releases/v0.2.0/RELEASE_NOTES.md); não foi recalculado aqui.

As [capturas fornecidas pelo autor](screenshots/v0.2.0/README.md), com dados fictícios autorizados, mostram histórico dos três tipos, formulários, seletores de data/hora, gráfico de glicemia, tooltip de diastólica e prévias de importação com 34 novos registros ou oito duplicatas. Isso documenta estados visíveis, sem comprovar persistência após reinício, confirmação da importação, rollback, todos os gestos ou vínculo com o hash do APK. A identificação de aparelho e a validação histórica da v0.1.0 não são automaticamente transferidas para esta versão.

## Pendências Android v0.2.0

O [checklist Android](ANDROID.md#checklist-android-v020) ainda exige execução completa e registro dos resultados, especialmente gestos dos wheels, tooltips, teclado/insets, preservação do arquivo antigo e round-trip pelo SAF. A inspeção do manifesto final e a conferência independente do binário também estão pendentes. Não há alegação de interpretação clínica ou diagnóstico.

---

## Histórico preservado — v0.1.0

## Evidência em aparelho fornecida pelo autor

Primeiro marco funcional em **30/09/2026**. Para o fechamento, o autor forneceu o [build-info.json](releases/v0.1.0/build-info.json) do APK `vitalregistro-0.1.0-arm64-v8a-debug.apk`, **26.306.986 bytes**, **DEBUG + ARM64-V8A**. Ambiente Colab Python **3.13.15**, Python de build **3.14.7**, API **36** e NDK **29**; commits e SHA-256 informado estão em [ANDROID.md](ANDROID.md#evidência-do-build-da-v010). Instalação e uso confirmados no **Samsung Galaxy M55 com Android 16**. As [quatro capturas históricas](screenshots/README.md) contêm dados fictícios e antecedem os ajustes visuais; não documentam uma nova verificação desses ajustes.

| Funcionalidade | Evidência |
| --- | --- |
| Build debug ARM64 no Colab e download | Confirmados pelo autor |
| Instalação e inicialização no Android 16 | Confirmadas pelo autor; Home capturada |
| Criação e persistência de registro | Confirmadas pelo autor |
| Histórico e apresentação compacta | Confirmados pelo autor e captura |
| Abrir gráficos e representar corretamente uma única medição | Confirmados pelo autor e captura |

O relato do autor registra esse marco; não equivale a teste independente de todas as funcionalidades. O JSON fornece os commits efetivos do projeto, p4a e Buildozer e o hash informado do artefato. O APK não foi inspecionado nem seu hash recalculado nesta revisão documental. Não foi executado novo build nesta tarefa.

## Verificações locais anteriores ao fechamento documental

Resultados registrados na revisão de código anterior, no Windows com Python 3.13.3 e Kivy 2.3.1; não são testes repetidos neste fechamento documental nem testes de hardware. A suíte independente também é executável no Python de build.

| Verificação | Resultado |
| --- | --- |
| `python -m unittest discover -s tests -v` | 35 testes aprovados |
| `python scripts/smoke_ui.py --screenshot` | Fluxos desktop e renderização da Home aprovados |
| Sintaxe Python, Bash e células do notebook | Verificada localmente |
| `python scripts/check_repository.py` | Auditoria local de candidatos, notebook, ícone e permissões |
| Ícone | RGB original preservado byte a byte; canal alfa corrigido; Home conferida no desktop |
| `.gitignore` | SQLite, CSVs de runtime, APK, ferramentas e caches excluídos; capturas fictícias permitidas |

Os testes de dados cobrem CRUD, persistência, edição de todos os campos, reordenação por data/hora histórica, datas inválidas e bissextas, peso decimal, rollback e CSV UTF-8 com vírgulas, aspas e quebras de linha. Não foi necessário duplicar esses testes.

Os testes novos verificam o cálculo da sobreposição de barras/teclado sem margem duplicada e os estados do adaptador SAF: criação do documento, UTF-8, cancelamento, repetição, operação concorrente, falhas de escrita, abertura e registro de callback. **Java, Activity e seletor são simulados**; isso não valida o SAF real no aparelho.

O smoke usa apenas dados fictícios temporários e exercita detalhes/edição, gráficos vazios, uma e múltiplas medições, pressão/pulso/peso, períodos 7/30/todos, seletores, exportações repetidas e exclusão. Os testes de seleção do Python usam subprocessos simulados, separados da evidência do build fornecida pelo autor.

## Pendente de validação em aparelho

- Confirmar a transparência no launcher e a aparência da Home no APK com os ajustes.
- Conferir topo/rodapé, Cancelar totalmente acessível, rolagem e foco com teclado aberto em Android 16; testar gestos e navegação por botões.
- Testar edição de **todos** os campos, reordenação histórica e cancelamento/confirmação de exclusão.
- Conferir sistólica/diastólica, pulso e peso, múltiplas medições e todos os períodos no aparelho.
- Exportar pelo SAF para um destino local; conferir UTF-8, vírgulas, aspas e quebras de linha; cancelar e exportar novamente.
- Suspender/retomar e encerrar o processo, inclusive com formulário e seletor abertos.
- Inspecionar manifesto final e comportamento do backup/transferência do fabricante.

As correções de layout dependem de APIs Android e ainda precisam dessa verificação real. APK debug funcional não é sinônimo de release estável ou cobertura completa de dispositivos.
