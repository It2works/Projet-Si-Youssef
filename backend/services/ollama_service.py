"""
Ollama LLM Service for Qwen 2.5 7B Model
Lightweight service using Ollama instead of Transformers
"""

import requests
import json
import logging
from typing import Dict, Any, Optional, List
import time

class OllamaLLMService:
    """Service for using Ollama's Qwen 2.5 7B model"""

    def __init__(self, base_url: str = "http://localhost:11434", model: str = "qwen2.5:7b"):
        """
        Initialize Ollama LLM service

        Args:
            base_url: Ollama API base URL
            model: Model name in Ollama
        """
        self.base_url = base_url
        self.model = model
        self.logger = logging.getLogger(__name__)
        self._verify_connection()

    def _verify_connection(self):
        """Verify Ollama is running and model is available"""
        try:
            # Check Ollama is running
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                model_names = [m.get("name", "") for m in models]

                # Check if our model is available
                if any(self.model in name for name in model_names):
                    self.logger.info(f"Connected to Ollama with model: {self.model}")
                else:
                    self.logger.warning(f"Model {self.model} not found. Available models: {model_names}")
                    self.logger.info(f"Pull model with: ollama pull {self.model}")
            else:
                self.logger.error(f"Ollama returned status {response.status_code}")
        except Exception as e:
            self.logger.error(f"Cannot connect to Ollama at {self.base_url}: {e}")
            self.logger.info("Make sure Ollama is running: ollama serve")

    def generate_response(self,
                         prompt: str,
                         temperature: float = 0.7,
                         max_tokens: int = 2048) -> str:
        """
        Generate response from the model

        Args:
            prompt: Input prompt for the model
            temperature: Sampling temperature (0.0 - 1.0)
            max_tokens: Maximum tokens to generate

        Returns:
            Generated text response
        """
        try:
            start_time = time.time()

            response = requests.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": max_tokens,
                        "top_p": 0.9,
                        "top_k": 40
                    }
                },
                timeout=300  # 5 minute timeout
            )

            if response.status_code == 200:
                result = response.json()
                generated_text = result.get("response", "")

                processing_time = time.time() - start_time
                self.logger.info(f"Generated {len(generated_text)} characters in {processing_time:.2f}s")

                return generated_text
            else:
                error_msg = f"Ollama error {response.status_code}: {response.text}"
                self.logger.error(error_msg)
                raise Exception(error_msg)

        except requests.exceptions.Timeout:
            self.logger.error("Request to Ollama timed out")
            raise Exception("Ollama request timed out - model may be overloaded")
        except requests.exceptions.ConnectionError:
            self.logger.error("Cannot connect to Ollama - is it running?")
            raise Exception("Cannot connect to Ollama. Start with: ollama serve")
        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            raise

    def generate_structured_response(self,
                                    prompt: str,
                                    response_format: Dict[str, Any],
                                    temperature: float = 0.7) -> Dict[str, Any]:
        """
        Generate structured response with JSON output

        Args:
            prompt: Input prompt
            response_format: Expected response format schema
            temperature: Sampling temperature

        Returns:
            Structured response as dictionary
        """
        # Add JSON formatting instruction to prompt
        structured_prompt = f"""{prompt}

Please provide your response in the following JSON format:
```json
{json.dumps(response_format, indent=2)}
```

Important: Respond ONLY with valid JSON, no other text."""

        try:
            response_text = self.generate_response(structured_prompt, temperature)

            # Extract JSON from response
            if "```json" in response_text:
                json_start = response_text.find("```json") + 7
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            elif "```" in response_text:
                json_start = response_text.find("```") + 3
                json_end = response_text.find("```", json_start)
                json_str = response_text[json_start:json_end].strip()
            else:
                # Try to parse entire response as JSON
                json_str = response_text.strip()

            return json.loads(json_str)

        except json.JSONDecodeError as e:
            self.logger.error(f"Error parsing JSON response: {e}")
            # Return unstructured response if JSON parsing fails
            return {"raw_response": response_text, "error": "JSON parsing failed"}

    def batch_generate(self,
                      prompts: List[str],
                      temperature: float = 0.7) -> List[str]:
        """
        Generate responses for multiple prompts

        Args:
            prompts: List of input prompts
            temperature: Sampling temperature

        Returns:
            List of generated responses
        """
        responses = []
        for i, prompt in enumerate(prompts):
            self.logger.info(f"Processing prompt {i+1}/{len(prompts)}")
            try:
                response = self.generate_response(prompt, temperature)
                responses.append(response)
            except Exception as e:
                self.logger.error(f"Error processing prompt {i+1}: {e}")
                responses.append(f"Error: {str(e)}")

        return responses

    def chat_completion(self,
                      messages: List[Dict[str, str]],
                      temperature: float = 0.7) -> str:
        """
        Generate response using chat completion format

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature

        Returns:
            Generated response
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/chat",
                json={
                    "model": self.model,
                    "messages": messages,
                    "stream": False,
                    "options": {
                        "temperature": temperature,
                        "num_predict": 2048
                    }
                },
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                return result.get("message", {}).get("content", "")
            else:
                raise Exception(f"Ollama chat error {response.status_code}: {response.text}")

        except Exception as e:
            self.logger.error(f"Error in chat completion: {e}")
            raise

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        try:
            # Get model details
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)

            model_info = {
                "model_name": self.model,
                "base_url": self.base_url,
                "service": "ollama",
                "model_loaded": False
            }

            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.model in model.get("name", ""):
                        model_info["model_loaded"] = True
                        model_info["model_size"] = model.get("size", 0)
                        model_info["quantization_level"] = model.get("details", {}).get("quantization", "unknown")
                        model_info["parameter_size"] = model.get("details", {}).get("parameter_size", "unknown")
                        break

            # Check if Ollama is running
            try:
                version_response = requests.get(f"{self.base_url}/api/version", timeout=2)
                if version_response.status_code == 200:
                    model_info["ollama_version"] = version_response.json().get("version", "unknown")
            except:
                pass

            return model_info

        except Exception as e:
            self.logger.error(f"Error getting model info: {e}")
            return {
                "model_name": self.model,
                "base_url": self.base_url,
                "service": "ollama",
                "model_loaded": False,
                "error": str(e)
            }

    def health_check(self) -> Dict[str, Any]:
        """Check if Ollama service is healthy"""
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response_time = time.time() - start_time

            return {
                "status": "healthy" if response.status_code == 200 else "unhealthy",
                "response_time_ms": int(response_time * 1000),
                "model_available": any(self.model in m.get("name", "") for m in response.json().get("models", [])) if response.status_code == 200 else False
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "model_available": False
            }

    def list_available_models(self) -> List[str]:
        """List all available models in Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                return [m.get("name", "") for m in models]
            return []
        except Exception as e:
            self.logger.error(f"Error listing models: {e}")
            return []

# Global Ollama service instance
_ollama_service: Optional[OllamaLLMService] = None

def get_ollama_service() -> OllamaLLMService:
    """Get or create the global Ollama service instance"""
    global _ollama_service
    if _ollama_service is None:
        _ollama_service = OllamaLLMService()
    return _ollama_service

def initialize_ollama_service(base_url: str = "http://localhost:11434",
                             model: str = "qwen2.5:7b") -> OllamaLLMService:
    """Initialize the global Ollama service with specific settings"""
    global _ollama_service
    _ollama_service = OllamaLLMService(base_url=base_url, model=model)
    return _ollama_service