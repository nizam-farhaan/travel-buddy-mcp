# Travel Buddy: High-Level Design (HLD)

This page explains **how the whole system works**, before we look at any code.

## 1. What are we building?

A small **MCP server** that gives Claude new abilities for planning a trip:

> *"I'm going to Tokyo next week from India. What's the weather, how much is ₹10,000 in yen,
> are there any holidays, and save a note to pack an umbrella."*

On its own, Claude **can't** know tomorrow's weather or today's exchange rate. Our server
**fetches live data** from free websites (APIs) and hands it to Claude.

**The one rule:** Claude decides *what* to do. Our code just *does* it.

## 2. The big picture

```
 ┌──────────┐      ┌────────────────┐      ┌────────────┐      ┌────────────────┐      ┌──────────────┐
 │ Student  │ ───► │ Claude Desktop │ ───► │ server.py  │ ───► │ travel_apis.py │ ───► │ 4 free APIs  │
 │ (asks)   │ ◄─── │ (the AI)       │ ◄─── │ (MCP layer)│ ◄─── │ (does the work)│ ◄─── │ on internet  │
 └──────────┘      └────────────────┘      └────────────┘      └───────┬────────┘      └──────────────┘
                                                                           │
                                                                           ▼
                                                                     ┌────────────┐
                                                                     │ notes.json │  (trip notes, on your computer)
                                                                     └────────────┘
```

```mermaid
flowchart LR
    S[Student] --> C[Claude Desktop]
    C <-->|MCP over stdio| SRV[server.py<br/>MCP layer]
    SRV --> API[travel_apis.py<br/>plain Python]
    API --> N[(notes.json)]
    API --> W[Open-Meteo<br/>weather]
    API --> F[Frankfurter<br/>currency]
    API --> WK[Wikipedia<br/>city info]
    API --> H[Nager.Date<br/>holidays]
```

## 3. The parts, and each one's job

| Part | Job in one line | Analogy |
|---|---|---|
| **Student** | Asks a question in plain English. | The customer |
| **Claude Desktop** | Understands the question, **decides** which tools to call, and writes the answer. | The waiter who takes your order |
| **MCP (stdio)** | The agreed way Claude and our server talk: JSON messages over standard input/output. | The order slip |
| **server.py** | Lists the tools, resources and prompt, and passes each request to the right function. | The kitchen's menu board |
| **travel_apis.py** | Plain Python functions that call the APIs and keep only the useful parts of each reply. They also read and write the notes file. | The cooks |
| **The 4 APIs** | Free websites with live data. No sign-up and no API key. | The suppliers |
| **notes.json** | A small file on disk where trip notes are saved. | The kitchen's notebook |

## 4. What the server offers

MCP has **3 building blocks**. They differ in **who decides to use them**:

| Block | Who decides? | Ours |
|---|---|---|
| **Tools**: actions | 🤖 Claude (the AI) | `get_weather`, `convert_currency`, `about_city`, `public_holidays`, `save_note`, `list_notes` |
| **Resources**: data to read | 🖥️ the app / user | `travel://currencies`, `travel://notes/{trip}` |
| **Prompts**: ready-made instructions | 🧑 the user picks one | `plan_trip` |

### The tools and where their data comes from

| Tool | Input | Calls | Gives back |
|---|---|---|---|
| `get_weather` | city | Open-Meteo (2 calls: city → map position → forecast) | 3-day min/max temperature + chance of rain |
| `convert_currency` | amount, from, to | Frankfurter | converted amount + the date of the rate |
| `about_city` | city | Wikipedia | a short summary of the city |
| `public_holidays` | country code, year | Nager.Date | list of dates + holiday names |
| `save_note` ✍️ | trip, note | `notes.json` (**writes**) | "Saved" |
| `list_notes` | trip | `notes.json` (reads) | the notes for that trip |

## 5. One question's journey, step by step

**Question:** *"What's the weather in Tokyo?"*

