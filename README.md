# Classificação Morfológica de Galáxias via PDI Clássico e Momentos de Hu

Pipeline clássico de processamento digital de imagens para extração de características morfológicas de galáxias, implementado em C++/OpenCV, com scripts auxiliares em Python para visualização.

## Estrutura
- `src/main.cpp` — pipeline principal (Gaussiano → Otsu → morfologia → contorno → Momentos de Hu)
- `CMakeLists.txt` — configuração de build
- `scripts/` — scripts Python de visualização (histograma/variância de Otsu, comparação de Momentos de Hu)
- `test_images/` — imagens de teste (sintéticas e reais, do arquivo do Telescópio Hubble)

## Compilando (C++)
\`\`\`bash
mkdir build && cd build
cmake ..
make
./pi-galaxy_pipeline <caminho_da_imagem>
\`\`\`

## Scripts Python
\`\`\`bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python scripts/visualiza_otsu.py imagem1.jpg imagem2.jpg
python scripts/compara_hu_moments.py imagem1.jpg imagem2.jpg
\`\`\`

Trabalho final da disciplina de Processamento de Imagens — IDP.
Autor: Ivanilson Gadioli Silva
