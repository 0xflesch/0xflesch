#!/bin/sh
# Post 02 · AES-ECB vs AES-CTR na mesma imagem (cabeçalho PPM de 15 bytes)
KEY=$(openssl rand -hex 16)
IV=$(openssl rand -hex 16)
head -c 15 logo.ppm > ecb.ppm
tail -c +16 logo.ppm | openssl enc -aes-128-ecb -K "$KEY" -nopad >> ecb.ppm
head -c 15 logo.ppm > ctr.ppm
tail -c +16 logo.ppm | openssl enc -aes-128-ctr -K "$KEY" -iv "$IV" >> ctr.ppm
