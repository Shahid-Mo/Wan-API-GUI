# Wan 2.2 Text-to-Video Generator

A Gradio web interface for Alibaba's Wan 2.2 text-to-video API that generates 5-second videos from text prompts.

## Features

- 🎬 Generate videos from text prompts using Wan 2.2 models
- 🎛️ Advanced settings (resolution, negative prompts, seeds, etc.)
- 📊 Real-time progress tracking with polling
- 💾 Automatic video download and display
- 🖼️ Multiple resolution options (480P, 720P, 1080P)
- 📝 Detailed generation information display

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set your API key:**
   ```bash
   export DASHSCOPE_API_KEY="your-api-key-here"
   ```

3. **Run the application:**
   ```bash
   python wan_video_generator.py
   ```

## Usage

1. Enter a descriptive text prompt
2. Optionally adjust advanced settings:
   - Model selection (wan2.2-t2v-plus recommended)
   - Resolution (1920*1080 default)
   - Negative prompt for excluding unwanted elements
   - Prompt rewriting for better results
   - Seed for reproducible results
3. Click "Generate Video" and wait for processing (1-2 minutes)
4. View and download the generated video

## Supported Models

- **wan2.2-t2v-plus** (Recommended): Latest model with improved visual details
  - Resolutions: 480P, 1080P
- **wan2.1-t2v-turbo**: Faster processing
  - Resolutions: 480P, 720P  
- **wan2.1-t2v-plus**: Previous professional edition
  - Resolution: 720P only

## Resolution Options

### 1080P (wan2.2-t2v-plus only)
- 1920×1080 (16:9)
- 1080×1920 (9:16)
- 1440×1440 (1:1)
- 1632×1248 (4:3)
- 1248×1632 (3:4)

### 720P
- 1280×720 (16:9)
- 720×1280 (9:16)
- 960×960 (1:1)
- 1088×832 (4:3)
- 832×1088 (3:4)

### 480P
- 832×480 (16:9)
- 480×832 (9:16)
- 624×624 (1:1)

## Tips for Better Results

- Be specific and descriptive in your prompts
- Include details about motion, lighting, camera angles
- Use negative prompts to exclude unwanted elements
- Enable prompt rewriting for shorter prompts
- Experiment with different seeds for variations

## Pricing

- **wan2.2-t2v-plus**: $0.02/second (480P), $0.10/second (1080P)
- **wan2.1-t2v-turbo**: $0.036/second (480P/720P)
- **wan2.1-t2v-plus**: $0.10/second (720P)

Each video is 5 seconds long. Free quota available for new users.

## Requirements

- Python 3.7+
- Valid DASHSCOPE_API_KEY
- Internet connection for API calls