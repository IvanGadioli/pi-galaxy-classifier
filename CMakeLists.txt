cmake_minimum_required(VERSION 3.10) # versão mínima do CMAKE
project(pi-GalaxyClassifier CXX) #nomeia o projeto e declara a linguagem

set(CMAKE_CXX_STANDARD 17) #Fixa a versão do C++ e falha alto e claro se o compilador não suportar
set(CMAKE_CXX_STANDARD_REQUIRED ON)

find_package(OpenCV REQUIRED) # PROCURA NO SISTEMA O OpenCVConfig.cmake e popula as linhas abaixo

add_executable(pi-galaxy_pipeline src/main.cpp) # Declara o Executável final e de qual .cpp ele vai nascer 

target_include_directories(pi-galaxy_pipeline PRIVATE ${OpenCV_INCLUDE_DIRS})
target_link_libraries(pi-galaxy_pipeline PRIVATE ${OpenCV_LIBS})

# target_include_directories vs target_link_libraries — são dois problemas 
# diferentes! O primeiro diz pro compilador onde achar os .hpp quando ele vê 
# #include <opencv2/opencv.hpp>. O segundo diz pro linker quais bibliotecas
# .so ele precisa costurar pra que chamadas como cv::imread() realmente
# resolvam pra código de máquina de verdade. PRIVATE é o hábito correto por 
# padrão (esses requisitos não vazam pra quem depender desse alvo —
# irrelevante aqui já que não é uma lib, mas é bom já internalizar o padrão).
