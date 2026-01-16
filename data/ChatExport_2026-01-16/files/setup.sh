#!/bin/bash

echo ">>> Construindo imagem Docker do HuMo AI..."
docker build -t humoai .

echo ">>> Criando container..."
docker run --gpus all -it --name humo_container -v $(pwd)/data:/workspace/HuMo/data humoai bash
