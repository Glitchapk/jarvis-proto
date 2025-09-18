#!/usr/bin/env python3
"""
GPU-Accelerated AI Processor for Jarvis
Leverages RTX 4060 for faster AI inference and processing
"""

import os
import sys
import time
import threading
import queue
import logging
from typing import Optional, Dict, Any, List, Tuple
from dataclasses import dataclass
import json

# Suppress warnings
try:
    from src.warning_suppressor import suppress_all_warnings
    suppress_all_warnings()
except ImportError:
    pass

# GPU Libraries
try:
    import torch
    import torch.nn.functional as F
    from transformers import (
        AutoTokenizer, AutoModelForCausalLM, 
        pipeline, TextGenerationPipeline
    )
    from accelerate import init_empty_weights, load_checkpoint_and_dispatch
    import cupy as cp
    import numpy as np
    TORCH_AVAILABLE = torch.cuda.is_available()
    GPU_AVAILABLE = True
    print(f"🔥 GPU Support: CUDA Available = {TORCH_AVAILABLE}")
    if TORCH_AVAILABLE:
        print(f"🎮 GPU Device: {torch.cuda.get_device_name(0)}")
        print(f"💾 GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
except ImportError as e:
    TORCH_AVAILABLE = False
    GPU_AVAILABLE = False
    print(f"⚠️ GPU libraries not available: {e}")

# NVIDIA Monitoring
try:
    import pynvml
    import nvidia_ml_py3.nvidia_ml as nvml
    NVML_AVAILABLE = True
except ImportError:
    NVML_AVAILABLE = False


@dataclass
class GPUStats:
    """GPU statistics and monitoring data"""
    gpu_name: str
    gpu_utilization: float  # 0-100%
    memory_used: float     # GB
    memory_total: float    # GB
    memory_utilization: float  # 0-100%
    temperature: float     # Celsius
    power_draw: float      # Watts
    clock_speed: int       # MHz


class GPUMonitor:
    """Real-time GPU monitoring for RTX 4060"""
    
    def __init__(self):
        self.monitoring = False
        self.stats = None
        self.monitor_thread = None
        self.stats_queue = queue.Queue(maxsize=100)
        
        self._initialize_monitoring()
    
    def _initialize_monitoring(self):
        """Initialize NVIDIA monitoring"""
        if not NVML_AVAILABLE:
            print("⚠️ NVIDIA monitoring not available")
            return
        
        try:
            nvml.nvmlInit()
            self.device_count = nvml.nvmlDeviceGetCount()
            if self.device_count > 0:
                self.device_handle = nvml.nvmlDeviceGetHandleByIndex(0)
                gpu_name = nvml.nvmlDeviceGetName(self.device_handle).decode('utf-8')
                print(f"🎮 GPU Monitor initialized: {gpu_name}")
                return True
        except Exception as e:
            print(f"❌ GPU monitoring initialization failed: {e}")
            return False
    
    def start_monitoring(self):
        """Start real-time GPU monitoring"""
        if not NVML_AVAILABLE:
            return False
        
        if not self.monitoring:
            self.monitoring = True
            self.monitor_thread = threading.Thread(
                target=self._monitoring_loop,
                daemon=True
            )
            self.monitor_thread.start()
            print("🔥 GPU monitoring started")
            return True
        return False
    
    def stop_monitoring(self):
        """Stop GPU monitoring"""
        self.monitoring = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=1.0)
        print("🔇 GPU monitoring stopped")
    
    def _monitoring_loop(self):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                stats = self._get_gpu_stats()
                if stats:
                    self.stats = stats
                    try:
                        self.stats_queue.put_nowait(stats)
                    except queue.Full:
                        # Remove old stats to make room
                        try:
                            self.stats_queue.get_nowait()
                            self.stats_queue.put_nowait(stats)
                        except queue.Empty:
                            pass
                
                time.sleep(0.5)  # Update every 500ms
                
            except Exception as e:
                print(f"⚠️ GPU monitoring error: {e}")
                time.sleep(1.0)
    
    def _get_gpu_stats(self) -> Optional[GPUStats]:
        """Get current GPU statistics"""
        try:
            # GPU name
            gpu_name = nvml.nvmlDeviceGetName(self.device_handle).decode('utf-8')
            
            # Utilization
            util = nvml.nvmlDeviceGetUtilizationRates(self.device_handle)
            gpu_utilization = util.gpu
            
            # Memory info
            mem_info = nvml.nvmlDeviceGetMemoryInfo(self.device_handle)
            memory_used = mem_info.used / (1024**3)  # GB
            memory_total = mem_info.total / (1024**3)  # GB
            memory_utilization = (mem_info.used / mem_info.total) * 100
            
            # Temperature
            temperature = nvml.nvmlDeviceGetTemperature(
                self.device_handle, nvml.NVML_TEMPERATURE_GPU
            )
            
            # Power
            try:
                power_draw = nvml.nvmlDeviceGetPowerUsage(self.device_handle) / 1000.0  # Watts
            except:
                power_draw = 0.0
            
            # Clock speed
            try:
                clock_speed = nvml.nvmlDeviceGetClockInfo(
                    self.device_handle, nvml.NVML_CLOCK_GRAPHICS
                )
            except:
                clock_speed = 0
            
            return GPUStats(
                gpu_name=gpu_name,
                gpu_utilization=gpu_utilization,
                memory_used=memory_used,
                memory_total=memory_total,
                memory_utilization=memory_utilization,
                temperature=temperature,
                power_draw=power_draw,
                clock_speed=clock_speed
            )
            
        except Exception as e:
            print(f"❌ Error getting GPU stats: {e}")
            return None
    
    def get_latest_stats(self) -> Optional[GPUStats]:
        """Get the latest GPU statistics"""
        return self.stats


