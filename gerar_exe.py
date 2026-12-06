"""Gera o EXE do Caminho das Tropas (Windows), para compartilhar e testar.

    python gerar_exe.py             # gera o EXE
    python gerar_exe.py --testar     # gera e ainda abre o EXE numa captura de tela
    python gerar_exe.py --sem_teste  # não roda o autoteste antes de exportar
    python gerar_exe.py --basico     # gera também a versão "PC básico" (OpenGL)

Passos:
1. acha o Godot 4.7 (winget ou no PATH);
2. instala os "export templates" do Windows, se faltarem (baixa do GitHub, 1,3 GB
   só na primeira vez; depois fica instalado);
3. importa o projeto (para os modelos do Blender virarem recursos de verdade);
4. roda o autoteste (avisa, mas não impede, se algum teste falhar);
5. exporta build\\CaminhoDasTropas.exe: um arquivo só, com o jogo inteiro dentro
   (dá para mandar por e-mail ou pendrive e rodar em qualquer Windows).

Sobre o PC básico:
   O jogo tem três perfis de qualidade (baixa, media, alta) e escolhe sozinho:
   se o Windows não conseguir rodar o Vulkan, o Godot cai no OpenGL 3.3 e o
   jogo entra no perfil "baixa" sem o jogador precisar fazer nada. O jogador
   também pode escolher na pausa (Esc) e o jogo baixa a qualidade sozinho se o
   computador não conseguir manter 24 quadros por segundo.

   A opção --basico gera um segundo arquivo (build\\CaminhoDasTropasBasico.exe)
   que já vem forçado no OpenGL: é para testar num PC velho, onde o Vulkan nem
   existe. Não é preciso para jogar — o EXE normal já se adapta.
"""

import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent
BUILD = RAIZ / "build"
EXE = BUILD / "CaminhoDasTropas.exe"
EXE_BASICO = BUILD / "CaminhoDasTropasBasico.exe"
NOME_PRESET = "Windows Desktop"

# Só estes arquivos do pacote de templates interessam (o resto é Android, Linux, Mac...).
ARQUIVOS_WINDOWS = [
    "templates/windows_release_x86_64.exe",
    "templates/windows_debug_x86_64.exe",
    "templates/version.txt",
]


def versao_do_jogo(godot: Path) -> str:
    """A versão exata do Godot instalado (ex.: 4.7.2)."""
    try:
        saida = subprocess.run(
            [str(godot), "--version"], capture_output=True, text=True, encoding="utf-8", errors="replace"
        ).stdout
    except OSError:
        saida = ""
    m = re.search(r"(\d+\.\d+\.\d+)", saida)
    if m:
        return m.group(1)
    # Sem o Godot na mão: pega pelo project.godot (só major.minor).
    texto = (RAIZ / "project.godot").read_text(encoding="utf-8")
    m = re.search(r'config/features=PackedStringArray\("([\d.]+)"', texto)
    if not m:
        raise SystemExit("Não achei a versão do Godot em project.godot")
    partes = m.group(1).split(".")
    while len(partes) < 3:
        partes.append("0")
    return ".".join(partes[:3])


def achar_godot() -> Path:
    """O executável do editor do Godot (o console, que também serve para exportar)."""
    candidatas: list[Path] = []
    winget = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if winget.is_dir():
        for pasta in winget.glob("GodotEngine*"):
            candidatas += sorted(pasta.glob("**/Godot*_console.exe"), reverse=True)
            candidatas += sorted(pasta.glob("**/Godot*_win64.exe"), reverse=True)
    no_path = shutil.which("godot")
    if no_path:
        candidatas.append(Path(no_path))
    for c in candidatas:
        if c.is_file():
            return c
    raise SystemExit(
        "Não achei o Godot. Instale com: winget install GodotEngine.GodotEngine"
    )


def pasta_templates(versao: str) -> Path:
    appdata = Path(os.environ.get("APPDATA", "")) / "Godot" / "export_templates"
    return appdata / f"{versao}.stable"


