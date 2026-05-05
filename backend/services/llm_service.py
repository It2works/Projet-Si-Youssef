"""
LLM Service for Qwen 2.5 7B Model
Handles model loading, inference, and GPU optimization
"""

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from typing import Dict, Any, Optional, List
import logging
import time
from pathlib import Path
import json

class LLMService:
    """Service for managing Qwen 2.5 7B model inference"""

    def __init__(self,
                 model_name: str = "Qwen/Qwen2.5-7B-Instruct",
                 device: str = "cuda",
                 use_4bit: bool = True,
                 max_memory: Optional[float] = None):
        """
        Initialize LLM service

        Args:
            model_name: Hugging Face model identifier
            device: Device to run model on (cuda/cpu)
            use_4bit: Whether to use 4-bit quantization
            max_memory: Maximum GPU memory to use in GB
        """
        self.model_name = model_name
        self.device = device
        self.use_4bit = use_4bit
        self.max_memory = max_memory
        self.model = None
        self.tokenizer = None
        self.logger = logging.getLogger(__name__)
        self._load_model()

    def _load_model(self):
        """Load the model and tokenizer with optimizations"""
        try:
            self.logger.info(f"Loading model: {self.model_name}")

            # Configure model loading based on settings
            model_kwargs = {
                "device_map": "auto",
                "trust_remote_code": True,
            }

            if self.use_4bit:
                # 4-bit quantization configuration
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_use_double_quant=True,
                    bnb_4bit_quant_type="nf4"
                )
                model_kwargs["quantization_config"] = quantization_config
                self.logger.info("Using 4-bit quantization")
            else:
                # 8-bit or no quantization
                model_kwargs["load_in_8bit"] = False

            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )

            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                **model_kwargs
            )

            # Set padding token if not set
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token

            self.logger.info("Model loaded successfully")
            self._log_model_info()

        except Exception as e:
            self.logger.error(f"Error loading model: {e}")
            raise

    def _log_model_info(self):
        """Log model information"""
        if self.model:
            total_params = sum(p.numel() for p in self.model.parameters())
            trainable_params = sum(p.numel() for p in self.model.parameters() if p.requires_grad)

            self.logger.info(f"Model parameters: {total_params:,}")
            self.logger.info(f"Trainable parameters: {trainable_params:,}")

            # Log GPU memory if available
            if torch.cuda.is_available():
                gpu_memory = torch.cuda.memory_allocated() / 1024**3
                self.logger.info(f"GPU memory allocated: {gpu_memory:.2f} GB")

    def generate_response(self,
                         prompt: str,
                         max_new_tokens: int = 2048,
                         temperature: float = 0.7,
                         top_p: float = 0.9,
                         top_k: int = 50,
                         repetition_penalty: float = 1.1) -> str:
        """
        Generate response from the model

        Args:
            prompt: Input prompt for the model
            max_new_tokens: Maximum number of tokens to generate
            temperature: Sampling temperature
            top_p: Nucleus sampling parameter
            top_k: Top-k sampling parameter
            repetition_penalty: Repetition penalty

        Returns:
            Generated text response
        """
        try:
            start_time = time.time()

            # Tokenize input
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096,
                padding=False
            ).to(self.device)

            # Generate response
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    top_k=top_k,
                    repetition_penalty=repetition_penalty,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id,
                    use_cache=True
                )

            # Decode response
            generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

            # Remove input prompt from response
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):].strip()

            processing_time = time.time() - start_time
            self.logger.info(f"Generated {len(generated_text)} characters in {processing_time:.2f}s")

            return generated_text

        except Exception as e:
            self.logger.error(f"Error generating response: {e}")
            raise

    def generate_structured_response(self,
                                    prompt: str,
                                    response_format: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate structured response with JSON output

        Args:
            prompt: Input prompt
            response_format: Expected response format schema

        Returns:
            Structured response as dictionary
        """
        # Add JSON formatting instruction to prompt
        structured_prompt = f"""{prompt}

Please provide your response in the following JSON format:
```json
{json.dumps(response_format, indent=2)}
```"""

        try:
            response_text = self.generate_response(structured_prompt)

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
                      max_new_tokens: int = 1024,
                      temperature: float = 0.7) -> List[str]:
        """
        Generate responses for multiple prompts

        Args:
            prompts: List of input prompts
            max_new_tokens: Maximum tokens to generate per prompt
            temperature: Sampling temperature

        Returns:
            List of generated responses
        """
        responses = []
        for i, prompt in enumerate(prompts):
            self.logger.info(f"Processing prompt {i+1}/{len(prompts)}")
            try:
                response = self.generate_response(
                    prompt,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature
                )
                responses.append(response)
            except Exception as e:
                self.logger.error(f"Error processing prompt {i+1}: {e}")
                responses.append(f"Error: {str(e)}")

        return responses

    def get_model_info(self) -> Dict[str, Any]:
        """Get information about the loaded model"""
        info = {
            "model_name": self.model_name,
            "device": self.device,
            "use_4bit": self.use_4bit,
            "model_loaded": self.model is not None,
            "tokenizer_loaded": self.tokenizer is not None,
        }

        if torch.cuda.is_available():
            info["gpu_available"] = True
            info["gpu_memory_allocated_gb"] = torch.cuda.memory_allocated() / 1024**3
            info["gpu_memory_reserved_gb"] = torch.cuda.memory_reserved() / 1024**3
            info["gpu_name"] = torch.cuda.get_device_name(0)
        else:
            info["gpu_available"] = False

        return info

    def cleanup(self):
        """Clean up model and free memory"""
        try:
            if self.model:
                del self.model
            if self.tokenizer:
                del self.tokenizer

            if torch.cuda.is_available():
                torch.cuda.empty_cache()

            self.logger.info("Model cleanup completed")

        except Exception as e:
            self.logger.error(f"Error during cleanup: {e}")

class StreamingLLMService(LLMService):
    """Extended LLM service for streaming responses"""

    def generate_stream(self,
                       prompt: str,
                       max_new_tokens: int = 2048,
                       temperature: float = 0.7) -> str:
        """
        Generate response with streaming capability

        Args:
            prompt: Input prompt
            max_new_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Generated text (streamed)
        """
        try:
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                truncation=True,
                max_length=4096
            ).to(self.device)

            generated_text = ""

            with torch.no_grad():
                for token in self.model.generate(
                    **inputs,
                    max_new_tokens=max_new_tokens,
                    temperature=temperature,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    streamer=True
                ):
                    # Decode and yield each token
                    token_text = self.tokenizer.decode(token, skip_special_tokens=True)
                    generated_text += token_text

            return generated_text

        except Exception as e:
            self.logger.error(f"Error in streaming generation: {e}")
            raise

# Global LLM service instance
_llm_service: Optional[LLMService] = None

def get_llm_service() -> LLMService:
    """Get or create the global LLM service instance"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

def initialize_llm_service(model_name: str = "Qwen/Qwen2.5-7B-Instruct",
                          use_4bit: bool = True) -> LLMService:
    """Initialize the global LLM service with specific settings"""
    global _llm_service
    _llm_service = LLMService(model_name=model_name, use_4bit=use_4bit)
    return _llm_service