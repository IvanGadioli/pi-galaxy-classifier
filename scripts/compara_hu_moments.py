"""
compara_hu_moments.py

Roda o mesmo pipeline do main.cpp (Gaussiano -> Otsu -> morfologia ->
maior contorno -> Hu) em Python/OpenCV, para duas ou mais imagens, e
gera um grafico de barras comparando os 7 momentos de Hu (escala log).

Uso:
cd ~/Documents/pi-galaxy_classifier
python -m venv venv
source venv/bin/activate
pip install opencv-python numpy matplotlib
python -c "import cv2; print(cv2.__version__)"

    python compara_hu_moments.py imagem1.jpg imagem2.jpg [...]
"""
import sys
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def calcular_hu(caminho):
    img = cv2.imread(caminho, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Nao consegui abrir: {caminho}")

    suavizada = cv2.GaussianBlur(img, (5, 5), 0)
    _, binaria = cv2.threshold(suavizada, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

    elemento = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    limpa = cv2.morphologyEx(binaria, cv2.MORPH_OPEN, elemento)
    limpa = cv2.morphologyEx(limpa, cv2.MORPH_CLOSE, elemento)

    contornos, _ = cv2.findContours(limpa, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contornos:
        raise RuntimeError(f"Nenhum contorno encontrado em {caminho}")
    maior = max(contornos, key=cv2.contourArea)

    m = cv2.moments(maior)
    hu = cv2.HuMoments(m).flatten()

    hu_log = np.zeros(7)
    for i, v in enumerate(hu):
        sinal = -1.0 if v < 0 else 1.0
        mag = abs(v)
        hu_log[i] = -sinal * np.log10(mag) if mag > 1e-30 else 0.0

    return hu_log


def main():
    if len(sys.argv) < 3:
        print("Uso: python compara_hu_moments.py imagem1.jpg imagem2.jpg [...]")
        sys.exit(1)

    caminhos = sys.argv[1:]
    nomes = [c.split("/")[-1] for c in caminhos]
    valores = [calcular_hu(c) for c in caminhos]

    for nome, hu in zip(nomes, valores):
        print(f"{nome}: " + ", ".join(f"Hu[{i+1}]={v:.3f}" for i, v in enumerate(hu)))

    x = np.arange(7)
    largura = 0.8 / len(caminhos)
    fig, ax = plt.subplots(figsize=(9, 5))

    cores = ["#2563eb", "#dc2626", "#16a34a", "#9333ea"]
    for i, (nome, hu) in enumerate(zip(nomes, valores)):
        ax.bar(x + i * largura, hu, largura, label=nome, color=cores[i % len(cores)])

    ax.set_xticks(x + largura * (len(caminhos) - 1) / 2)
    ax.set_xticklabels([f"Hu[{i+1}]" for i in range(7)])
    ax.set_ylabel("Valor (escala log)")
    ax.set_title("Comparação dos Momentos de Hu entre galáxias")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.legend()

    plt.tight_layout()
    plt.savefig("hu_moments_comparacao.png", dpi=150)
    print("Grafico salvo em hu_moments_comparacao.png")


if __name__ == "__main__":
    main()
