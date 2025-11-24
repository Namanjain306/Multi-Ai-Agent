from mcp import MCPServer
from tools.calculator import calc
from tools.file_writer import write_file
from tools.web_research import web_search
from tools.rag_search import rag_query

server = MCPServer("agent-tools")

@server.tool()
def calculator(expression: str):
    return calc(expression)

@server.tool()
def writefile(filename: str, content: str):
    return write_file(filename, content)

@server.tool()
def research(query: str):
    return web_search(query)

@server.tool()
def rag(query: str):
    return rag_query(query)

if __name__ == "__main__":
    server.run()
