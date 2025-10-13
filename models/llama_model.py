import os
import torch
from typing import Generator, Dict, Any, Optional
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    TextIteratorStreamer,
    BitsAndBytesConfig
)
from threading import Thread
import config


class LlamaModel:
    """LLaMA model wrapper for text generation using HuggingFace Transformers"""
    
    def __init__(self, model_name: str = None):
        self.model_name = model_name or config.DEFAULT_MODEL_NAME
        self.tokenizer = None
        self.model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.is_loaded = False
        
        # Generation parameters
        self.max_tokens = config.DEFAULT_MAX_TOKENS
        self.temperature = config.DEFAULT_TEMPERATURE
        self.top_p = config.DEFAULT_TOP_P
        self.top_k = config.DEFAULT_TOP_K
        
    def load_model(self, use_4bit: bool = True) -> bool:
        """
        Load the LLaMA model and tokenizer
        
        Args:
            use_4bit: Whether to use 4-bit quantization to reduce memory usage
            
        Returns:
            Success status of model loading
        """
        try:
            print(f"Loading model: {self.model_name}")
            print(f"Device: {self.device}")
            
            # Configure quantization if requested and CUDA is available
            quantization_config = None
            if use_4bit and torch.cuda.is_available():
                quantization_config = BitsAndBytesConfig(
                    load_in_4bit=True,
                    bnb_4bit_compute_dtype=torch.float16,
                    bnb_4bit_quant_type="nf4",
                    bnb_4bit_use_double_quant=True,
                )
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True
            )
            
            # Add pad token if it doesn't exist
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                quantization_config=quantization_config,
                device_map="auto" if torch.cuda.is_available() else None,
                torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32,
                trust_remote_code=True,
                low_cpu_mem_usage=True
            )
            
            # Move model to device if not using device_map
            if not torch.cuda.is_available():
                self.model.to(self.device)
            
            self.is_loaded = True
            print("Model loaded successfully!")
            return True
            
        except Exception as e:
            print(f"Error loading model: {e}")
            self.is_loaded = False
            return False
    
    def generate_response(self, prompt: str) -> Generator[str, None, None]:
        """
        Generate streaming response for the given prompt
        
        Args:
            prompt: Input prompt for text generation
            
        Yields:
            Generated text chunks
        """
        if not self.is_loaded:
            yield "Error: Model not loaded. Please load the model first."
            return
        
        try:
            # Tokenize input
            inputs = self.tokenizer(
                prompt, 
                return_tensors="pt", 
                truncation=True,
                max_length=config.MAX_INPUT_LENGTH
            )
            inputs = inputs.to(self.device)
            
            # Setup streamer for real-time output
            streamer = TextIteratorStreamer(
                self.tokenizer, 
                timeout=60.0, 
                skip_prompt=True, 
                skip_special_tokens=True
            )
            
            # Generation parameters
            generation_kwargs = {
                "input_ids": inputs["input_ids"],
                "attention_mask": inputs["attention_mask"],
                "max_new_tokens": self.max_tokens,
                "temperature": self.temperature,
                "top_p": self.top_p,
                "top_k": self.top_k,
                "do_sample": True,
                "streamer": streamer,
                "pad_token_id": self.tokenizer.eos_token_id,
            }
            
            # Start generation in a separate thread
            thread = Thread(target=self.model.generate, kwargs=generation_kwargs)
            thread.start()
            
            # Stream the output
            for new_text in streamer:
                if new_text:
                    yield new_text
                    
            # Wait for generation to complete
            thread.join()
            
        except Exception as e:
            yield f"Error during generation: {str(e)}"
    
    def generate_response_batch(self, prompts: list) -> list:
        """
        Generate responses for multiple prompts (non-streaming)
        
        Args:
            prompts: List of input prompts
            
        Returns:
            List of generated responses
        """
        if not self.is_loaded:
            return ["Error: Model not loaded"] * len(prompts)
        
        try:
            # Tokenize all prompts
            inputs = self.tokenizer(
                prompts,
                return_tensors="pt",
                padding=True,
                truncation=True,
                max_length=config.MAX_INPUT_LENGTH
            )
            inputs = inputs.to(self.device)
            
            # Generate responses
            with torch.no_grad():
                outputs = self.model.generate(
                    input_ids=inputs["input_ids"],
                    attention_mask=inputs["attention_mask"],
                    max_new_tokens=self.max_tokens,
                    temperature=self.temperature,
                    top_p=self.top_p,
                    top_k=self.top_k,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                )
            
            # Decode responses
            responses = []
            for i, output in enumerate(outputs):
                # Remove input tokens from output
                response_tokens = output[len(inputs["input_ids"][i]):]
                response = self.tokenizer.decode(response_tokens, skip_special_tokens=True)
                responses.append(response.strip())
            
            return responses
            
        except Exception as e:
            return [f"Error during generation: {str(e)}"] * len(prompts)
    
    def update_parameters(self, **kwargs) -> None:
        """
        Update generation parameters
        
        Args:
            **kwargs: Generation parameters to update
        """
        if "max_tokens" in kwargs:
            self.max_tokens = kwargs["max_tokens"]
        if "temperature" in kwargs:
            self.temperature = kwargs["temperature"]
        if "top_p" in kwargs:
            self.top_p = kwargs["top_p"]
        if "top_k" in kwargs:
            self.top_k = kwargs["top_k"]
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get model status information
        
        Returns:
            Dictionary containing model status
        """
        return {
            "loaded": self.is_loaded,
            "model_name": self.model_name,
            "device": self.device,
            "parameters": {
                "max_tokens": self.max_tokens,
                "temperature": self.temperature,
                "top_p": self.top_p,
                "top_k": self.top_k
            }
        }
    
    def get_model_info(self) -> Dict[str, Any]:
        """
        Get detailed model information
        
        Returns:
            Dictionary containing model details
        """
        if not self.is_loaded:
            return {"error": "Model not loaded"}
        
        try:
            model_size = sum(p.numel() for p in self.model.parameters())
            memory_usage = torch.cuda.memory_allocated() if torch.cuda.is_available() else 0
            
            return {
                "model_name": self.model_name,
                "parameters": f"{model_size / 1e9:.1f}B",
                "device": self.device,
                "memory_usage_mb": memory_usage / (1024 * 1024),
                "vocab_size": self.tokenizer.vocab_size,
                "max_position_embeddings": getattr(self.model.config, "max_position_embeddings", "Unknown")
            }
            
        except Exception as e:
            return {"error": f"Error getting model info: {str(e)}"}
    
    def unload_model(self) -> bool:
        """
        Unload the model to free memory
        
        Returns:
            Success status
        """
        try:
            if self.model is not None:
                del self.model
                self.model = None
            
            if self.tokenizer is not None:
                del self.tokenizer
                self.tokenizer = None
            
            # Clear GPU cache if using CUDA
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            self.is_loaded = False
            print("Model unloaded successfully!")
            return True
            
        except Exception as e:
            print(f"Error unloading model: {e}")
            return False
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.unload_model()