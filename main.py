import argparse
import os
import time
import win32com.client

EXTENSOES_MIDIA = {
    # Imagens
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".heic", ".heif", ".raw", ".dng",
    # Vídeos
    ".mp4", ".mov", ".avi", ".mkv", ".3gp", ".wmv", ".m4v", ".mpeg", ".mpg"
}

# Flags do Shell.Application:
# 4 (FOF_SILENT) + 16 (FOF_NOCONFIRMATION) + 1024 (FOF_NOERRORUI)
SHELL_FLAGS = 4 | 16 | 1024


def encontrar_item_por_nome(pasta_shell, nome_alvo):
    """Procura um item pelo nome exato (ignorando maiúsculas/minúsculas) dentro de uma pasta Shell."""
    for item in pasta_shell.Items():
        if item.Name.strip().lower() == nome_alvo.strip().lower():
            return item
    return None


def dividir_caminho_origem(caminho_origem):
    """Divide o caminho MTP em partes, removendo 'Este Computador' ou 'This PC' se informado."""
    partes = [p.strip() for p in caminho_origem.replace("/", "\\").split("\\") if p.strip()]
    if partes and partes[0].lower() in {"este computador", "this pc", "meu computador"}:
        partes = partes[1:]
    if not partes:
        raise ValueError("O caminho de origem não pode estar vazio.")
    return partes


def obter_pasta_origem(shell, caminho_origem):
    """Navega em Este Computador seguindo cada pasta informada no caminho de origem."""
    partes = dividir_caminho_origem(caminho_origem)

    # 17 = ssfDRIVES (Este Computador)
    pasta_atual = shell.NameSpace(17)
    if pasta_atual is None:
        raise RuntimeError("Não foi possível acessar 'Este Computador'.")

    caminho_percorrido = ["Este Computador"]
    for i, parte in enumerate(partes):
        item = encontrar_item_por_nome(pasta_atual, parte)
        if item is None:
            dica = (
                " Verifique se o celular está conectado via USB no modo 'Transferência de arquivos (MTP)'."
                if i == 0
                else ""
            )
            raise RuntimeError(
                # pyrefly: ignore[invalid-syntax]
                f"Pasta '{parte}' não encontrada em '{'\\'.join(caminho_percorrido)}'.{dica}"
            )
        pasta_atual = item.GetFolder
        if pasta_atual is None:
            raise RuntimeError(f"'{parte}' não é uma pasta válida.")
        caminho_percorrido.append(item.Name)

    return pasta_atual, "\\".join(caminho_percorrido)


def eh_midia(nome_arquivo):
    """Verifica se o arquivo tem extensão de imagem ou vídeo."""
    _, ext = os.path.splitext(nome_arquivo)
    return ext.lower() in EXTENSOES_MIDIA


def aguardar_arquivo_destino(caminho_destino, timeout=60):
    """Aguarda o arquivo aparecer no destino após o MoveHere."""
    inicio = time.time()
    while time.time() - inicio < timeout:
        if os.path.exists(caminho_destino) and os.path.getsize(caminho_destino) > 0:
            return True
        time.sleep(0.3)
    return os.path.exists(caminho_destino)


def mover_midias_recursivo(shell, pasta_origem, destino_base, caminho_relativo, stats):
    """Percorre recursivamente a pasta MTP e move imagens e vídeos para destino_base."""
    pasta_destino_atual = os.path.join(destino_base, caminho_relativo) if caminho_relativo else destino_base
    os.makedirs(pasta_destino_atual, exist_ok=True)
    pasta_destino_shell = shell.NameSpace(pasta_destino_atual)

    itens = list(pasta_origem.Items())

    for item in itens:
        if item.IsFolder:
            nova_relativa = os.path.join(caminho_relativo, item.Name) if caminho_relativo else item.Name
            mover_midias_recursivo(shell, item.GetFolder, destino_base, nova_relativa, stats)
            continue

        nome_arquivo = item.Name
        if not eh_midia(nome_arquivo):
            continue

        caminho_final = os.path.join(pasta_destino_atual, nome_arquivo)

        if os.path.exists(caminho_final):
            stats["pulados"] += 1
            print(f"[PULADO] Já existe: {os.path.join(caminho_relativo, nome_arquivo)}")
            continue

        try:
            print(f"[MOVENDO] {os.path.join(caminho_relativo, nome_arquivo)} -> {caminho_final}")
            pasta_destino_shell.MoveHere(item, SHELL_FLAGS)

            if aguardar_arquivo_destino(caminho_final):
                stats["movidos"] += 1
                print(f"[OK] ({stats['movidos']} movidos) {nome_arquivo}")
            else:
                stats["erros"] += 1
                print(f"[AVISO] Tempo esgotado aguardando confirmação de: {nome_arquivo}")
        except Exception as e:
            stats["erros"] += 1
            print(f"[ERRO] Falha ao mover '{nome_arquivo}': {e}")


def obter_parametros():
    """Lê os caminhos via argumentos de linha de comando ou solicita ao usuário no terminal."""
    parser = argparse.ArgumentParser(
        description="Move fotos e vídeos de um dispositivo MTP (celular) para uma pasta no PC."
    )
    parser.add_argument(
        "--origem",
        help="Caminho no celular (ex: 'Este Computador\\Meu Celular\\SD card\\Fotos')"
    )
    parser.add_argument(
        "--destino",
        help="Pasta de destino no computador (ex: 'D:\\MinhasFotos')"
    )
    args = parser.parse_args()

    origem = args.origem
    if not origem:
        origem = input(
            "Digite a pasta de ORIGEM no celular (ex: Este Computador\\Meu Celular\\SD card\\DCIM): "
        ).strip()

    destino = args.destino
    if not destino:
        destino = input(
            "Digite a pasta de DESTINO no PC (ex: D:\\Fotos_Backup): "
        ).strip()

    return origem, destino


def main():
    origem, destino_base = obter_parametros()
    if not origem or not destino_base:
        print("[ERRO] Origem e destino são obrigatórios.")
        return

    os.makedirs(destino_base, exist_ok=True)
    shell = win32com.client.Dispatch("Shell.Application")

    try:
        pasta_origem, origem_resolvida = obter_pasta_origem(shell, origem)
    except (RuntimeError, ValueError) as e:
        print(f"[ERRO FATAL] {e}")
        return

    print("=== Iniciando transferência de fotos e vídeos ===")
    print(f"Origem : {origem_resolvida}")
    print(f"Destino: {os.path.abspath(destino_base)}")
    print("-" * 50)

    stats = {"movidos": 0, "pulados": 0, "erros": 0}
    mover_midias_recursivo(shell, pasta_origem, destino_base, "", stats)

    print("-" * 50)
    print("=== Resumo da Transferência ===")
    print(f"Arquivos movidos : {stats['movidos']}")
    print(f"Arquivos pulados : {stats['pulados']}")
    print(f"Erros            : {stats['erros']}")


if __name__ == "__main__":
    main()
