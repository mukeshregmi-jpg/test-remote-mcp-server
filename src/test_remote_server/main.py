from fastmcp import FastMCP
import random
import json
mcp=FastMCP("Simple Calcularor Server")
@mcp.tool
def add(a:int,b:int)->int:
    '''Add two numbers'''
    return (a+b)

@mcp.tool
def random_number(min_val:int=1,max_val:int=100)->int:
    '''Generate Random Number Within Range'''
    return random.randinit(min_val,max_val)
@mcp.resource("info://server")
def server_info()->str:
    '''Provide info about this server'''
    info={
        "name":"Simple Calculator Server",
        "version":"1.0.0",
        "description":"A basic MCP Server with math Tools",
        "tools":["add","random_number"],
        "author":"Mukesh"
        }
    return json.dum(info,indent=4)
if __name__=="__main__":
    mcp.run(transport="http",host="0.0.0.0",port=8000)