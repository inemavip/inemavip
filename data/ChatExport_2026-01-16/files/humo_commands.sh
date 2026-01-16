#!/bin/bash
# === Entrar no Docker pela primeira vez (CRIAR container) ===
docker run --gpus all --ipc=host --ulimit memlock=-1 --ulimit stack=67108864 \
   -it --name humo_container \
   -v $(pwd)/data:/workspace/HuMo/data \
   humoai bash

# === Dentro do container, executar manualmente: ===
# nvidia-smi
# huggingface-cli login
# cd /workspace/HuMo
# rm -rf checkpoints
# mkdir checkpoints
# huggingface-cli download bytedance-research/HuMo --local-dir checkpoints --local-dir-use-symlinks False
# ls -lh checkpoints

# === Entrar no Docker depois (container já criado) ===
# docker start humo_container
# docker exec -it humo_container bash

# === Rodar vídeos dentro do container ===
# cd /workspace/HuMo
# python demo/txt2video.py --prompt "uma pessoa sorrindo e acenando" --output_path /workspace/HuMo/data/video1.mp4
