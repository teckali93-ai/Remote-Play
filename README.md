# Remote Play

Protótipo de **streaming de tela + controle remoto por toque** para jogar split-screen em dois dispositivos usando um único PC como host.

## Como funciona

1. O **PC** roda o jogo em tela cheia (ou janela) com resolução 1366×768.
2. Um servidor Python captura a tela e transmite como MJPEG pelo Wi-Fi.
3. O **celular (Android 32-bit)** abre o app, exibe a tela do PC e envia toques de volta.
4. O PC injeta os toques como cliques do mouse nas coordenadas proporcionais.

## Estrutura

```
Remote-Play/
├── pc_server.py              # Servidor no PC (Windows)
├── requirements-pc.txt       # Dependências do PC
├── android_app/              # Projeto Android Studio (APK 32-bit)
│   ├── build.gradle
│   ├── settings.gradle
│   └── app/
│       ├── build.gradle
│       ├── src/main/AndroidManifest.xml
│       ├── src/main/java/com/example/remoteplay/MainActivity.kt
│       ├── src/main/res/layout/activity_main.xml
│       └── src/main/res/values/{strings,styles}.xml
├── .github/workflows/build.yml # GitHub Actions: compila o APK automaticamente
└── README.md
```

## Rodar no PC

```bash
pip install -r requirements-pc.txt
python pc_server.py
```

Anote o IP do seu PC na rede (ex: `192.168.1.15`).  
O servidor escuta na porta **5000**.

## Rodar no celular

1. Gere o APK via GitHub Actions (veja abaixo) ou abra o `android_app/` no Android Studio.
2. Instale o APK no celular (apenas ARM 32-bit / `armeabi-v7a`).
3. Abra o app. Ele conecta em `http://<IP-DO-PC>:5000/`.
   - Edite `android_app/app/src/main/java/com/example/remoteplay/MainActivity.kt` e coloque o IP real do seu PC.
4. Toque na tela do celular: clica no PC na posição tocada.

## Requisitos de rede

- PC e celular devem estar na **mesma rede Wi-Fi**.
- Para jogar pela internet, é necessário abrir/encaminhar a porta 5000 no roteador do PC ou usar um túnel (ngrok, Tailscale, etc.).

## GitHub Actions (build do APK)

O workflow em `.github/workflows/build.yml` compila o APK debug automaticamente a cada push ou quando disparado manualmente (`workflow_dispatch`).

Após o build, baixe o artefato `remote-play-apk` na aba **Actions** do repositório.

## Limitações do protótipo

- Vídeo apenas (sem áudio).
- Toque de um dedo = clique esquerdo do mouse.
- Sem teclado físico / gamepad remoto ainda.
- Latência depende da rede Wi-Fi local.
