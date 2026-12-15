# VitalRegistro v0.3.0 — 09/12/2026

Publicada em 09/12/2026. O APK e o JSON foram anexados no mesmo dia. [Capturas de desktop da tag](https://github.com/akioShaolin/vital-registro/tree/main/docs/screenshots/v0.3.0).

## Novidades

- **Período personalizado** em todos os gráficos, preservando 7 dias, 30 dias e todos os registros. Datas por seletores rolantes, limites inclusivos, dia único, validação e Cancelar sem alterar o filtro anterior. O intervalo permanece entre métricas e pode ser editado.
- Link **Conheça o projeto na Galeria-2048 ↗** ao final da Home, com abertura voluntária no navegador externo e mensagem em caso de falha. Sem WebView, conexões automáticas, envio de dados pessoais ou permissão de internet.

- Pressão com sistólica vermelha e diastólica azul no eixo esquerdo (mmHg); pulso roxo pontilhado com marcadores quadrados e escala independente à direita (bpm). O gráfico independente de pulso permanece disponível.
- Toque em qualquer marcador seleciona as séries do mesmo UUID. Medições distintas no mesmo minuto continuam independentes; sobreposições exatas oferecem escolha por registro.
- Painel único com data/hora, todos os valores do registro, unidades e contexto da glicemia. Observações de até três linhas renderizadas aparecem inteiras; textos maiores oferecem **Ver mais** em diálogo rolável, com **Fechar** para retornar.
- Feedback discreto de pressionar/soltar no componente `VitalButton`, sem deslocar o layout nem atrasar callbacks. Pode ser desabilitado por `VitalButton.animations_enabled = False`.
- Histórico centralizado de telas. Voltar fecha primeiro o diálogo/seletor, respeita o foco do teclado e a confirmação de descarte, retorna à tela anterior e pede confirmação de saída na Home.
- Observação solicita teclado textual multilinha com sugestões; campos numéricos solicitam teclado numérico sem sugestões de palavras. Composição, seleção e edição continuam a cargo do Kivy e do IME instalado.

## Compatibilidade

Mantidos `vitalregistro-v2.sqlite3`, schema SQLite **2**, CSV formato **2**, UUIDs e contratos de importação/exportação. Não há migração ou banco novo para a v0.3.0. A transição da v0.1.0 continua sem migração automática. Atualize preservando os dados; não desinstale nem limpe o armazenamento. O upgrade Android exige o mesmo identificador de pacote e assinatura compatível: preserve a chave usada no APK anterior. Um debug compilado em outra sessão pode usar outra chave; não resolva essa incompatibilidade apagando os dados.

Mantidos Kivy 2.3.1, commits Buildozer/p4a, Java 17, API 36, NDK 29, Python de build 3.14.7, Python embarcado 3.14.2 e ARM64-V8A. O spec muda somente a versão do aplicativo para 0.3.0. Sem novas dependências ou permissões. Licença MIT e copyright preservados.

O aplicativo permanece offline, sem conta, anúncio, assinatura, telemetria, diagnóstico ou classificação clínica. O eixo bpm é apenas uma escala visual independente.

## Testes e limitações

A tag v0.3.0 permanece no commit `95dfe4b518e1b0601ed3bdcb379640f71aae2540`. O CI dessa tag revelou um falso positivo em um teste antigo de bootstrap no Python 3.12: a asserção confundia o caminho do interpretador do runner com a versão solicitada para instalação. A correção do teste foi feita posteriormente na main, sem alterar código do aplicativo, dependências ou cadeia de build e sem mover a tag.

97 testes automatizados e ambos os smokes desktop aprovados. Resultados locais e escopo em [VALIDATION.md](https://github.com/akioShaolin/vital-registro/blob/v0.3.0/docs/VALIDATION.md). A implementação usa testes de lógica, fixture fictícia do banco v0.2.0 e smoke desktop; não há validação em hardware Android nesta revisão.

Sugestões/autocorreção dependem do Samsung Keyboard/Gboard, suas configurações e da integração SDL2/IME. Solicitar `input_type="text"` e `keyboard_suggestions=True` não comprova que um teclado realizará correção. O gesto Voltar é atendido quando entregue pelo provedor Android como evento de retorno; não foi implementada animação de predictive back. Fluxos reais, ergonomia, consumo e ciclo de vida exigem teste no Samsung Galaxy M55/Android 16.

## APK Android

| Campo | Valor |
| --- | --- |
| Arquivo | [vitalregistro-0.3.0-arm64-v8a-debug.apk](https://github.com/akioShaolin/vital-registro/releases/download/v0.3.0/vitalregistro-0.3.0-arm64-v8a-debug.apk) |
| Tamanho | 26.425.298 bytes |
| SHA-256 | `d3809b54011c9eb9d21f2820c0ee4db54279c0cc4dc05979be9073e67c00638a` |
| Origem | [commit 95dfe4b](https://github.com/akioShaolin/vital-registro/commit/95dfe4b518e1b0601ed3bdcb379640f71aae2540) · [build-info.json](https://github.com/akioShaolin/vital-registro/releases/download/v0.3.0/build-info.json) |
| Pacote | org.vitalregistro.vitalregistro |
| Versão / versionCode | 0.3.0 / 1024300 |
| Plataforma | ARM64-V8A · Android 7 ou superior · API alvo 36 |
| Assinatura | Android Debug, esquema v2 verificado |

Distribuição debug para instalação manual, fora da Google Play. O manifesto contém a entrada incompleta `android.permission.`. Não declara INTERNET nem acesso amplo ao armazenamento.

**Atualização direta bloqueada entre os APKs publicados da v0.3.0 e da v0.4.0.** O pacote é igual, mas os certificados debug são diferentes. Antes de qualquer mudança, exporte o histórico, guarde uma cópia fora do aparelho e confira o conteúdo. Não desinstale nem limpe os dados para contornar o bloqueio. Mantenha a instalação anterior até ter um APK assinado com a chave correspondente ou use outro aparelho com a v0.4.0 para importar e conferir o CSV 2.

## Galeria-2048

Conheça a história, motivação e evolução do aplicativo: [Conheça o projeto na Galeria-2048](https://www.galeria-2048.com.br/projetos/vital-registro/). O acesso à página usa a conexão do navegador externo somente por escolha do usuário; o VitalRegistro continua funcionando integralmente offline.
