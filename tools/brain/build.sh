#!/bin/bash
# Makes game/assets/brain/lines.json: tools/brain/build.sh <folder of the model> <work folder outside of the repository> [python]
# Model: huggingface.co/intfloat/multilingual-e5-large-instruct (MIT), its folder onnx/ and tokenizer.json. Python with numpy, onnxruntime and "tokenizers<1".
# Vectors that are ready stay in the work folder, so after new lines only the new ones are computed (all of them: about 25 minutes on four busy cores).
set -e; D="$(cd "$(dirname "$0")" && pwd)"; M="$1"; W="$2"; P="${3:-python3}"; mkdir -p "$W"
node "$D/texts.mjs" "$W/texts.json"; "$P" -I "$D/embed.py" "$M" "$W/texts.json" "$W/en.npz" en; "$P" -I "$D/pack.py" "$W/texts.json" "$W/en.npz" - "$D/../../game/assets/brain/lines.json"
node "$D/judge.mjs"