class CUDAAcceleratedProcessor:
    """CUDA-accelerated processing for various AI tasks"""
    
    def __init__(self):
        self.device = "cuda" if TORCH_AVAILABLE else "cpu"
        self.cuda_context = None
        self._initialize_cuda()
    
    def _initialize_cuda(self):
        """Initialize CUDA context"""
        if not TORCH_AVAILABLE:
            print("⚠️ CUDA not available, falling back to CPU")
            return
        
        try:
            # Set memory management
            torch.cuda.empty_cache()
            
            # Initialize CUDA context
            with torch.cuda.device(0):
                self.cuda_context = torch.cuda.current_device()
                print(f"🔥 CUDA context initialized on device: {self.cuda_context}")
                print(f"💾 Available GPU memory: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
            
        except Exception as e:
            print(f"❌ CUDA initialization failed: {e}")
            self.device = "cpu"
    
    def matrix_multiply_cuda(self, a: np.ndarray, b: np.ndarray) -> np.ndarray:
        """GPU-accelerated matrix multiplication"""
        try:
            if self.device == "cuda":
                # Convert to CuPy arrays for GPU processing
                a_gpu = cp.asarray(a)
                b_gpu = cp.asarray(b)
                
                # GPU matrix multiplication
                result_gpu = cp.matmul(a_gpu, b_gpu)
                
                # Convert back to numpy
                return cp.asnumpy(result_gpu)
            else:
                # CPU fallback
                return np.matmul(a, b)
                
        except Exception as e:
            print(f"❌ GPU matrix multiply error: {e}")
            return np.matmul(a, b)  # Fallback to CPU
    
    def tensor_operations_cuda(self, data: List[float], operation: str = "process") -> List[float]:
        """GPU-accelerated tensor operations"""
        try:
            if self.device == "cuda" and len(data) > 100:
                # Convert to PyTorch tensor on GPU
                tensor = torch.tensor(data, device=self.device, dtype=torch.float32)
                
                # Perform various operations
                if operation == "normalize":
                    result = F.normalize(tensor, p=2, dim=0)
                elif operation == "softmax":
                    result = F.softmax(tensor, dim=0)
                elif operation == "relu":
                    result = F.relu(tensor)
                elif operation == "process":
                    # Complex processing pipeline
                    result = tensor
                    result = F.relu(result)
                    result = F.normalize(result, p=2, dim=0)
                    result = result * 1.1  # Amplification
                else:
                    result = tensor
                
                # Convert back to CPU list
                return result.cpu().tolist()
            else:
                # CPU fallback for small data or no CUDA
                arr = np.array(data)
                if operation == "normalize":
                    norm = np.linalg.norm(arr)
                    return (arr / norm).tolist() if norm > 0 else data
                elif operation == "relu":
                    return np.maximum(0, arr).tolist()
                else:
                    return data
                
        except Exception as e:
            print(f"❌ GPU tensor operations error: {e}")
            return data
    
    def parallel_processing_cuda(self, data_batches: List[List[float]]) -> List[List[float]]:
        """GPU-accelerated parallel processing of data batches"""
        try:
            if self.device == "cuda" and len(data_batches) > 1:
                results = []
                
                for batch in data_batches:
                    # Process each batch on GPU
                    tensor = torch.tensor(batch, device=self.device, dtype=torch.float32)
                    
                    # Parallel processing operations
                    processed = F.relu(tensor)
                    processed = F.normalize(processed, p=2, dim=0)
                    processed = processed * torch.randn_like(processed) * 0.1 + processed
                    
                    results.append(processed.cpu().tolist())
                
                return results
            else:
                # CPU fallback
                return [batch for batch in data_batches]
                
        except Exception as e:
            print(f"❌ GPU parallel processing error: {e}")
            return data_batches


class LocalGPULanguageModel:
    """Local language model running on GPU for faster inference"""
    
    def __init__(self, model_name: str = "microsoft/DialoGPT-small"):
        self.model_name = model_name
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if TORCH_AVAILABLE else "cpu"
        self.pipeline = None
        self.model_loaded = False
        
        # Try to load a lightweight model for local processing
        self._load_model()
    
    def _load_model(self):
        """Load local language model onto GPU"""
        try:
            print(f"🤖 Loading {self.model_name} on {self.device}...")
            
            # Load tokenizer
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, padding_side='left')
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # Load model
            if self.device == "cuda":
                # Load model with GPU acceleration
                self.model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16,  # Use half precision for efficiency
                    device_map="auto",
                    trust_remote_code=True,
                    low_cpu_mem_usage=True
                )
                print(f"🔥 Model loaded on GPU with {torch.cuda.get_device_name(0)}")
            else:
                # CPU fallback
                self.model = AutoModelForCausalLM.from_pretrained(self.model_name)
                print("💻 Model loaded on CPU")
            
            # Create pipeline for easy inference
            self.pipeline = TextGenerationPipeline(
                model=self.model,
                tokenizer=self.tokenizer,
                device=0 if self.device == "cuda" else -1
            )
            
            self.model_loaded = True
            print("✅ Local GPU language model ready")
            
        except Exception as e:
            print(f"❌ Failed to load local model: {e}")
            print("💡 Continuing without local model, will use OpenAI API")
            self.model_loaded = False
    
    def generate_response(self, prompt: str, max_length: int = 100) -> str:
        """Generate response using local GPU model"""
        if not self.model_loaded:
            return "Local model not available. Please use OpenAI API."
        
        try:
            start_time = time.time()
            
            # Generate response
            with torch.no_grad():
                response = self.pipeline(
                    prompt,
                    max_new_tokens=max_length,
                    temperature=0.7,
                    do_sample=True,
                    pad_token_id=self.tokenizer.eos_token_id,
                    num_return_sequences=1,
                    truncation=True
                )
            
            generation_time = time.time() - start_time
            
            # Extract generated text
            generated_text = response[0]['generated_text']
            # Remove the original prompt from response
            if generated_text.startswith(prompt):
                generated_text = generated_text[len(prompt):].strip()
            
            print(f"⚡ Local GPU generation time: {generation_time:.2f}s")
            return generated_text
            
        except Exception as e:
            print(f"❌ Local generation error: {e}")
            return f"Generation error: {e}"
    
    def batch_generate(self, prompts: List[str]) -> List[str]:
        """Batch generation for multiple prompts"""
        if not self.model_loaded:
            return ["Local model not available"] * len(prompts)
        
        try:
            start_time = time.time()
            
            # Batch processing on GPU
            responses = []
            for prompt in prompts:
                response = self.generate_response(prompt, max_length=50)
                responses.append(response)
            
            batch_time = time.time() - start_time
            print(f"⚡ Batch generation time: {batch_time:.2f}s for {len(prompts)} prompts")
            
            return responses
            
        except Exception as e:
            print(f"❌ Batch generation error: {e}")
            return [f"Batch error: {e}"] * len(prompts)