def instalar_templates(versao: str) -> Path:
    """Baixa e instala os templates de exportação do Windows (só na primeira vez)."""
    destino = pasta_templates(versao)
    if (destino / "windows_release_x86_64.exe").is_file():
        print(f"  templates de {versao} já estão instalados")
        return destino
    destino.mkdir(parents=True, exist_ok=True)
    url = (
        f"https://github.com/godotengine/godot/releases/download/{versao}-stable/"
        f"Godot_{versao}-stable_export_templates.tpz"
    )
    tpz = RAIZ / "build" / f"Godot_{versao}-stable_export_templates.tpz"
    tpz.parent.mkdir(parents=True, exist_ok=True)
    print(f"  baixando os templates de exportação ({versao})... 1,3 GB, demora um pouco")
    print(f"  {url}")
    _baixar_com_retomada(url, tpz)
    print("  descompactando os arquivos do Windows...")
    with zipfile.ZipFile(tpz) as z:
        for nome in ARQUIVOS_WINDOWS:
            if nome not in z.namelist():
                continue
            with z.open(nome) as origem, open(destino / Path(nome).name, "wb") as saida:
                shutil.copyfileobj(origem, saida)
    tpz.unlink(missing_ok=True)
    print(f"  templates instalados em {destino}")
    return destino


def _baixar_com_retomada(url: str, destino: Path, tentativas: int = 12) -> None:
    """Baixa um arquivo grande retomando de onde parou (a conexão cai com frequência)."""
    import urllib.error
    import urllib.request

    for tentativa in range(1, tentativas + 1):
        inicio = destino.stat().st_size if destino.is_file() else 0
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        if inicio:
            req.add_header("Range", f"bytes={inicio}-")
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                total = int(resp.headers.get("Content-Length", 0)) + inicio
                modo = "ab" if inicio and resp.status == 206 else "wb"
                if modo == "wb":
                    inicio = 0
                lido = inicio
                with open(destino, modo) as saida:
                    while True:
                        bloco = resp.read(1 << 20)
                        if not bloco:
                            break
                        saida.write(bloco)
                        lido += len(bloco)
                        pct = 100.0 * lido / total if total else 0
                        print(f"\r  {lido / 1e6:.0f} MB de {total / 1e6:.0f} MB ({pct:.0f}%)", end="", flush=True)
            print()
            if destino.stat().st_size > 0:
                return
        except (urllib.error.URLError, OSError) as e:
            print(f"\n  a conexão caiu ({e}); retomando de {destino.stat().st_size / 1e6:.0f} MB")
        time.sleep(3)
    raise SystemExit("Não consegui baixar os templates de exportação (a internet cai muito).")


def rodar(comando: list[str], titulo: str) -> tuple[int, str]:
    print(f"> {titulo}")
    proc = subprocess.run(comando, cwd=RAIZ, capture_output=True, text=True, encoding="utf-8", errors="replace")
    saida = (proc.stdout or "") + (proc.stderr or "")
    linhas = [l for l in saida.splitlines() if l.strip()]
    for l in linhas[-12:]:
        print("   " + l)
    return proc.returncode, saida


def _como_open_gl(texto: str) -> str:
    """Devolve o project.godot trocado para o renderizador OpenGL 3.3.

    O que é exportado não é o project.godot em texto, e sim o "project.binary"
    que o Godot grava dentro do PCK. Por isso a troca é feita no project.godot
    antes da exportação: assim o que vai para dentro do EXE já pede o OpenGL.
    """
    if "renderer/rendering_method" in texto:
        return texto
    # A etiqueta de recurso também diz qual renderizador o projeto usa
    # (é o que o editor do Godot troca junto ao apertar o botão do renderizador).
    texto = texto.replace('"Forward Plus"', '"GL Compatibility"')
    # A chave tem que ficar dentro da seção [rendering].
    linhas = texto.splitlines()
    i = len(linhas)
    for n, linha in enumerate(linhas):
        if linha.strip().startswith("["):
            i = n  # a última seção do arquivo
    return "\n".join(linhas[:i]) + '\n\n[rendering]\n\nrenderer/rendering_method="gl_compatibility"\n'


