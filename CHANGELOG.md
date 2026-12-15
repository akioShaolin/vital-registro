# Changelog

Mudanças relevantes, em estrutura inspirada no Keep a Changelog. As versões 0.x são de desenvolvimento. Veja a [política de versionamento](docs/VERSIONING.md).

## [Unreleased]

## [0.4.0] - 2026-12-15

### Novas funcionalidades
- Saturação com pulso do oxímetro. Série de pulso compartilhada com pressão. Tema e som persistentes.

### Melhorias
- Até duas grandezas em eixos independentes, seleção por horário, pinça, toque duplo, deslocamento e restauração. Histórico com os mesmos filtros sem limite de duas grandezas.

### Correções
- Integração de Voltar com a API 33+ e filtragem de Build Tools preliminares no processo de compilação.

### Compatibilidade
- Migração transacional do schema 2 para 3 com cópia local. Exportação CSV 3 e leitura de CSV 2 e 3. **Certificados debug diferentes impedem atualizar diretamente o APK da v0.3.0.** Exporte antes de qualquer mudança.

### Alterações técnicas
- Preferências locais separadas das medições, clique WAV empacotado e lógica de eixos independente da interface. API 36 e NDK 29 mantidos.

### Validação
- 107 testes e dois smokes desktop aprovados. Aprovação manual geral do autor no Samsung Galaxy M55. [Evidências e limites](docs/VALIDATION.md).

## [0.3.0] - 2026-12-09

Código-fonte, APK e build-info disponíveis. Veja as [notas](docs/releases/v0.3.0/RELEASE_NOTES.md).

### Added

- Período personalizado em todas as métricas, com seletores rolantes, dias inicial/final inclusivos, validação, cancelamento sem alterar o filtro e edição posterior.
- Link voluntário para a Galeria-2048 na Home, README e notas; abertura externa com tratamento de falha, sem WebView ou novas permissões.
- Pulso roxo pontilhado e eixo bpm independente no gráfico de pressão; seleção conjunta das séries pelo UUID.
- Painel completo com observação medida por linhas renderizadas e leitura integral em diálogo rolável, também no histórico.
- Feedback curto e desabilitável em VitalButton; testes de dados v0.2.0, escalas, seleção, navegação e smoke v0.3.0.

### Fixed

- Histórico centralizado de telas, retorno ao contexto anterior, prioridade de modais/teclado, descarte e confirmação de saída na Home.
- Observações solicitam teclado textual multilinha e sugestões; campos numéricos usam configuração distinta. IME real ainda exige teste no aparelho.

### Compatibility

- Mantidos banco `vitalregistro-v2.sqlite3`, schema 2, CSV 2, UUIDs, cadeia Android, dependências, permissões e licença MIT. Nenhum novo build ou teste Android foi executado nesta revisão.

## [0.2.0] - 2026-10-06

Data de publicação definida pelo autor: **06/10/2026**. Notas preparadas para a publicação no GitHub. Veja as [notas da release](docs/releases/v0.2.0/RELEASE_NOTES.md).

### Added

- Medições independentes de pressão arterial/pulso, peso e glicemia em mg/dL, com timestamps próprios e contextos de glicemia.
- Escolha de tipo, formulários específicos e histórico geral filtrável, com edição e exclusão por registro.
- Gráfico de glicemia e seleção por toque/clique dos pontos de todas as métricas, com tolerância e identificação da série; escolha explícita em sobreposições exatas.
- Seletores rolantes reutilizáveis de dia/mês/ano e hora/minuto, sem teclado, com encaixe e correção de dias por mês/ano bissexto.
- CSV formato 2 com UUID persistente, timestamp ISO local e importação via prévia/confirmar; SAF no Android e seletor desktop.
- Detecção de duplicatas idênticas e conflitos de UUID, validação integral antes de gravar e transação com rollback.
- Testes de round-trip, novos tipos, UUID/conflitos, falhas de importação, pickers, seleção de pontos e SAF simulado; smoke desktop ampliado.

### Changed

