#include <opencv2/opencv.hpp>
#include <iostream>
#include <cmath>

cv::Mat preprocessar(const cv::Mat& imagemCinza) {
  cv::Mat suavizada;
  cv::GaussianBlur(imagemCinza, suavizada, cv::Size(5, 5), 0); // GaussianBlur(src, dst, ksize, sigmaX);

  return suavizada;
}

cv::Mat binarizarOtsu(const cv::Mat& imagemSuavizada) {
  cv::Mat binaria;
  double limiar = cv::threshold(imagemSuavizada, binaria, 0, 255, cv::THRESH_BINARY + cv::THRESH_OTSU);
  std::cout << "Limiar escolhido pelo Otsu: " << limiar << "\n";

  return binaria;
}

cv::Mat limparMorfologicamente(const cv::Mat& imagemBinaria) {
  cv::Mat resultado;
  cv::Mat elemento = cv::getStructuringElement(cv::MORPH_ELLIPSE, cv::Size(5, 5));

  cv::morphologyEx(imagemBinaria, resultado, cv::MORPH_OPEN, elemento); //cv::morphologyEx(src, dst, OPERACAO, kernel)
  cv::morphologyEx(resultado, resultado, cv::MORPH_CLOSE, elemento);

  return resultado;
}

bool extrairMaiorContorno(const cv::Mat& imagemBinaria, std::vector<cv::Point>& contornoMaior) {
  std::vector<std::vector<cv::Point>> contornos;
  cv::findContours(imagemBinaria, contornos, cv::RETR_EXTERNAL, cv::CHAIN_APPROX_SIMPLE);

  if (contornos.empty()) return false;

  size_t indiceMaior = 0;
  double areaMaior = 0;
  for (size_t i = 0; i < contornos.size(); ++i) {
    double area = cv::contourArea(contornos[i]);
    if (area > areaMaior) {
      areaMaior = area;
      indiceMaior = i;
    }
  }
  contornoMaior = contornos[indiceMaior];

  std::cout << "Contornos: " << contornos.size() << " | maior area: " << areaMaior << " no indice " << indiceMaior << "\n";

  return true;
}

struct HuFeatures {
  double values[7];
};

HuFeatures calcularMomentosDeHu(const std::vector<cv::Point>& contorno) {
  cv::Moments m = cv::moments(contorno);
  double hu[7];
  cv::HuMoments(m, hu);

  HuFeatures features;
  for (int i = 0; i < 7; i++) {
    double valor = hu[i];
    double sinal = (valor < 0) ? -1.0 : 1.0;
    double magnitude = std::abs(valor);
    features.values[i] = (magnitude > 1e-30) ? -sinal * std::log10(magnitude) : 0.0;
  }

  return features;
}

int main (int argc, char *argv[]) {
  if (argc < 2) {
    std::cerr << "Uso: " << argv[0] << " <caminho_da_imagem>\n";
    return 1;
  } 

  cv::Mat imagem = cv::imread(argv[1], cv::IMREAD_COLOR); // Devolve BGR( Blue, Green and Red)
  if (imagem.empty()) {
    std::cerr << "Erro: não foi possível abrir a imagem " << argv[1] << "\n";
    return 1;
  }

  cv::Mat cinza;
  cv::cvtColor(imagem, cinza, cv::COLOR_BGR2GRAY); // cvtColor não faz uma média simples, mas aplica pesos proprios para o olho humano

  cv::Mat suavizada = preprocessar(cinza);
  cv::imwrite("teste_suavizada.png", suavizada);

  cv::Mat binaria = binarizarOtsu(suavizada);
  cv::imwrite("teste_binarizada.png", binaria);

  cv::Mat morfologico = limparMorfologicamente(binaria);
  cv::imwrite("teste_morfologica.png", morfologico);

  std::vector<cv::Point> contorno;
  if (!extrairMaiorContorno(morfologico, contorno)) {
    std::cerr << "Nenhum contorno encontrado. \n";

    return 1;
  }

  HuFeatures hu = calcularMomentosDeHu(contorno);
  std::cout << "Area do contorno principal: " << cv::contourArea(contorno) << " px^2\n";
  std::cout << "Momentos de Hu (escala log):\n";
  for (int i = 0; i < 7; ++i) {
    std::cout << " Hu[" << i + 1 << "] = " << hu.values[i] << "\n";
  }

  cv::Mat comContorno = imagem.clone();
  cv::drawContours(comContorno, std::vector<std::vector<cv::Point>>{contorno}, -1, cv::Scalar(0, 0, 255), 2); //drawContours(imagem_destino, lista_de_contornos, indice, cor, espessura) 
  cv::imwrite("teste_contorno.png", comContorno);

  cv::imwrite("teste_cinza.png", cinza);
  std::cout << "OK - imagem " << imagem.cols << "x" << imagem.rows << " convertida.\n";

  return 0;
}
