# Travel Buddy: a beginner MCP server

An MCP server that lets Claude plan trips with **live data**: weather, currency, city info and
public holidays, plus trip notes saved on your computer.

**Start here:** [HLD.md](HLD.md) explains the whole flow.

## Setup

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and Node.js (Node is only for MCP Inspector).

```bash
uv sync
npx @modelcontextprotocol/inspector uv run server.py
```

In the browser tab that opens, click **Connect**, then **Tools → hello → Run**.