class GPUAIProcessor:
    """Main GPU-accelerated AI processor combining all GPU capabilities"""
    
    def __init__(self):
        print("🚀 Initializing GPU AI Processor...")
        
        # Initialize components
        self.gpu_monitor = GPUMonitor()
        self.cuda_processor = CUDAAcceleratedProcessor()
        self.local_model = None  # Will be initialized if requested
        
        # Performance tracking
        self.processing_stats = {
            'total_requests': 0,
            'gpu_requests': 0,
            'cpu_fallbacks': 0,
            'average_gpu_time': 0.0,
            'average_cpu_time': 0.0
        }
        
        print("✅ GPU AI Processor initialized")
    
    def start_monitoring(self):
        """Start GPU monitoring"""
        return self.gpu_monitor.start_monitoring()
    
    def stop_monitoring(self):
        """Stop GPU monitoring"""
        self.gpu_monitor.stop_monitoring()
    
    def get_gpu_stats(self) -> Optional[GPUStats]:
        """Get current GPU statistics"""
        return self.gpu_monitor.get_latest_stats()
    
    def initialize_local_model(self, model_name: str = "microsoft/DialoGPT-small") -> bool:
        """Initialize local GPU language model"""
        try:
            print(f"🤖 Initializing local model: {model_name}")
            self.local_model = LocalGPULanguageModel(model_name)
            return self.local_model.model_loaded
        except Exception as e:
            print(f"❌ Failed to initialize local model: {e}")
            return False
    
    def process_with_gpu_acceleration(self, 
                                    data: Any, 
                                    processing_type: str = "general",
                                    use_local_model: bool = False) -> Dict[str, Any]:
        """Main GPU-accelerated processing function"""
        
        start_time = time.time()
        self.processing_stats['total_requests'] += 1
        
        result = {
            'success': False,
            'result': None,
            'processing_time': 0.0,
            'used_gpu': False,
            'gpu_stats': None
        }
        
        try:
            # Get GPU stats before processing
            gpu_stats = self.get_gpu_stats()
            result['gpu_stats'] = gpu_stats
            
            if processing_type == "text_generation" and use_local_model:
                if not self.local_model:
                    self.initialize_local_model()
                
                if self.local_model and self.local_model.model_loaded:
                    generated_text = self.local_model.generate_response(str(data))
                    result['result'] = generated_text
                    result['used_gpu'] = True
                    self.processing_stats['gpu_requests'] += 1
                else:
                    result['result'] = "Local model not available"
                    self.processing_stats['cpu_fallbacks'] += 1
            
            elif processing_type == "tensor_operations":
                if isinstance(data, list):
                    processed = self.cuda_processor.tensor_operations_cuda(data, "process")
                    result['result'] = processed
                    result['used_gpu'] = self.cuda_processor.device == "cuda"
                    if result['used_gpu']:
                        self.processing_stats['gpu_requests'] += 1
                    else:
                        self.processing_stats['cpu_fallbacks'] += 1
            
            elif processing_type == "matrix_operations":
                if isinstance(data, dict) and 'matrix_a' in data and 'matrix_b' in data:
                    a = np.array(data['matrix_a'])
                    b = np.array(data['matrix_b'])
                    matrix_result = self.cuda_processor.matrix_multiply_cuda(a, b)
                    result['result'] = matrix_result.tolist()
                    result['used_gpu'] = self.cuda_processor.device == "cuda"
                    if result['used_gpu']:
                        self.processing_stats['gpu_requests'] += 1
                    else:
                        self.processing_stats['cpu_fallbacks'] += 1
            
            elif processing_type == "parallel_processing":
                if isinstance(data, list) and all(isinstance(batch, list) for batch in data):
                    processed_batches = self.cuda_processor.parallel_processing_cuda(data)
                    result['result'] = processed_batches
                    result['used_gpu'] = self.cuda_processor.device == "cuda"
                    if result['used_gpu']:
                        self.processing_stats['gpu_requests'] += 1
                    else:
                        self.processing_stats['cpu_fallbacks'] += 1
            
            else:
                # General processing
                result['result'] = f"Processed: {data}"
                self.processing_stats['cpu_fallbacks'] += 1
            
            result['success'] = True
            
        except Exception as e:
            print(f"❌ GPU processing error: {e}")
            result['result'] = f"Processing error: {e}"
            self.processing_stats['cpu_fallbacks'] += 1
        
        # Update timing stats
        processing_time = time.time() - start_time
        result['processing_time'] = processing_time
        
        if result['used_gpu']:
            self.processing_stats['average_gpu_time'] = (
                (self.processing_stats['average_gpu_time'] * (self.processing_stats['gpu_requests'] - 1) + processing_time) 
                / self.processing_stats['gpu_requests']
            )
        else:
            self.processing_stats['average_cpu_time'] = (
                (self.processing_stats['average_cpu_time'] * (self.processing_stats['cpu_fallbacks'] - 1) + processing_time)
                / self.processing_stats['cpu_fallbacks']
            )
        
        return result
    
    def get_performance_stats(self) -> Dict[str, Any]:
        """Get performance statistics"""
        gpu_stats = self.get_gpu_stats()
        
        return {
            'processing_stats': self.processing_stats.copy(),
            'gpu_available': GPU_AVAILABLE,
            'cuda_available': TORCH_AVAILABLE,
            'device': self.cuda_processor.device,
            'current_gpu_stats': gpu_stats.__dict__ if gpu_stats else None,
            'gpu_efficiency': (
                self.processing_stats['gpu_requests'] / max(self.processing_stats['total_requests'], 1) * 100
            )
        }
    
    def cleanup(self):
        """Clean up GPU resources"""
        try:
            self.stop_monitoring()
            
            if TORCH_AVAILABLE:
                torch.cuda.empty_cache()
            
            print("🧹 GPU AI Processor cleaned up")
            
        except Exception as e:
            print(f"⚠️ GPU cleanup error: {e}")


