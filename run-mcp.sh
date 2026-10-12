#!/bin/bash
# MCP Server wrapper script untuk Claude Desktop
# Memastikan working directory benar dan hanya JSON yang masuk ke stdout

# Set working directory ke folder project (agar appsettings.json ditemukan)
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
cd "$DIR"

# Set environment
export DOTNET_ENVIRONMENT=Development

# Jalankan DLL langsung (bukan dotnet run) agar tidak ada banner/logs di stdout
exec dotnet bin/Debug/net10.0/starter.mcp.dll
