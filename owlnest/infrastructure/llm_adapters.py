"""
LLM Infrastructure Adapters for Owlnest.

This module contains concrete implementations of LLM-related ports,
providing adapters for different LLM providers like Ollama, OpenAI, etc.
"""

import asyncio
import json
import logging
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import aiohttp

from ..domain.entities import DeviceCommand, DeviceState, TuyaDevice
from ..domain.ports import LLMService, NaturalLanguageProcessor


class BaseLLMAdapter(ABC):
    """Base class for LLM adapters with common functionality."""

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.logger = logging.getLogger(self.__class__.__name__)
        self._is_available = True

    @abstractmethod
    async def _make_request(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Make a request to the LLM service."""
        pass

    async def is_available(self) -> bool:
        """Check if the LLM service is available."""
        try:
            # Test the connection with a simple request
            await self._make_request("test", {"test": True})
            self._is_available = True
            return True
        except Exception:
            self._is_available = False
            return False

    def _format_device_context(self, devices: List[TuyaDevice]) -> str:
        """Format device data for LLM context."""
        device_info = []
        for device in devices:
            status = "online" if device.is_online() else "offline"
            device_info.append(
                f"Device {device.device_id} ({device.name}): {device.device_type.value}, {status}"
            )
        return "\n".join(device_info)

    def _format_device_states_context(
        self, device_states: Dict[str, DeviceState]
    ) -> str:
        """Format device states for LLM context."""
        state_info = []
        for device_id, state in device_states.items():
            properties = ", ".join([f"{k}={v}" for k, v in state.properties.items()])
            state_info.append(f"Device {device_id}: {state.status.value}, {properties}")
        return "\n".join(state_info)


class OllamaLLMAdapter(BaseLLMAdapter, LLMService):
    """Ollama LLM service adapter."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.base_url = config.get("ollama", {}).get("url", "http://localhost:11434")
        self.model = config.get("ollama", {}).get("model", "gpt-oss:20b")
        self.timeout = config.get("ollama", {}).get("timeout", 120)

    async def _make_request(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Make a request to Ollama."""
        try:
            self.logger.info(
                f"Ollama request to {self.base_url} with model {self.model}"
            )
            self.logger.info(f"Prompt: {prompt}")
            if context:
                self.logger.info(f"Context: {context}")

            # Prepare the request payload
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "options": {"temperature": 0.1, "top_p": 0.9, "num_predict": 1000},
            }

            # Make the actual HTTP request to Ollama
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.base_url}/api/generate",
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=self.timeout),
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        response_text = result.get("response", "")
                        self.logger.info(
                            f"Ollama response received: {len(response_text)} characters"
                        )
                        return response_text
                    else:
                        error_text = await response.text()
                        self.logger.error(
                            f"Ollama API error {response.status}: {error_text}"
                        )
                        self._is_available = False
                        raise Exception(
                            f"Ollama API error {response.status}: {error_text}"
                        )

        except aiohttp.ClientError as e:
            self.logger.error(f"Ollama connection error: {e}")
            self._is_available = False
            raise Exception(f"Ollama connection error: {e}")
        except asyncio.TimeoutError:
            self.logger.error(f"Ollama request timeout after {self.timeout}s")
            self._is_available = False
            raise Exception(f"Ollama request timeout after {self.timeout}s")
        except Exception as e:
            self.logger.error(f"Ollama request failed: {e}")
            self._is_available = False
            raise

    async def generate_response(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a response using Ollama."""
        return await self._make_request(prompt, context)

    async def analyze_device_data(
        self, device_data: List[TuyaDevice]
    ) -> Dict[str, Any]:
        """Analyze device data and provide insights."""
        context = self._format_device_context(device_data)
        prompt = f"""
        Analyze the following smart home devices and provide insights:

        {context}

        Please provide:
        1. Device type distribution
        2. Online/offline status summary
        3. Potential optimization suggestions
        4. Security considerations
        """

        response = await self._make_request(prompt, {"devices": len(device_data)})

        return {
            "analysis": response,
            "device_count": len(device_data),
            "online_count": sum(1 for d in device_data if d.is_online()),
            "offline_count": sum(1 for d in device_data if not d.is_online()),
        }

    async def suggest_automation_rules(
        self, device_states: Dict[str, DeviceState]
    ) -> List[Dict[str, Any]]:
        """Suggest automation rules based on current device states."""
        context = self._format_device_states_context(device_states)
        prompt = f"""
        Based on the current device states, suggest automation rules:

        {context}

        Please suggest practical automation rules that could improve home efficiency.
        """

        response = await self._make_request(
            prompt, {"device_states": len(device_states)}
        )

        # Parse the response into structured suggestions
        # This is a simplified parser - in production, you'd want more robust parsing
        suggestions = []
        lines = response.split("\n")
        current_rule = {}

        for line in lines:
            line = line.strip()
            if line.startswith("Rule:"):
                if current_rule:
                    suggestions.append(current_rule)
                current_rule = {"name": line[5:].strip()}
            elif line.startswith("Condition:"):
                current_rule["condition"] = line[10:].strip()
            elif line.startswith("Action:"):
                current_rule["action"] = line[7:].strip()

        if current_rule:
            suggestions.append(current_rule)

        return suggestions

    async def explain_device_function(
        self, device: TuyaDevice, function_code: str
    ) -> str:
        """Explain what a device function does in natural language."""
        prompt = f"""
        Explain what the function '{function_code}' does for this device:

        Device: {device.name} ({device.device_type.value})
        Category: {device.category}

        Please provide a clear, user-friendly explanation of what this function controls.
        """

        return await self._make_request(
            prompt, {"device_type": device.device_type.value}
        )

    async def get_insights(self, devices: List[TuyaDevice]) -> Dict[str, Any]:
        """Get AI-powered insights about devices."""
        return await self.analyze_device_data(devices)

    async def get_optimization_suggestions(self, device: TuyaDevice) -> Dict[str, Any]:
        """Get AI-powered optimization suggestions for a device."""
        prompt = f"""
        Analyze this device and provide optimization suggestions:

        Device: {device.name} ({device.device_type.value})
        Category: {device.category}
        Functions: {[f.code for f in device.functions]}

        Please provide:
        1. Energy efficiency tips
        2. Usage optimization suggestions
        3. Maintenance recommendations
        4. Integration opportunities
        """

        response = await self._make_request(
            prompt, {"device_type": device.device_type.value}
        )

        return {
            "device_id": device.device_id,
            "device_name": device.name,
            "suggestions": response,
            "optimization_type": "device_specific",
        }


class OllamaNaturalLanguageProcessor(BaseLLMAdapter, NaturalLanguageProcessor):
    """Ollama-based natural language processor."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.llm_adapter = OllamaLLMAdapter(config)

    async def _make_request(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Delegate to the LLM adapter."""
        return await self.llm_adapter._make_request(prompt, context)

    async def parse_command(self, user_input: str) -> Optional[DeviceCommand]:
        """Parse natural language input into a device command."""
        try:
            # First, try to understand if this is a simple device control command
            prompt = f"""
            Parse this natural language command into a structured device command.
            Focus on simple device control commands like turning lights on/off, adjusting brightness, etc.

            User input: "{user_input}"

            Available device functions:
            - switch_1: turn device on/off
            - brightness: adjust brightness (0-100)
            - color_temp: adjust color temperature
            - mode: set device mode

            Please return a JSON response with:
            {{
                "device_id": "the target device ID",
                "function_code": "the function to execute",
                "value": "the value to set"
            }}

            If the command cannot be parsed, return null.
            """

            response = await self._make_request(prompt)

            # Try to extract JSON from the response
            try:
                # Look for JSON in the response
                start = response.find("{")
                end = response.rfind("}") + 1
                if start >= 0 and end > start:
                    json_str = response[start:end]
                    data = json.loads(json_str)

                    return DeviceCommand(
                        device_id=data["device_id"],
                        function_code=data["function_code"],
                        value=data["value"],
                    )
            except (json.JSONDecodeError, KeyError):
                self.logger.warning(f"Failed to parse LLM response as JSON: {response}")

            return None

        except Exception as e:
            self.logger.error(f"Failed to parse command: {e}")
            return None

    async def understand_intent(self, user_input: str) -> Dict[str, Any]:
        """Understand user intent from natural language input."""
        prompt = f"""
        Analyze the intent of this user input for a smart home automation system:

        User input: "{user_input}"

        Consider these intent categories:
        - control: direct device control (turn on/off, adjust settings)
        - query: asking for information or status
        - automation: creating rules or automation logic
        - group: grouping devices together
        - scene: creating or activating scenes
        - configuration: changing system settings

        Please return a JSON response with:
        {{
            "intent": "the main intent category",
            "confidence": 0.95,
            "entities": ["device names", "actions", "values", "locations"],
            "suggestions": ["helpful suggestions for completing the command"],
            "action_type": "the specific action type if applicable",
            "requires_devices": true/false,
            "complexity": "simple/medium/complex"
        }}
        """

        try:
            response = await self._make_request(prompt)

            # Try to extract JSON from the response
            start = response.find("{")
            end = response.rfind("}") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)

            return {
                "intent": "unknown",
                "confidence": 0.0,
                "entities": [],
                "suggestions": [],
                "action_type": "unknown",
                "requires_devices": False,
                "complexity": "simple",
            }

        except Exception as e:
            self.logger.error(f"Failed to understand intent: {e}")
            return {
                "intent": "error",
                "confidence": 0.0,
                "entities": [],
                "suggestions": [],
                "action_type": "error",
                "requires_devices": False,
                "complexity": "simple",
            }

    async def generate_command_suggestions(self, user_input: str) -> List[str]:
        """Generate suggestions for completing a user command."""
        prompt = f"""
        The user is typing this command for smart home control:

        "{user_input}"

        Please suggest 3-5 ways to complete this command. Consider:
        - Device control commands
        - Automation rules
        - Device grouping
        - Scene creation

        Return as a JSON array:
        [
            "suggestion 1",
            "suggestion 2",
            "suggestion 3"
        ]
        """

        try:
            response = await self._make_request(prompt)

            # Try to extract JSON from the response
            start = response.find("[")
            end = response.rfind("]") + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)

            return []

        except Exception as e:
            self.logger.error(f"Failed to generate suggestions: {e}")
            return []

    async def parse_complex_command(self, user_input: str) -> Dict[str, Any]:
        """Parse complex natural language input for advanced features."""
        try:
            prompt = f"""
            Parse this natural language input for advanced smart home features:

            User input: "{user_input}"

            Analyze if this is a request for:
            1. Device grouping (e.g., "bathroom and bedroom belong to same space")
            2. Automation rules (e.g., "when I turn on this switch, turn on this light")
            3. Scene creation (e.g., "create a movie night scene")
            4. Complex device control (e.g., "turn on all lights in the living room")

            Please return a JSON response with:
            {{
                "command_type": "group|automation|scene|complex_control|other",
                "description": "what this command is trying to achieve",
                "devices_involved": ["list of device names or IDs mentioned"],
                "actions": ["list of actions to perform"],
                "conditions": ["list of conditions if applicable"],
                "parameters": {{"additional parameters"}},
                "can_execute": true/false,
                "reason": "why it can or cannot be executed"
            }}
            """

            response = await self._make_request(prompt)

            # Try to extract JSON from the response
            try:
                start = response.find("{")
                end = response.rfind("}") + 1
                if start >= 0 and end > start:
                    json_str = response[start:end]
                    return json.loads(json_str)
            except (json.JSONDecodeError, KeyError):
                self.logger.warning(
                    f"Failed to parse complex command response: {response}"
                )

            return {
                "command_type": "other",
                "description": "Could not parse complex command",
                "devices_involved": [],
                "actions": [],
                "conditions": [],
                "parameters": {},
                "can_execute": False,
                "reason": "Failed to parse command",
            }

        except Exception as e:
            self.logger.error(f"Failed to parse complex command: {e}")
            return {
                "command_type": "error",
                "description": "Error parsing command",
                "devices_involved": [],
                "actions": [],
                "conditions": [],
                "parameters": {},
                "can_execute": False,
                "reason": f"Error: {str(e)}",
            }


