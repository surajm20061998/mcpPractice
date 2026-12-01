# MCP & Agentic AI Engineering — From Zero to Hero

A hands-on exploration of the **Model Context Protocol (MCP), LLM function calling, agentic workflows, and distributed tool execution** using Python.

This repository progressively builds an AI agent from a simple function dispatcher to a multi-server MCP architecture with dynamic tool discovery, concurrent execution, failure handling, HTTP transport, containerization, and security controls.

The objective is to understand the underlying engineering principles without relying on high-level agent orchestration frameworks.

## Learning Objectives

- Understand how LLM function calling works internally.
- Build agentic execution loops from scratch.
- Implement MCP servers and clients using the Python SDK.
- Dynamically discover and register tools.
- Orchestrate multiple independent MCP servers.
- Execute independent tool calls concurrently.
- Implement timeouts and graceful degradation.
- Explore local and remote MCP deployments.
- Understand authentication, authorization, and tool security.
- Explore MCP integration with real-world agentic RAG systems.

## Architecture

```text
                        User
                          |
                          v
                         LLM
                          |
                          v
                    Agentic Loop
                          |
                          v
                     Tool Router
                   /      |      \
                  /       |       \
                 v        v        v
              Session  Session  Session
                 |        |        |
              Transport Transport Transport
                 |        |        |
                 v        v        v
              Finance    Math     Text
             MCP Server MCP Server MCP Server
                 |        |        |
                 v        v        v
               Tools    Tools    Tools
```

The host application dynamically discovers tools from independent MCP servers, converts their schemas into LLM-compatible function definitions, and routes tool requests to the appropriate server.

The LLM does not directly execute tools or access server implementations. Tool execution is controlled by the host application and MCP servers.

## Lab Roadmap

| Lab | Topic | Key Concepts |
|---|---|---|
| 01 | Manual Tool Calling | Function registry, dispatch, argument handling |
| 02 | LLM Function Calling | Tool schemas, JSON arguments, tool call IDs |
| 03 | Agentic Execution Loop | Multi-step reasoning, iteration limits, tool feedback |
| 04 | MCP Server | FastMCP, tool registration, schema generation |
| 05 | MCP Client | Session initialization, discovery, remote execution |
| 06 | LLM + MCP Integration | Dynamic schema conversion, agent orchestration |
| 07 | Multi-Server Architecture | Namespacing, routing, concurrency, failure isolation |
| 08 | Transports & Deployment | stdio, Streamable HTTP, low-level SDK, Docker |
| 09 | MCP Security | RBAC, allowlisting, human approval, trust boundaries |
| 10 | Agentic RAG Integration | Real-world MCP migration — planned |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core implementation |
| OpenAI Python SDK | LLM inference and function calling |
| MCP Python SDK | MCP server and client implementation |
| FastMCP | High-level MCP server abstraction |
| asyncio | Asynchronous and concurrent execution |
| AsyncExitStack | Dynamic resource lifecycle management |
| JSON-RPC | MCP protocol messaging |
| Streamable HTTP | Network-based MCP communication |
| Docker | Containerized server deployment |
| uv | Python dependency and environment management |
| python-dotenv | Environment configuration |

## Repository Structure

```text
mcp-practice/
├── lab01.py
├── lab02.py
├── lab03.py
├── lab04.py
├── lab05.py
├── lab06.py
├── lab07.py
├── lab08_server.py
├── lab08_client.py
├── lab08_lowlevel.py
├── lab09_server.py
├── lab09_client.py
├── servers/
│   ├── finance_server.py
│   ├── math_server.py
│   └── text_server.py
├── Dockerfile
├── pyproject.toml
├── uv.lock
├── .env.example
├── .gitignore
├── .dockerignore
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13
- uv package manager
- OpenAI API key for LLM-powered labs
- Docker Desktop (optional, for Lab 08)

### Install Dependencies

Clone the repository and navigate to the project directory.

```bash
cd mcp-practice
uv sync
```

### Configure Environment Variables

```bash
cp .env.example .env
```

Update `.env` with your credentials and a model that supports function calling.

```dotenv
OPENAI_API_KEY=your_api_key_here
OPENAI_MODEL=your_model_name_here
```

Never commit your actual `.env` file or API credentials.

## Running the Labs

### Lab 01–03: Function Calling Fundamentals

```bash
uv run python lab01.py
uv run python lab02.py
uv run python lab03.py
```

These labs demonstrate the progression from manual function dispatch to LLM-driven multi-step tool execution.

### Lab 04–05: MCP Server and Client

Inspect the MCP server using MCP Inspector:

```bash
uv run mcp dev lab04.py
```

Alternatively, execute the Python MCP client directly:

```bash
uv run python lab05.py
```

The client launches the MCP server as a subprocess, initializes a session, discovers available tools, and executes tool requests.

### Lab 06: LLM-Powered MCP Agent

```bash
uv run python lab06.py
```

Example query:

```text
What is the total value of my 20 Apple shares?
```

The agent retrieves the mock stock price and invokes the portfolio calculation tool before generating its final response.

### Lab 07: Multi-Server MCP Agent

```bash
uv run python lab07.py
```

The agent connects to three independent MCP servers:

| Server | Available Tools |
|---|---|
| Finance | Stock price, portfolio value, profit calculation |
| Math | Addition, multiplication, percentage change |
| Text | Word count, uppercase conversion, string reversal |

Tools are dynamically namespaced to avoid naming collisions.

```text
finance__get_stock_price
finance__calculate_portfolio_value
finance__calculate_profit

