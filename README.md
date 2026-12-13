# Travel Buddy: a beginner MCP server

An MCP server that lets Claude plan trips with **live data** from 4 free APIs (weather, currency,
city info, public holidays), and save trip notes on your computer.

> *"Plan my trip to Tokyo next week. I have ₹10,000."* → Claude calls the tools by itself and
> combines the answers.

📐 **Start here: [HLD.md](HLD.md)** explains the whole flow with diagrams.
New to MCP? See [mcp-explained](https://github.com/nizam-farhaan/mcp-explained).

## The code: just 2 files

| File | What's inside |
|---|---|
| [server.py](server.py) | The **MCP layer**: 7 tools, 2 resources, 1 prompt. Each tool is a few lines that call `travel_apis.py`. |
| [travel_apis.py](travel_apis.py) | The **workers**: plain Python functions that call the APIs and save notes. No MCP. |
| [test_travel_apis.py](test_travel_apis.py) | 2 small tests that run without internet. |

| Kind | Name | Uses |
|---|---|---|
| Tool | `hello(name)` | nothing: a "is it working?" check |
| Tool | `get_weather(city)` | [Open-Meteo](https://open-meteo.com) |
| Tool | `convert_currency(amount, from_currency, to_currency)` | [Frankfurter](https://frankfurter.dev) |
| Tool | `about_city(city)` | [Wikipedia](https://en.wikipedia.org) |
| Tool | `public_holidays(country_code, year)` | [Nager.Date](https://date.nager.at) (India isn't covered) |
| Tool ✍️ | `save_note(trip, note)` | `notes.json` (writes) |
| Tool | `list_notes(trip)` | `notes.json` (reads) |
| Resource | `travel://currencies` | Frankfurter |
| Resource | `travel://notes/{trip}` | `notes.json` |
| Prompt | `plan_trip(city, country_code, budget)` | all of the above |

All APIs are free and need **no sign-up and no API key**.

## 1. Setup (5 minutes)

You need [uv](https://docs.astral.sh/uv/getting-started/installation/) and, only for MCP Inspector, Node.js.

```bash
git clone https://github.com/nizam-farhaan/travel-buddy-mcp.git
cd travel-buddy-mcp
uv sync          # installs Python packages: mcp, requests, pytest
uv run pytest    # 2 tests should pass
```

Try a worker function on its own, without MCP:

```bash
uv run python -c "import travel_apis; print(travel_apis.get_weather('Mumbai'))"
```

## 2. Test the server in MCP Inspector

```bash
npx @modelcontextprotocol/inspector uv run server.py
```

A browser tab opens. Click **Connect**, then:
- **Tools** → `get_weather` → city `Tokyo` → **Run**
- **Resources** → `travel://currencies`
- **Prompts** → `plan_trip`

## 3. Connect Claude Desktop

Open Claude Desktop → **Settings → Developer → Edit Config**, and add this, with **your** folder path:

```json
{
  "mcpServers": {
    "travel-buddy": {
      "command": "uv",
      "args": ["--directory", "C:\\Users\\you\\travel-buddy-mcp", "run", "server.py"]
    }
  }
}
```

- On macOS the path looks like `"/Users/you/travel-buddy-mcp"`.
- **Fully quit** Claude Desktop (from the tray or menu bar, not just the window) and open it again.
- If it says it can't find `uv`, replace `"uv"` with the full path from `where uv` (Windows) or `which uv` (macOS).

Then try:
1. *What's the weather in Tokyo for the next 3 days?*
2. *How much is 10,000 rupees in Japanese yen?*
3. *Are there any public holidays in Japan in January 2026?*
4. *Save a note for my Tokyo trip: pack an umbrella.* Then: *What notes do I have for Tokyo?*
5. *Plan my trip to Tokyo next week, I have ₹10,000.* (or pick the **plan_trip** prompt)

## Build it step by step

Every step is a git tag. Go back to any step with `git checkout step-3`, or see what one step
added with `git diff step-3 step-4`.

| Tag | What it adds | 🆕 New idea |
|---|---|---|
| `step-1` | Empty server with a `hello` tool + the HLD | What an MCP server is; `@mcp.tool()`; stdio |
| `step-2` | `get_weather` | Calling an API from a tool; keeping only useful fields; friendly errors |
| `step-3` | Split into `server.py` + `travel_apis.py` | Layers: the MCP part vs the work part |
| `step-4` | `convert_currency`, `about_city`, `public_holidays` | The same pattern, 3 more times |
| `step-5` | `save_note`, `list_notes` + tests | A tool that **writes** vs tools that only read |
| `step-6` | `travel://currencies`, `travel://notes/{trip}` | Resources: data the app reads |
| `step-7` | `plan_trip` prompt + Claude Desktop setup | Prompts; Claude combining tools |

## Common mistakes

- **`print()` in `server.py`.** stdout is how Claude and the server talk; a stray print breaks it.
- **Old tutorials.** `from mcp.server.fastmcp import FastMCP` is mcp v1. This project uses mcp v2: `MCPServer`.
- **No User-Agent header.** Wikipedia blocks requests that don't say who they are (error 403).
- **Saving files in the "current folder".** Claude Desktop starts the server from its own folder, so
  `notes.json` is saved next to `travel_apis.py` (`Path(__file__).parent`).
