import gradio as gr
import requests
import time
import os
from typing import Optional, Dict, Any
import tempfile
import urllib.request

class WanVideoGenerator:
    def __init__(self):
        self.api_key = os.getenv('DASHSCOPE_API_KEY')
        if not self.api_key:
            raise ValueError("DASHSCOPE_API_KEY environment variable is required")
        
        self.base_url = "https://dashscope-intl.aliyuncs.com/api/v1"
        self.headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json',
            'X-DashScope-Async': 'enable'
        }
    
    def create_task(self, prompt: str, model: str = "wan2.2-t2v-plus", 
                   size: str = "1920*1080", negative_prompt: str = "",
                   prompt_extend: bool = True, watermark: bool = False,
                   seed: Optional[int] = None) -> Dict[str, Any]:
        """Create a video generation task"""
        
        payload = {
            "model": model,
            "input": {
                "prompt": prompt
            },
            "parameters": {
                "size": size,
                "prompt_extend": prompt_extend,
                "watermark": watermark
            }
        }
        
        if negative_prompt:
            payload["input"]["negative_prompt"] = negative_prompt
        
        if seed is not None:
            payload["parameters"]["seed"] = seed
        
        response = requests.post(
            f"{self.base_url}/services/aigc/video-generation/video-synthesis",
            headers=self.headers,
            json=payload
        )
        
        if response.status_code != 200:
            raise Exception(f"Task creation failed: {response.text}")
        
        return response.json()
    
    def check_task_status(self, task_id: str) -> Dict[str, Any]:
        """Check the status of a video generation task"""
        
        response = requests.get(
            f"{self.base_url}/tasks/{task_id}",
            headers={'Authorization': f'Bearer {self.api_key}'}
        )
        
        if response.status_code != 200:
            raise Exception(f"Task status check failed: {response.text}")
        
        return response.json()
    
    def download_video(self, video_url: str) -> str:
        """Download video from URL and return local path"""
        
        temp_file = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
        temp_path = temp_file.name
        temp_file.close()
        
        urllib.request.urlretrieve(video_url, temp_path)
        return temp_path
    
    def generate_video(self, prompt: str, model: str, size: str, 
                      negative_prompt: str, prompt_extend: bool, 
                      watermark: bool, seed: Optional[int],
                      progress=gr.Progress()) -> tuple:
        """Main function to generate video with progress tracking"""
        
        try:
            progress(0.1, desc="Creating task...")
            
            # Create task
            result = self.create_task(
                prompt=prompt,
                model=model,
                size=size,
                negative_prompt=negative_prompt,
                prompt_extend=prompt_extend,
                watermark=watermark,
                seed=seed
            )
            
            task_id = result['output']['task_id']
            progress(0.2, desc=f"Task created: {task_id}")
            
            # Poll for completion
            max_attempts = 60  # 15 minutes max (15 second intervals)
            attempt = 0
            
            while attempt < max_attempts:
                progress(0.2 + (attempt / max_attempts) * 0.7, 
                        desc=f"Processing... (attempt {attempt + 1}/{max_attempts})")
                
                status_result = self.check_task_status(task_id)
                status = status_result['output']['task_status']
                
                if status == 'SUCCEEDED':
                    progress(0.9, desc="Downloading video...")
                    
                    video_url = status_result['output']['video_url']
                    local_path = self.download_video(video_url)
                    
                    progress(1.0, desc="Complete!")
                    
                    # Return video path and info
                    info = {
                        'Task ID': task_id,
                        'Original Prompt': status_result['output'].get('orig_prompt', prompt),
                        'Actual Prompt': status_result['output'].get('actual_prompt', 'N/A'),
                        'Duration': f"{status_result['usage']['video_duration']} seconds",
                        'Resolution': status_result['usage']['video_ratio'],
                        'Submit Time': status_result['output'].get('submit_time', 'N/A'),
                        'End Time': status_result['output'].get('end_time', 'N/A')
                    }
                    
                    info_text = "\n".join([f"**{k}:** {v}" for k, v in info.items()])
                    
                    return local_path, info_text, ""
                
                elif status == 'FAILED':
                    error_msg = status_result['output'].get('message', 'Unknown error')
                    return None, "", f"❌ Task failed: {error_msg}"
                
                elif status == 'CANCELED':
                    return None, "", "❌ Task was canceled"
                
                # Continue polling
                time.sleep(15)
                attempt += 1
            
            return None, "", "❌ Task timed out after 15 minutes"
            
        except Exception as e:
            return None, "", f"❌ Error: {str(e)}"