- Novo schema 2 em `vitalregistro-v2.sqlite3`; banco antigo preservado com aviso, sem migração nem importação de CSV v0.1.0.
- Versão do aplicativo e do pacote Android preparada como 0.2.0. Dependências, SDK/NDK/Java/p4a, permissões e insets preservados.
- Documentação do [CSV e schema](docs/CSV.md), recursos novos e limites de validação.

### Validation

Testes locais e smoke são registrados em [VALIDATION.md](docs/VALIDATION.md). O [build-info fornecido pelo autor](docs/releases/v0.2.0/build-info.json) registra o APK debug ARM64 de 26.326.438 bytes, produzido pelo commit `0835bab79306bbf44bf21954dff897d4f936a562`. As capturas Android documentam estados da interface; não comprovam todos os fluxos nem vinculam as imagens a esse binário. O fechamento documental é posterior ao commit do build. Nenhum novo APK foi compilado ou inspecionado nesta revisão.

## [0.1.0] - 2026-09-30

### Fixed

- Fundo externo preto do ícone convertido em transparência, preservando dimensões e canais RGB originais; Home e launcher continuam referenciando o mesmo asset.
- Área de conteúdo ajustada ao espaço ocupado por barras, recortes de tela e teclado Android; margem adicional no fim da rolagem e foco visível no formulário.
- Seletores dos gráficos seguem a paleta existente e não repetem o valor atual no menu.
- Largura do eixo vertical calculada pelas labels; mantido apenas um ponto por série quando há uma medição.
- Falha ao registrar o callback de exportação não deixa a operação permanentemente bloqueada.

### Changed

- README com capturas reais e documentação do armazenamento exclusivamente local.
- Registro separado de evidência Android fornecida pelo autor e verificações locais.
- Notebook salva metadados e hashes dos próximos APKs em `bin/build-info.json`.
- Testes de área segura e adaptação SAF, além de smoke para métricas/períodos e exportações repetidas.

Os ajustes acima constam do commit `895c3dc2a1cff899107797aa92c391f79b14af91`, identificado no build-info fornecido para a v0.1.0. Sua presença no código não comprova validação visual ou de todos os fluxos em aparelho. Versões da cadeia de build e permissões Android preservadas.

### Fechamento documental

- Documentação da v0.1.0 consolidada com Samsung Galaxy M55, ambiente efetivo e cópia do `build-info.json`; sem alterações funcionais ou de dependências.
- Guia de contribuição distingue execução local, CI, kernel Colab, ambiente de build e Python embarcado no APK.

O fechamento documental pertence à v0.1.0, mas é posterior ao commit que produziu o APK acima. O commit de documentação não substitui o commit do build registrado no JSON, nem representa uma nova compilação ou validação em hardware.

### Added

- Registro de pressão sistólica/diastólica, pulso, peso decimal e observações.
- Data e horário editáveis, inclusive para medições históricas.
- Persistência local SQLite, histórico, detalhes, edição e exclusão com confirmação.
- Gráficos de pressão, pulso e peso, com períodos de 7 dias, 30 dias e todo o histórico.
- Exportação CSV UTF-8; integração Android por Storage Access Framework implementada.
- Build Android por Google Colab, kernel 3.13.15 e ambiente de compilação isolado.
- Testes de lógica, smoke desktop, CI e documentação do projeto.

### Validated

Confirmado pelo autor no **Samsung Galaxy M55 com Android 16**:

- APK debug ARM64 compilado no Colab e baixado: `vitalregistro-0.1.0-arm64-v8a-debug.apk`, 26.306.986 bytes, conforme o [build-info.json](docs/releases/v0.1.0/build-info.json).
- Instalação e inicialização do aplicativo.
- Criação e persistência de registro.
- Visualização do registro no histórico.
- Abertura da tela de gráficos e representação correta de um gráfico contendo apenas uma medição.

Edição/exclusão, exportação CSV no seletor Android, todos os períodos/métricas, teclado e ciclo de vida ainda não foram confirmados em aparelho. O artefato é **DEBUG + ARM64-V8A**, primeiro marco funcional, sem indicação de estabilidade ou prontidão para Google Play. Nenhuma tag ou GitHub Release foi criada neste fechamento documental. Veja [VALIDATION.md](docs/VALIDATION.md).
