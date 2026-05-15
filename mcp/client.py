import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient

tools = []

async def func_fetch(client: MultiServerMCPClient, func_name: str | None, args: dict):
    global tools
    if not func_name:
        raise ValueError(f"No such value {func_name}")

    if not tools:
        tools = await client.get_tools()

    tool = next(t for t in tools if t.name == func_name)
    return await tool.ainvoke(args)


async def main():
    client = MultiServerMCPClient({
        "toy_server": {
            "transport": "stdio",
            "command": "python",
            "args": ["mcp/server.py"],
        }
    })

    args = {"a": 5, "b": 3}
    add = await func_fetch(client=client, func_name="add", args=args)
    multiply = await func_fetch(client=client, func_name="multiply", args=args)
    print("5 + 3 =", add[0]['text'])
    print("5 * 3 =", multiply[0]['text'])


asyncio.run(main())