# Test function
def test_gpu_ai_processor():
    """Test the GPU AI processor"""
    processor = GPUAIProcessor()
    
    print("🧪 Testing GPU AI Processor...")
    
    # Start monitoring
    processor.start_monitoring()
    
    # Test tensor operations
    test_data = list(range(1000))  # Large dataset for GPU benefit
    result = processor.process_with_gpu_acceleration(
        test_data, 
        "tensor_operations"
    )
    print(f"✅ Tensor ops result: GPU={result['used_gpu']}, Time={result['processing_time']:.3f}s")
    
    # Test matrix operations
    matrix_data = {
        'matrix_a': [[1, 2], [3, 4]],
        'matrix_b': [[5, 6], [7, 8]]
    }
    result = processor.process_with_gpu_acceleration(
        matrix_data,
        "matrix_operations"
    )
    print(f"✅ Matrix ops result: GPU={result['used_gpu']}, Time={result['processing_time']:.3f}s")
    
    # Test local model (if available)
    if TORCH_AVAILABLE:
        result = processor.process_with_gpu_acceleration(
            "Hello, how are you?",
            "text_generation",
            use_local_model=True
        )
        print(f"✅ Text generation: GPU={result['used_gpu']}, Time={result['processing_time']:.3f}s")
    
    # Show performance stats
    stats = processor.get_performance_stats()
    print("📊 Performance Stats:")
    for key, value in stats['processing_stats'].items():
        print(f"  {key}: {value}")
    
    # Show GPU stats
    gpu_stats = processor.get_gpu_stats()
    if gpu_stats:
        print(f"🎮 GPU Stats: {gpu_stats.gpu_utilization:.1f}% util, {gpu_stats.memory_used:.1f}GB used")
    
    processor.cleanup()
    print("✅ GPU AI Processor test complete")


if __name__ == "__main__":
    test_gpu_ai_processor()