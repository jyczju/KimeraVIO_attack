#!/bin/bash

# Allow X server connection
# xhost +local:root
docker run -it --rm \
    --env="DISPLAY" \
    --env="QT_X11_NO_MITSHM=1" \
    --volume="/data/datasets/Euroc:/data/datasets/Euroc" \
    kimera_vio
# Disallow X server connection
# xhost -local:root
