"""Real SDK/server transport checks; no mocked MCP server."""
import os
import sys
import json
import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

@pytest.mark.asyncio
async def test_real_sdk_tools_and_validation():
    async with stdio_client(StdioServerParameters(command=sys.executable,args=['-m','server.main'],env=dict(os.environ))) as (read,write):
      async with ClientSession(read,write) as session:
        await session.initialize()
        tools=(await session.list_tools()).tools
        assert {t.name for t in tools}=={'search','list_documents','get_document','search_chunks'}
        chunk=next(t for t in tools if t.name=='search_chunks')
        assert chunk.input_schema['properties']['top_k']['maximum']==7
        for args in ({'query':'nut allergy','top_k':0},{'top_k':1}):
            result=await session.call_tool('search_chunks',args)
            assert result.is_error
        result=await session.call_tool('search_chunks',{'query':'nut allergy','top_k':1})
        assert not result.is_error
        data=json.loads(result.content[0].text)
        assert data[0]['metadata']['source']=='allergens.txt'
        assert 'cannot describe any item as free from traces' in data[0]['text']
        result=await session.call_tool('get_document',{'name':'faq.txt'})
        assert 'Dogs are welcome' in result.content[0].text
