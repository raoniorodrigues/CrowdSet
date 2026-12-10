# BoiNc2App

Aplicativo Android local-first para cifras e repertorios, com interface web embarcada. O produto nao depende de nuvem, CDN ou conta online obrigatoria.

## Estado atual (2026-12-10)

O APK debug compila e foi instalado/inspecionado no emulador. A Home segue a referencia `references/design/screens/01-home.png`, tem navegacao Início/Cifras/Sets/Palco/ADM e consulta contagens SQLite locais. No estado do workspace, os numeros reais sao 0 cifras e 0 repertorios: `legacy/` contem apenas um marcador, sem corpus.

As demais telas indicam explicitamente o que continua pendente. CRUD, importacao/migracao, busca com resultados, parser e leitura de cifras, sincronizacao, Nearby, HID, backup e paridade do legado ainda nao estao implementados. A tabela SQLite inicial e provisoria; nao representa o schema final.

## Desenvolvimento

- `npm.cmd run build` compila TypeScript e web.
- `npm.cmd run android:debug` sincroniza Capacitor e gera `android/app/build/outputs/apk/debug/app-debug.apk`.
- `home-android.png` registra a validacao visual atual no emulador.

Use `PLANS.md` e os documentos de `docs/` para gates, riscos e evidencias. O prototipo HTML e as capturas sao referencias visuais; os dados exibidos pelo prototipo sao ficticios e nao foram importados para o app.