def create_interface():
    generator = WanVideoGenerator()
    
    with gr.Blocks(title="Wan 2.2 Text-to-Video Generator", theme=gr.themes.Soft()) as interface:
        gr.Markdown("# 🎬 Wan 2.2 Text-to-Video Generator")
        gr.Markdown("Generate 5-second videos from text prompts using Alibaba's Wan 2.2 model")
        
        with gr.Row():
            with gr.Column(scale=1):
                prompt = gr.Textbox(
                    label="Text Prompt",
                    placeholder="A kitten running in the moonlight",
                    lines=3,
                    max_lines=5
                )
                
                with gr.Accordion("Advanced Settings", open=False):
                    model = gr.Dropdown(
                        choices=["wan2.2-t2v-plus", "wan2.1-t2v-turbo", "wan2.1-t2v-plus"],
                        value="wan2.2-t2v-plus",
                        label="Model"
                    )
                    
                    size = gr.Dropdown(
                        choices=[
                            "1920*1080", "1080*1920", "1440*1440", "1632*1248", "1248*1632",  # 1080P
                            "1280*720", "720*1280", "960*960", "1088*832", "832*1088",        # 720P
                            "832*480", "480*832", "624*624"                                    # 480P
                        ],
                        value="1920*1080",
                        label="Resolution"
                    )
                    
                    negative_prompt = gr.Textbox(
                        label="Negative Prompt (Optional)",
                        placeholder="low resolution, error, worst quality",
                        lines=2
                    )
                    
                    with gr.Row():
                        prompt_extend = gr.Checkbox(
                            label="Enable Prompt Rewriting",
                            value=True,
                            info="Improves results for shorter prompts"
                        )
                        watermark = gr.Checkbox(
                            label="Add Watermark",
                            value=False,
                            info="Adds 'Generated by AI' watermark"
                        )
                    
                    seed = gr.Number(
                        label="Seed (Optional)",
                        placeholder="Random seed for reproducibility",
                        precision=0,
                        minimum=0,
                        maximum=2147483647
                    )
                
                generate_btn = gr.Button("🎬 Generate Video", variant="primary", size="lg")
            
            with gr.Column(scale=1):
                video_output = gr.Video(label="Generated Video")
                info_output = gr.Markdown(label="Generation Info")
                error_output = gr.Markdown()
        
        # Event handlers
        generate_btn.click(
            fn=generator.generate_video,
            inputs=[prompt, model, size, negative_prompt, prompt_extend, watermark, seed],
            outputs=[video_output, info_output, error_output],
            show_progress=True
        )
        
        # Examples
        gr.Examples(
            examples=[
                ["A kitten running in the moonlight", "wan2.2-t2v-plus", "1920*1080", "", True, False, None],
                ["A majestic eagle soaring over mountains", "wan2.2-t2v-plus", "1920*1080", "", True, False, None],
                ["Colorful flowers blooming in spring garden", "wan2.2-t2v-plus", "1920*1080", "", True, False, None],
                ["Ocean waves crashing on rocky shore", "wan2.2-t2v-plus", "1920*1080", "", True, False, None],
            ],
            inputs=[prompt, model, size, negative_prompt, prompt_extend, watermark, seed],
        )
        
        gr.Markdown("""
        ### 📝 Usage Notes:
        - **Processing Time**: Wan 2.2 takes 1-2 minutes, older models take 2+ minutes
        - **Video Duration**: All videos are exactly 5 seconds long
        - **API Key**: Set your `DASHSCOPE_API_KEY` environment variable
        - **Video Links**: Generated videos are temporary (24h) and automatically downloaded
        
        ### 🎯 Prompt Tips:
        - Be descriptive and specific
        - Include details about motion, lighting, and style
        - Use negative prompts to exclude unwanted elements
        """)
    
    return interface

if __name__ == "__main__":
    interface = create_interface()
    interface.launch(share=True, server_name="0.0.0.0")