math__add
math__multiply
math__percentage_change

text__count_words
text__uppercase
text__reverse_text
```

Example query:

```text
Get the mock price of Apple stock and calculate
the percentage increase from $180.
```

Execution flow:

```text
LLM
  -> finance__get_stock_price("AAPL")
  <- 230.0

LLM
  -> math__percentage_change(180, 230)
  <- 27.7778

LLM
  -> Final response: 27.78% increase
```

Another example:

```text
Calculate the value of 15 Microsoft shares
and return the result in uppercase.
```

This demonstrates cross-server orchestration involving finance, mathematical computation, and text transformation.

### Lab 08: Streamable HTTP

Start the MCP server in one terminal:

```bash
uv run python lab08_server.py
```

Run the client in another terminal:

```bash
uv run python lab08_client.py
```

Unlike stdio-based communication, the HTTP server runs independently of the client lifecycle.

#### Docker Deployment

Build the image:

```bash
docker build -t finance-mcp-server .
```

Run the container:

```bash
docker run --rm \
    --name finance-mcp \
    -p 127.0.0.1:8000:8000 \
    finance-mcp-server
```

Execute the same HTTP client:

```bash
uv run python lab08_client.py
```

The server must listen on `0.0.0.0` inside the container. Publishing the port on `127.0.0.1` keeps this development deployment local to the host machine.

Stop the container:

```bash
docker stop finance-mcp
```

### Lab 09: MCP Security

```bash
uv run python lab09_client.py
```

This lab demonstrates host-side role-based access control and explicit user approval for destructive operations.

| Operation | Viewer | Administrator |
|---|---|---|
| List documents | Allowed | Allowed |
| Read documents | Allowed | Allowed |
| Delete documents | Denied | Requires approval |

The key security principle is that an LLM proposes actions, while deterministic application policies decide whether those actions are permitted.

## Core Engineering Concepts

### Agentic Execution Loop

```text
Receive user request
        |
        v
Discover available tools
        |
        v
Send messages and tool schemas to LLM
        |
        v
Does the LLM request tools?
        |
     Yes / No
      |     |
      v     v
 Execute   Return
  tools    response
      |
      v
Append tool results
      |
      v
Repeat until completion or iteration limit
```

### Dynamic Tool Discovery

Instead of hardcoding every tool definition in the host, the application discovers tools from connected MCP servers and converts their input schemas into LLM-compatible function definitions.

This reduces coupling between the host and individual tool implementations.

### Concurrent Tool Execution

Independent tool calls can be executed concurrently using `asyncio.gather()`.

```python
results = await asyncio.gather(
    *[
        execute_tool(sessions, tool_registry, tool_call)
        for tool_call in assistant_message.tool_calls
    ]
)
```

Dependent operations require sequencing when one tool's arguments depend on another tool's result.

### Resource Lifecycle Management

`AsyncExitStack` manages multiple MCP sessions and transports without requiring deeply nested context managers.

Resources are cleaned up in reverse acquisition order.

### Failure Handling

The multi-server agent explores:

- Partial server startup failures.
- Tool discovery failures.
- Request timeouts.
- Structured execution errors.
- Graceful degradation.
- Maximum iteration limits.
- Continued execution of independent operations.

These mechanisms provide basic resilience without implementing a full production-grade recovery system.

### Security and Trust Boundaries

```text
LLM-generated tool request
            |
            v
      Tool allowlist
            |
            v
      Authorization
            |
            v
  Human approval if required
            |
            v
       MCP execution
            |
            v
        Tool result
```

Security considerations include least privilege, prompt injection, tool poisoning, credential isolation, argument validation, and destructive action approval.

The security lab demonstrates host-side enforcement. Production deployments additionally require trusted identity, server-side authorization, resource-level access controls, and secure network communication.

## MCP vs. Traditional Function Calling

| Capability | Direct Function Calling | MCP |
|---|---|---|
| Tool discovery | Typically application-defined | Standardized discovery |
| Execution | Local or custom integration | Standardized client-server interface |
| Process isolation | Optional | Supported through separate servers |
| Remote deployment | Custom implementation | Streamable HTTP |
| Interoperability | Application-specific | Protocol-based |
| Communication overhead | Generally lower for local functions | Additional protocol overhead |
| Independent deployment | Requires custom architecture | Natural service boundary |

MCP is not a replacement for LLM function calling. It provides a standardized mechanism for discovering and executing external capabilities, while function calling allows the LLM to request those capabilities.

## Future Work

- Migrate an existing agentic RAG pipeline to MCP.
- Implement server-side authentication and authorization.
- Explore OAuth-based remote MCP access.
- Implement circuit breakers and controlled retries.
- Introduce distributed tracing and observability.
- Benchmark sequential versus concurrent tool execution.
- Explore MCP resources, prompts, and additional protocol capabilities.
- Deploy independently scalable MCP services.
- Evaluate agent correctness, latency, reliability, and tool usage.

## Disclaimer

This repository is intended for educational and experimental purposes.

Financial tools use mock stock prices rather than live market data. Security and failure-handling examples demonstrate foundational engineering concepts and are not intended to represent production-ready implementations.

## Key Takeaway

Building reliable agentic systems requires more than connecting an LLM to tools.

It requires careful orchestration, standardized interfaces, resource management, concurrency, security boundaries, failure handling, and thoughtful architectural decisions.

This repository explores those principles incrementally, from first principles to distributed MCP-based agent architectures.