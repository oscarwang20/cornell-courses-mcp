import asyncio
import pytest
from cornell_courses_mcp.api.client import CornellAPIClient
from cornell_courses_mcp.api.models import Roster

@pytest.mark.asyncio
async def test_get_rosters():
  async with CornellAPIClient() as client:
    data = await client.get_rosters()
    assert isinstance(data, list)
    assert all(isinstance(item, Roster) for item in data)

if __name__ == "__main__":
    asyncio.run(test_get_rosters())