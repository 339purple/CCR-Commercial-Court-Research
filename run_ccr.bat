@echo off
title CCR - Commercial Court Research Intelligence
echo ======================================================================
echo   CCR: Local Research Intelligence (SIH1701)
echo   Model: Fine-Tuned Indian Legal Embedder + Qwen3 8B (GPU Accelerated)
echo ======================================================================
cd /d "%~dp0"
python launch.py
pause
