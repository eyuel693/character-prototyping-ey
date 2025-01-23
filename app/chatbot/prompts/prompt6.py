from pydantic import BaseModel, Field  # Updated import for Pydantic v2
from flask import request, session
from langchain_core.prompts import ChatPromptTemplate, HumanMessagePromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import JsonOutputParser
from app.chatbot.prompts.text_prompt import TextPrompt

class Prompt6(TextPrompt):

    class PsiTheoryAnswer(BaseModel):
        """
        A Pydantic model representing the answer structure for Psi Theory.

        Attributes:
            emotional_valence (int): Value of the emotional valence.
            arousal_level (int): Value of the arousal level.
            selection_threshold (int): Value of the selection threshold.
            resolution_level (int): Value of the resolution level.
            goal_directedness (int): Value of the goal-directedness.
            securing_rate (int): Value of the securing rate.
        """
        emotional_valence: int = Field(description="Value of the emotional valence")
        arousal_level: int = Field(description="Value of the arousal level")
        selection_threshold: int = Field(description="Value of the selection threshold")
        resolution_level: int = Field(description="Value of the resolution level")
        goal_directedness: int = Field(description="Value of the goal-directedness")
        securing_rate: int = Field(description="Value of the securing rate")

    class FiveFactorModelAnswer(BaseModel):
        """
        A Pydantic model representing the answer structure for the Five Factor Model.

        Attributes:
            openness (int): Value of the openness.
            conscientiousness (int): Value of the conscientiousness.
            extraversion (int): Value of the extraversion.
            agreeableness (int): Value of the agreeableness.
            neuroticism (int): Value of the neuroticism.
        """
        openness: int = Field(description="Value of the openness")
        conscientiousness: int = Field(description="Value of the conscientiousness")
        extraversion: int = Field(description="Value of the extraversion")
        agreeableness: int = Field(description="Value of the agreeableness")
        neuroticism: int = Field(description="Value of the neuroticism")

    class SpiralDynamicsAnswer(BaseModel):
        """
        A Pydantic model representing the answer structure for Spiral Dynamics.

        Attributes:
            survival (int): Value of the survival.
            tribalistic (int): Value of the tribalistic.
            egocentric (int): Value of the egocentric.
            absolutistic (int): Value of the absolutistic.
            multiplistic (int): Value of the multiplistic.
            relativistic (int): Value of the relativistic.
            systemic (int): Value of the systemic.
            holistic (int): Value of the holistic.
        """
        survival: int = Field(description="Value of the survival")
        tribalistic: int = Field(description="Value of the tribalistic")
        egocentric: int = Field(description="Value of the egocentric")
        absolutistic: int = Field(description="Value of the absolutistic")
        multiplistic: int = Field(description="Value of the multiplistic")
        relativistic: int = Field(description="Value of the relativistic")
        systemic: int = Field(description="Value of the systemic")
        holistic: int = Field(description="Value of the holistic")

    def __init__(self, prompts=None, text_prompt=None):
        """
        Initialize the Prompt6 class, inheriting from TextPrompt.

        Args:
            prompts (dict, optional): A dictionary of prompts used for various operations.
            text_prompt (TextPrompt, optional): An instance of TextPrompt to register this prompt with.
        """
        super().__init__(prompts)
        text_prompt.prompt_instances.append(self)  # Register this instance with the parent class

    def initialize_prompt(self, text_prompt=None):
        """
        Initialize the prompt template and parser for Prompt6 based on the selected theory.

        Args:
            text_prompt (TextPrompt, optional): An instance of TextPrompt to initialize the prompt for.
        """
        selected_theory = session.get('selected_theory')

        if selected_theory == 'Dorners Psi Theory':
            text_prompt.prompt6_parser = JsonOutputParser(pydantic_object=Prompt6.PsiTheoryAnswer)
        elif selected_theory == 'Five Factor Model':
            text_prompt.prompt6_parser = JsonOutputParser(pydantic_object=Prompt6.FiveFactorModelAnswer)
        elif selected_theory == 'Spiral Dynamics':
            text_prompt.prompt6_parser = JsonOutputParser(pydantic_object=Prompt6.SpiralDynamicsAnswer)

        text_prompt.prompt6_template = ChatPromptTemplate.from_messages(
            [
                MessagesPlaceholder(variable_name="chat_log"),
                HumanMessagePromptTemplate.from_template(
                    self.prompts["prompt6"],
                    partial_variables={
                        "format_instructions": text_prompt.prompt6_parser.get_format_instructions(),
                        "sliding_scale": self.prompts["sliding_scale"],
                        "personality": self.prompts["character_description"],
                    }
                ),
            ]
        )