
# DGX Spark Deployment Guide

## 1. Overview

This document describes a proposed deployment of Meta Llama 3.3 70B Instruct using Docker and vLLM on an NVIDIA DGX Spark.

The server exposes an OpenAI-compatible API on port 8000.

## 2. Prerequisites

- NVIDIA DGX Spark running Linux.
- Docker installed.
- NVIDIA Container Toolkit configured.
- Access to the required model weights and applicable model license.
- Network access for downloading the Docker image and model.

## 3. Pull the vLLM Docker Image

```bash
docker pull vllm/vllm-openai:v0.12.0
```

## 4. Start the vLLM Server

Create the Hugging Face cache directory:

```bash
mkdir -p "$HOME/.cache/huggingface/hub"
```

Run the container:

```bash
docker run -d \
  --name llama33-server \
  --gpus all \
  --ipc host \
  --ulimit memlock=-1 \
  --ulimit stack=67108864 \
  -p 8000:8000 \
  -v "$HOME/.cache/huggingface/hub:/root/.cache/huggingface/hub" \
  vllm/vllm-openai:v0.12.0 \
  vllm serve nvidia/Llama-3.3-70B-Instruct-FP4 \
    --host 0.0.0.0 \
    --port 8000 \
    --tensor-parallel-size 1 \
    --max-num-batched-tokens 8192 \
    --kv-cache-dtype fp8
```

**Important:** This is a proposed starting configuration based on the NVIDIA Blackwell vLLM recipe. The exact model checkpoint, container compatibility, memory settings and launch arguments must be validated on the target DGX Spark before production use.

## 5. Verify the Server

Check the container logs:

```bash
docker logs -f llama33-server
```

Check the health endpoint:

```bash
curl http://localhost:8000/health
```

Check available models:

```bash
curl http://localhost:8000/v1/models
```

## 6. API Endpoint

The OpenAI-compatible Chat Completions endpoint is:

```text
http://<DGX-SPARK-IP>:8000/v1/chat/completions
```

The client should use the exact model identifier returned by the `/v1/models` endpoint.

## 7. Memory and OOM Considerations

To reduce the risk of out-of-memory errors:

- Use an appropriate quantized model checkpoint.
- Start with a conservative context length.
- Limit concurrent sequences according to available memory.
- Monitor memory usage during model loading and inference.
- Reduce batch size or context length if memory pressure occurs.

DGX Spark uses unified memory, so actual capacity available to vLLM depends on system usage.

## 8. Stop the Server

```bash
docker stop llama33-server
docker rm llama33-server
```

## 9. References

- NVIDIA DGX Spark vLLM Guide:
  https://build.nvidia.com/spark/vllm/instructions

- vLLM Llama 3.3 70B Recipe:
  https://github.com/vllm-project/recipes/blob/main/Llama/Llama3.3-70B.md

- vLLM Documentation:
  https://docs.vllm.ai/