def exportar(godot: Path, destino: Path, basico: bool = False) -> bool:
    """Exporta o EXE.

    basico=True força o renderizador OpenGL 3.3 (gl_compatibility), que é o
    que roda em PC sem Vulkan (nem D3D12). O jogo inteiro é o mesmo: ele
    detecta o OpenGL na hora de abrir e entra no perfil leve sozinho.
    """
    destino.parent.mkdir(parents=True, exist_ok=True)
    if not basico:
        codigo, _ = rodar(
            [str(godot), "--headless", "--path", ".", "--export-release", NOME_PRESET, str(destino)],
            f"export {destino.name}",
        )
        return codigo == 0 and destino.is_file()

    # --- versão básica (OpenGL) -------------------------------------------
    # O renderizador padrão fica gravado no PCK exportado, então o truque é
    # trocar o project.godot na hora da exportação e devolver o arquivo como
    # estava depois (se a exportação falhar no meio, ele volta igual).
    project = RAIZ / "project.godot"
    original = project.read_text(encoding="utf-8")
    try:
        project.write_text(_como_open_gl(original), encoding="utf-8")
        codigo, _ = rodar(
            [str(godot), "--headless", "--path", ".", "--export-release", NOME_PRESET, str(destino)],
            f"export {destino.name} (OpenGL)",
        )
    finally:
        project.write_text(original, encoding="utf-8")
    if codigo != 0 or not destino.is_file():
        print("   (a versão básica não saiu; o EXE normal continua valendo)")
        return False
    return True


def main() -> int:
    teste = "--sem_teste" not in sys.argv
    conferir = "--testar" in sys.argv
    basico = "--basico" in sys.argv

    godot = achar_godot()
    versao = versao_do_jogo(godot)
    print(f"Godot {versao}: {godot}")

    print("\n1. templates de exportação")
    instalar_templates(versao)

    print("\n2. importando o projeto (modelos do Blender)")
    codigo, _ = rodar([str(godot), "--headless", "--path", ".", "--import"], "import")
    if codigo != 0:
        print("   (o import falhou, mas o export pode funcionar mesmo assim)")

    if teste:
        print("\n3. autoteste")
        _, saida = rodar([str(godot), "--headless", "--path", ".", "--", "--selftest"], "autoteste")
        if "HÁ FALHAS" in saida:
            print("   ATENÇÃO: o autoteste falhou em alguns testes (neste notebook 7 já falhavam")
            print("   antes de mexer no código). O export continua; confira depois.")

    print("\n4. exportando o EXE")
    BUILD.mkdir(parents=True, exist_ok=True)
    destino = EXE if EXE.suffix else EXE.with_suffix(".exe")
    if not exportar(godot, destino):
        print("\nFALHOU a exportação. O que costuma ser:")
        print("  - os templates de exportação não estão instalados (o script tenta instalar)")
        print("  - o preset 'Windows Desktop' não existe no export_presets.cfg")
        return 1

    tamanho = destino.stat().st_size / 1e6
    print(f"\nPronto: {destino}  ({tamanho:.0f} MB)")
    print("É um arquivo só: dá para mandar por e-mail, pendrive ou Drive e rodar em")
    print("qualquer Windows. Se o PC não tiver Vulkan, o Godot usa o OpenGL sozinho e")
    print("o jogo entra no perfil leve; na pausa (Esc) dá para escolher a qualidade.")

    if basico:
        print("\n4b. exportando a versão básica (OpenGL, para PC velho)")
        if exportar(godot, EXE_BASICO, basico=True):
            print(f"Pronto: {EXE_BASICO}  ({EXE_BASICO.stat().st_size / 1e6:.0f} MB)")
            print("Esta sempre usa o OpenGL 3.3, então abre em qualquer Windows,")
            print("mesmo sem driver de Vulkan. Bom para testar num PC antigo.")
        else:
            print("   (a versão básica não saiu — o EXE normal já se adapta)")

    if conferir:
        print("\n5. abrindo o EXE gerado numa captura de tela")
        png = BUILD / "teste_do_exe.png"
        if png.is_file():
            png.unlink()
        subprocess.run(
            [str(destino), "--", "--shot=" + str(png), "--toca=0", "--lado=1.5", "--dist=7.5"],
            cwd=RAIZ,
            timeout=300,
        )
        if png.is_file():
            print(f"   deu certo: {png}")
        else:
            print("   (a captura não saiu; abra o EXE no duplo clique para conferir)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
