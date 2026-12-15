# VitalRegistro v0.4.0

Agora é possível registrar saturação e comparar duas grandezas no mesmo intervalo. O aplicativo continua offline, sem conta ou telemetria e sem interpretação clínica.

## Novidades

- Registre SpO₂ em porcentagem, pulso, data, hora e observação. A curva de pulso reúne oxímetro e aparelho de pressão mantendo o UUID de cada medição.
- Escolha até duas grandezas entre pressão, pulso, saturação, glicemia e peso. Cada eixo tem sua unidade. Sistólica e diastólica usam o mesmo eixo. Pulso é independente.
- Filtre por 7 dias, 30 dias, todo o histórico ou período personalizado. Combine contextos de glicemia. Meus Registros aceita as cinco grandezas simultaneamente.
- Explore com pinça, toque duplo e arraste horizontal. A casa restaura o período. Toque em um ponto para ver os registros visíveis daquele minuto, expanda as notas e toque fora para fechar.
- Os ícones de lua/sol e alto-falante controlam preferências locais persistentes. Botões têm retorno visual e sonoro. Voltar usa também a API de retorno do Android 13 ou posterior.

## APK Android

| Campo | Valor |
| --- | --- |
| Arquivo | [vitalregistro-0.4.0-arm64-v8a-debug.apk](https://github.com/akioShaolin/vital-registro/releases/download/v0.4.0/vitalregistro-0.4.0-arm64-v8a-debug.apk) |
| Tamanho | 26.449.370 bytes |
| SHA-256 | `9dbc6e61d8fa0ee21028b1dc8885e0083b4373c914efdd5f091eb0c2d6781298` |
| Origem | [commit e4bff3c](https://github.com/akioShaolin/vital-registro/commit/e4bff3c71c3d0878513a020c9eff5488b68ad7ba) · [build-info.json](https://github.com/akioShaolin/vital-registro/releases/download/v0.4.0/build-info.json) |
| Pacote | org.vitalregistro.vitalregistro |
| Versão / versionCode | 0.4.0 / 1024400 |
| Plataforma | ARM64-V8A · Android 7 ou superior · API alvo 36 |
| Assinatura | Android Debug, esquema v2 verificado |

Distribuição debug para instalação manual, fora da Google Play. O manifesto contém a entrada incompleta `android.permission.`. Não declara INTERNET nem acesso amplo ao armazenamento.

**Atualização direta bloqueada entre os APKs publicados da v0.3.0 e da v0.4.0.** O pacote é igual, mas os certificados debug são diferentes. Antes de qualquer mudança, exporte o histórico, guarde uma cópia fora do aparelho e confira o conteúdo. Não desinstale nem limpe os dados para contornar o bloqueio. Mantenha a instalação anterior até ter um APK assinado com a chave correspondente ou use outro aparelho com a v0.4.0 para importar e conferir o CSV 2.

## Instalação e dados

Em aparelho compatível sem instalação anterior, compare o SHA-256, abra o APK baixado e siga a confirmação do instalador. Autorize a origem somente se necessário e revogue a autorização depois. Se o banco anterior estiver acessível em uma atualização compatível, a aplicação faz cópia local e migra o schema 2 para 3. Exporta CSV 3 e importa CSV 2 ou 3. CSV da v0.1.0 continua incompatível. Confira a prévia antes de confirmar. O armazenamento local não possui criptografia própria.

## Validação

O proprietário aprovou manualmente a v0.4.0 no Samsung Galaxy M55. Não há relatório individual de todos os gestos, teclados, operações SAF ou migração em aparelho. No desktop passaram 107 testes e dois testes de interface. [Galeria](https://github.com/akioShaolin/vital-registro/tree/main/docs/screenshots/v0.4.0) · [Validação](https://github.com/akioShaolin/vital-registro/blob/main/docs/VALIDATION.md).

[Conheça o projeto na Galeria-2048](https://www.galeria-2048.com.br/projetos/vital-registro/)
