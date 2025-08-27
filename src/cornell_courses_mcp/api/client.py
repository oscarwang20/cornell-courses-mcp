import httpx
import asyncio
from typing import List, Optional, Dict, Any
from cachetools import TTLCache
import structlog
from .models import Roster, Subject, AcadGroup, ClassLevel, Course

logger = structlog.get_logger()

class CornellAPIClient: 
  def __init__(self, base_url: str = "https://classes.cornell.edu/api/2.0"):
    self.base_url = base_url
    self.client = httpx.AsyncClient(
      timeout=30.0,
      limits = httpx.Limits(max_keepalive_connections=5, max_connections=10)
    )
    self.cache = TTLCache(maxsize=1000, ttl=3600)

  async def __aenter__(self):
    return self

  async def __aexit__(self, exc_type, exc_val, exc_tb):
    if self.client:
      await self.client.aclose()

  async def _make_request(self, endpoint: str, params: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    API request with rate limiting and caching
    """
    # cornell api rate limit
    await asyncio.sleep(1)

    cache_key = f"{endpoint}:{str(sorted((params or {}).items()))}"
    if cache_key in self.cache:
      logger.info("Cache hit", endpoint=endpoint)
      return self.cache[cache_key]
    
    url = f"{self.base_url}/{endpoint}.json"
    logger.info("API request", url=url, params=params)

    try:
      res = await self.client.get(url, params=params or {})
      res.raise_for_status()
      data = res.json()
      
      self.cache[cache_key] = data
      return data
    
    except httpx.HTTPStatusError as e:
      logger.error("API request failed", status=e.response.status_code, url=url)
      raise
    except Exception as e:
      logger.error("API request error", error=str(e), url=url)
      raise

  async def get_rosters(self) -> List[Roster]:
    data = await self._make_request("config/rosters")
    print(data)
    return [Roster(**roster) for roster in data.get("data", {}).get("rosters", [])]
    
  async def get_subjects(self, roster: str) -> List[Subject]:
    data = await self._make_request("config/subjects", params={"roster": roster})
    return [Subject(**subject) for subject in data.get("data", {}).get("subjects", [])]

  async def get_academic_groups(self, roster: str) -> List[AcadGroup]:
    """Get all academic groups for a roster"""
    data = await self._make_request("config/acadGroups", {"roster": roster})
    return [AcadGroup(**group) for group in data.get("data", {}).get("acadGroups", [])]

  async def get_class_levels(self, roster: str) -> List[ClassLevel]:
    """Get all class levels for a roster"""
    data = await self._make_request("config/classLevels", {"roster": roster})
    return [ClassLevel(**level) for level in data.get("data", {}).get("classLevels", [])]

  async def search_classes(
    self,
    roster: str,
    subject: str,
    acad_career: Optional[List[str]] = None,
    acad_group: Optional[List[str]] = None,
    class_levels: Optional[List[str]] = None,
    search_term: Optional[str] = None,
    distr_reqs: Optional[List[str]] = None,
    expl_studies: Optional[List[str]] = None,
    instruction_mode: Optional[List[str]] = None
  ) -> List[Course]:
    """Search for classes with various filters"""
    
    params = {
      "roster": roster,
      "subject": subject
    }
    
    # Add array parameters
    if acad_career:
      params.update({f"acadCareer[]": career for career in acad_career})
    if acad_group:
      params.update({f"acadGroup[]": group for group in acad_group})
    if class_levels:
      params.update({f"classLevels[]": level for level in class_levels})
    if distr_reqs:
      params.update({f"distrReqs[]": req for req in distr_reqs})
    if expl_studies:
      params.update({f"explStudies[]": study for study in expl_studies})
    if instruction_mode:
      params.update({f"instructMode[]": mode for mode in instruction_mode})
        
    if search_term:
      params["q"] = search_term

    data = await self._make_request("search/classes", params)
    classes = data.get("data", {}).get("classes", [])
    
    return [Course(**course_data) for course_data in classes]