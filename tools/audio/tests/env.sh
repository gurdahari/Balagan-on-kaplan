# shared settings of the helper scripts: S = work folder outside the repository, PY = python with ../requirements.txt installed
export BALAGAN_AUDIO_WORK=${BALAGAN_AUDIO_WORK:-/tmp/balagan-audio}; S=$BALAGAN_AUDIO_WORK; mkdir -p $S/log
A=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd); PY=${PY:-python3}
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMBA_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
