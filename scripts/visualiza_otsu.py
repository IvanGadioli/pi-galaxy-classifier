"""
visualiza_otsu.py

Gera um grafico com o histograma de intensidades e a curva de variancia
ENTRE classes do metodo de Otsu, para uma ou mais imagens. Usa o mesmo
pre-processamento (Gaussiano 5x5) do pipeline em C++, para consistencia
metodologica entre o codigo principal e essa visualizacao auxiliar.

Uso:
cd ~/Documents/pi-galaxy_classifier
python -m venv venv
source venv/bin/activate
pip install opencv-python numpy matplotlib
python -c "import cv2; print(cv2.__version__)"

    python visualiza_otsu.py imagem1.jpg [imagem2.jpg ...]

Requisitos:
    pip install opencv-python numpy matplotlib
"""
import sys
import cv2
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def variancia_entre_classes(imagem_cinza):
    """Calcula sigma_b^2(t) para todo t, usando somas cumulativas (O(L))."""
    hist = cv2.calcHist([imagem_cinza], [0], None, [256], [0, 256]).flatten()
    hist = hist / hist.sum()

    niveis = np.arange(256)
    between = np.zeros(256)
    soma_total = (niveis * hist).sum()

    w0 = 0.0
    soma0 = 0.0
    for t in range(255):
        w0 += hist[t]
        soma0 += t * hist[t]
        w1 = 1.0 - w0
        if w0 == 0 or w1 == 0:
            continue
        mu0 = soma0 / w0
        mu1 = (soma_total - soma0) / w1
        between[t] = w0 * w1 * (mu0 - mu1) ** 2

    return hist, between


def processar(caminho):
    img = cv2.imread(caminho, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Nao consegui abrir: {caminho}")
    img = cv2.GaussianBlur(img, (5, 5), 0)  # mesmo passo do main.cpp
    t_otsu, _ = cv2.threshold(img, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    hist, between = variancia_entre_classes(img)
    return hist, between, t_otsu


def main():
    if len(sys.argv) < 2:
        print("Uso: python visualiza_otsu.py imagem1.jpg [imagem2.jpg ...]")
        sys.exit(1)

    caminhos = sys.argv[1:]
    n = len(caminhos)
    fig, axes = plt.subplots(2, n, figsize=(5.5 * n, 6.5))
    if n == 1:
        axes = axes.reshape(2, 1)

    for col, caminho in enumerate(caminhos):
        hist, between, t_otsu = processar(caminho)
        t_idx = int(np.argmax(between))
        nome = caminho.split("/")[-1]

        ax_hist = axes[0, col]
        ax_hist.bar(np.arange(256), hist, width=1.0, color="#4a4a4a")
        ax_hist.axvline(t_otsu, color="crimson", linewidth=2, label=f"limiar Otsu = {t_otsu:.0f}")
        ax_hist.set_title(f"{nome}\nHistograma de intensidades")
        ax_hist.set_xlabel("intensidade do pixel (0-255)")
        ax_hist.set_ylabel("frequencia (normalizada)")
        ax_hist.legend(fontsize=8)

        ax_var = axes[1, col]
        ax_var.plot(np.arange(256), between, color="#2563eb")
        ax_var.axvline(t_idx, color="crimson", linewidth=2, linestyle="--")
        ax_var.scatter([t_idx], [between[t_idx]], color="crimson", zorder=5)
        ax_var.set_title(r"Variancia entre classes $\sigma_b^2(t)$")
        ax_var.set_xlabel("limiar candidato t")
        ax_var.set_ylabel(r"$\sigma_b^2(t)$")

        print(f"{nome}: limiar Otsu = {t_otsu:.0f}")

    plt.tight_layout()
    plt.savefig("otsu_histograma.png", dpi=150)
    print("Grafico salvo em otsu_histograma.png")


if __name__ == "__main__":
    main()