```mermaid
sequenceDiagram
    actor U as Student
    participant C as Claude Desktop
    participant S as server.py
    participant A as travel_apis.py
    participant G as Open-Meteo

    U->>C: What's the weather in Tokyo?
    Note over C: Reads the tool list.<br/>Picks get_weather.
    C->>S: get_weather(city="Tokyo")
    S->>A: get_weather("Tokyo")
    A->>G: Where is Tokyo? (geocoding)
    G-->>A: lat 35.69, lon 139.69, Japan
    A->>G: Forecast for 35.69, 139.69
    G-->>A: big JSON with daily temperatures
    Note over A: Keep only the useful parts
    A-->>S: {city, country, days: [...]}
    S-->>C: the same small result
    C-->>U: "Tokyo: 5–11°C, high chance of rain tomorrow. Take an umbrella!"
```

In words:
1. The student asks Claude a question.
2. Claude reads the **tool descriptions** (our docstrings) and picks `get_weather`.
3. Claude sends a request through MCP: *"call `get_weather` with city = Tokyo"*.
4. `server.py` receives it and calls the plain function in `travel_apis.py`.
5. That function calls the **API** over the internet, keeps a few fields, and returns a small dict.
6. The result travels back to Claude, which writes a friendly answer.

## 6. The magic moment: Claude combines tools

**Question:** *"Plan my trip to Tokyo next week. I have ₹10,000."*

Nobody tells Claude the order. It works it out from the tool descriptions:

```mermaid
sequenceDiagram
    actor U as Student
    participant C as Claude
    participant S as Travel Buddy server
    U->>C: Plan my trip to Tokyo next week. I have ₹10,000.
    C->>S: about_city("Tokyo")
    C->>S: get_weather("Tokyo")
    C->>S: convert_currency(10000, "INR", "JPY")
    C->>S: public_holidays("JP", 2026)
    S-->>C: 4 small results
    C-->>U: One combined answer: what Tokyo is like, the weather,<br/>how much money that is in yen, and any holidays that week
```

## 7. Key design decisions (and why)

| Decision | Why |
|---|---|
| **Two files:** `server.py` (MCP) and `travel_apis.py` (work) | Each file has one job. You can test the API functions without Claude or MCP. |
| **Free APIs with no key** | Every student can run it with no sign-up and no secrets to leak. |
| **Keep only a few fields** from each API | Claude's attention is limited. Small, clean results give better answers. |
| **Never crash; return "Sorry, …"** | A bad city name or no internet becomes a message Claude can explain, not an error. |
| **`save_note` is the only tool that writes** | Reading is safe; writing changes things. We keep the write tool small and obvious. |
| **Notes in a JSON file** (no database) | Simple to read, open and explain. Enough for a small personal tool. |
| **stdio transport** | Claude Desktop starts our server as a local program. No web server needed. |

## 8. What happens when things go wrong

| Problem | What the student sees |
|---|---|
| City not found (`"Xyzzy"`) | *"Sorry, I couldn't find a city called 'Xyzzy'."* |
| Unknown currency (`"ABC"`) | *"Sorry, I couldn't convert ABC to JPY …"* |
| Wrong or uncovered country code (`"XX"`, or `"IN"`: India isn't in this data) | *"Sorry, no holiday data for 'XX'. Use a 2-letter code like JP or US …"* |
| No internet / API down | *"Sorry, the … service isn't answering right now."* |

## 9. Words to know

| Word | Meaning |
|---|---|
| **MCP** | Model Context Protocol: a standard way for an AI app to use outside tools. Like USB for AI. |
| **MCP server** | Our program. It *offers* tools to the AI. |
| **MCP client / host** | Claude Desktop. It *uses* the tools. |
| **Tool** | A function the AI can decide to call. |
| **Resource** | Read-only data the app can load, addressed by a URI like `travel://currencies`. |
| **Prompt** | A reusable, ready-made instruction the user can pick. |
| **API** | A website made for programs instead of people: you send a URL, it sends back JSON. |
| **JSON** | The text format of the data: `{"city": "Tokyo", "temp": 11}`. |
| **stdio** | Standard input/output: how two programs on one computer talk through text. |

👉 For the code-level details (every function), see the [README](README.md) and the code comments.
