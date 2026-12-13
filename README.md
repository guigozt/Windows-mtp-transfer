# Mover Fotos e Vídeos do Celular (MTP) para o PC

Script em Python para Windows que move imagens e vídeos de qualquer pasta de um celular conectado via USB (protocolo MTP) para uma pasta no computador, pulando arquivos que já existem no destino e exibindo o progresso em tempo real no terminal.

## Recursos

- Funciona com qualquer dispositivo MTP visível em **Este Computador** (sem precisar de letra de unidade como `C:` ou `D:`).
- Percorre subpastas recursivamente mantendo a organização original no destino.
- Verifica se o arquivo já existe no destino e pula automaticamente (`[PULADO]`).
- Filtra apenas imagens (`.jpg`, `.jpeg`, `.png`, `.heic`, `.raw`, `.dng`, etc.) e vídeos (`.mp4`, `.mov`, `.avi`, `.mkv`, etc.).
- Mostra logs detalhados no terminal e um resumo final com a quantidade de arquivos movidos, pulados e erros.

## Pré-requisitos

- **Sistema Operacional:** Windows
- **Python:** 3.8 ou superior
- **Dependência:** `pywin32`

Instale a dependência executando:

```powershell
pip install pywin32
```

## Antes de executar

1. Conecte o celular ao computador usando um cabo USB.
2. Desbloqueie o celular e selecione o modo **Transferência de arquivos (MTP)** na notificação USB.
3. Abra o **Explorador de Arquivos** do Windows, vá em **Este Computador** e veja o nome exato do dispositivo e das pastas até onde estão as mídias.

## Como usar

### Opção 1: Modo interativo (mais simples)

Execute o script sem argumentos:

```powershell
python main.py
```

O terminal vai pedir duas informações:
1. **Pasta de ORIGEM no celular:** copie ou digite o caminho a partir de `Este Computador` (você pode incluir ou omitir `Este Computador\`).
   - Exemplo: `Este Computador\S20 FE de Guilherme\SD card\Amor v1`
   - Exemplo: `Galaxy A54\Armazenamento interno\DCIM\Camera`
2. **Pasta de DESTINO no PC:** informe o caminho completo da pasta onde os arquivos serão salvos (ela será criada automaticamente se não existir).
   - Exemplo: `D:\g`
   - Exemplo: `C:\Users\SeuNome\Pictures\Backup_Celular`

### Opção 2: Via linha de comando

Você também pode passar os caminhos diretamente como argumentos:

```powershell
python main.py --origem "Este Computador\S20 FE de Guilherme\SD card\Amor v1" --destino "D:\g"
```

## Observações

- **Mover vs. Copiar:** o script **move** os arquivos (eles são removidos do celular após chegarem ao PC). Se quiser testar antes, faça um teste com uma pasta pequena.
- **Nomes exatos:** o nome do dispositivo e das pastas na origem deve corresponder exatamente ao que aparece no Explorador de Arquivos do Windows (maiúsculas/minúsculas não fazem diferença).