class MockLLMAdapter(BaseLLMAdapter, LLMService):
    """Mock LLM service for testing and development."""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.logger.info("Initialized Mock LLM Adapter")

    async def _make_request(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Return a mock response."""
        await asyncio.sleep(0.1)  # Simulate processing time
        return f"Mock LLM response: {prompt[:30]}..."

    async def generate_response(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Generate a mock response."""
        return await self._make_request(prompt, context)

    async def analyze_device_data(
        self, device_data: List[TuyaDevice]
    ) -> Dict[str, Any]:
        """Return mock device analysis."""
        return {
            "analysis": "Mock analysis: Your devices are working well!",
            "device_count": len(device_data),
            "online_count": sum(1 for d in device_data if d.is_online()),
            "offline_count": sum(1 for d in device_data if not d.is_online()),
        }

    async def suggest_automation_rules(
        self, device_states: Dict[str, DeviceState]
    ) -> List[Dict[str, Any]]:
        """Return mock automation suggestions."""
        return [
            {
                "name": "Mock Rule 1",
                "condition": "When living room light is on",
                "action": "Turn on hallway light",
            }
        ]

    async def explain_device_function(
        self, device: TuyaDevice, function_code: str
    ) -> str:
        """Return mock function explanation."""
        return f"Mock explanation: {function_code} controls the {device.device_type.value} functionality of {device.name}"

    async def get_insights(self, devices: List[TuyaDevice]) -> Dict[str, Any]:
        """Return mock insights."""
        return await self.analyze_device_data(devices)

    async def get_optimization_suggestions(self, device: TuyaDevice) -> Dict[str, Any]:
        """Return mock optimization suggestions."""
        return {
            "device_id": device.device_id,
            "device_name": device.name,
            "suggestions": "Mock optimization suggestions for device",
            "optimization_type": "device_specific",
        }


class MockNaturalLanguageProcessor(BaseLLMAdapter, NaturalLanguageProcessor):
    """Mock natural language processor for testing."""

    async def _make_request(
        self, prompt: str, context: Optional[Dict[str, Any]] = None
    ) -> str:
        """Return a mock response."""
        return "Mock NLP response"

    async def parse_command(self, user_input: str) -> Optional[DeviceCommand]:
        """Return a mock parsed command."""
        return DeviceCommand(
            device_id="mock_device_1", function_code="switch_1", value="on"
        )

    async def understand_intent(self, user_input: str) -> Dict[str, Any]:
        """Return mock intent understanding."""
        return {
            "intent": "control",
            "confidence": 0.9,
            "entities": ["mock_device", "turn_on"],
            "suggestions": ["Try: turn on living room light"],
            "action_type": "device_control",
            "requires_devices": True,
            "complexity": "simple",
        }

    async def parse_complex_command(self, user_input: str) -> Dict[str, Any]:
        """Return mock complex command parsing."""
        return {
            "command_type": "group",
            "description": "Mock group creation command",
            "devices_involved": ["bathroom", "bedroom"],
            "actions": ["create_group"],
            "conditions": [],
            "parameters": {"group_name": "bedroom_zone"},
            "can_execute": True,
            "reason": "Mock implementation",
        }

    async def generate_command_suggestions(self, user_input: str) -> List[str]:
        """Return mock command suggestions."""
        return [
            "turn on living room light",
            "turn off kitchen light",
            "set bedroom light to 50%",
        ]
