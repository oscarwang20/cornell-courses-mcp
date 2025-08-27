from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class AcademicCareer(str, Enum):
  UNDERGRADUATE = "UG"
  GRADUATE = "GR"
  PROFESSIONAL = "PR"

class InstructionMode(str, Enum):
  IN_PERSON = "P"
  ONLINE = "O"
  HYBRID = "H"

class CourseAttribute(BaseModel):
  crse_attr: str = Field(alias="crseAttr")
  crse_attr_value: str = Field(alias="crseAttrValue")
  descr: str
  descr_formal: str = Field(alias="descrformal")
  attr_descr: str = Field(alias="attrDescr")
  attr_descr_short: str = Field(alias="attrDescrShort")
  
class CourseAttributeGroup(BaseModel):
  attr_descr: str = Field(alias="attrDescr")
  crse_attr_values: str = Field(alias="crseAttrValues")

class MeetingPattern(BaseModel):
  class_nbr: str = Field(alias="classNbr")
  section: str
  ssr_component: str = Field(alias="ssrComponent")
  start_dt: Optional[str] = Field(alias="startDt")
  end_dt: Optional[str] = Field(alias="endDt")
  facility_descr: Optional[str] = Field(alias="facilityDescr")
  meeting_time_start: Optional[str] = Field(alias="meetingTimeStart")
  meeting_time_end: Optional[str] = Field(alias="meetingTimeEnd")
  pattern: Optional[str]
  instructors: List[Dict[str, Any]] = []

class EnrollGroup(BaseModel):
  units_minimum: Optional[int] = Field(alias="unitsMinimum")
  units_maximum: Optional[int] = Field(alias="unitsMaximum")
  enrl_cap: Optional[int] = Field(alias="enrlCap")
  enrl_tot: Optional[int] = Field(alias="enrlTot")
  wait_cap: Optional[int] = Field(alias="waitCap")
  wait_tot: Optional[int] = Field(alias="waitTot")
  class_sections: List[MeetingPattern] = Field(alias="classSections")

class Course(BaseModel):
  crse_id: str = Field(alias="crseId")
  subject: str
  catalog_nbr: str = Field(alias="catalogNbr")
  title_short: str = Field(alias="titleShort")
  title_long: str = Field(alias="titleLong")
  description: Optional[str]
  
  # Catalog information
  catalog_credits: Optional[str] = Field(alias="catalogCredits")
  catalog_prereq: Optional[str] = Field(alias="catalogPrereq")
  catalog_coreq: Optional[str] = Field(alias="catalogCoreq")
  catalog_enrollment_priority: Optional[str] = Field(alias="catalogEnrollmentPriority")
  
  # Course attributes
  crse_attrs: List[CourseAttribute] = Field(default=[], alias="crseAttrs")
  crse_attr_value_groups: List[CourseAttributeGroup] = Field(
    default=[], alias="crseAttrValueGroups"
  )
  
  # New fields for Fall 2025+
  last_terms_offered: Optional[str] = Field(alias="lastTermsOffered")
  
  # Enrollment information
  enroll_groups: List[EnrollGroup] = Field(alias="enrollGroups")
  
class Config:
  populate_by_name = True
  allow_population_by_field_name = True

class Roster(BaseModel):
  slug: str
  descr: str
  last_modified: str = Field(alias="lastModified")
    
class Subject(BaseModel):
  value: str
  descr: str

class AcadGroup(BaseModel):
  value: str
  descr: str

class ClassLevel(BaseModel):
  value: str
  descr: str