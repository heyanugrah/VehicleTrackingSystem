import json
from typing import Literal

from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import PromptTemplate
from pydantic import BaseModel, Field
from llm.ollama_connect import get_llm


# 1. Define expected AI response
class VehicleAnalysis(BaseModel):
    activity_summary: str = Field(description="Short summary of vehicle activities")
    movement_analysis: str = Field(description="Analysis of vehicle movement")
    unusual_events: list[str] = Field(description="Unusual events supported by the supplied data")
    recommendations: list[str] = Field(description="Useful recommendations based on the data")
    severity: Literal["normal", "warning", "critical"] = Field(description="Overall activity severity")


# 2. Initialize output parser
parser = PydanticOutputParser(pydantic_object=VehicleAnalysis)

# 3. Create prompt
prompt_template = PromptTemplate(
    template="""
            You are an AI vehicle tracking analyst.
            
            Analyze the following vehicle activity data.
            
            Vehicle Activity Data:
            {activity_data}
            
            Instructions:
            1. Summarize the vehicle activity.
            2. Explain the movement patterns.
            3. Identify unusual events only when supported by the data.
            4. Provide useful recommendations.
            5. Assign an overall severity.
            6. Never invent GPS locations, distances, speeds or events.
            7. If there is insufficient evidence, clearly mention it.
            8. Return only valid JSON in the requested format.
            
            {format_instructions}
            """,
    input_variables=["activity_data"],
    partial_variables={"format_instructions": parser.get_format_instructions()},
)


# 4. Analyze vehicle activity
def analyze_vehicle_activity(activity_data: dict) -> dict:
    llm = get_llm()
    formatted_data = json.dumps(activity_data, indent=2)
    prompt = prompt_template.format(activity_data=formatted_data)

    response = llm.invoke(prompt)
    result = parser.parse(response.content)

    return result.model_dump()