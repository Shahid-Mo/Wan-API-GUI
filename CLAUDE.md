# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

### Running the Application
```bash
# Install dependencies
pip install -r requirements.txt

# Set API key (required)
export DASHSCOPE_API_KEY="your-api-key-here"

# Run the Gradio interface
python wan_video_generator.py
```

### Development
```bash
# Test API connectivity (manual testing)
python -c "import os, requests; print('API Key:', 'Set' if os.getenv('DASHSCOPE_API_KEY') else 'Missing')"
```

## Architecture

This is a Gradio-based web application that provides a GUI for Alibaba's Wan 2.2 text-to-video API. The application follows a simple client-server pattern:

### Core Components

**WanVideoGenerator Class (`wan_video_generator.py`)**
- Handles all API interactions with DashScope's video generation endpoints
- Implements asynchronous task workflow: create task → poll status → download video
- Manages authentication via `DASHSCOPE_API_KEY` environment variable
- Downloads temporary videos to local storage for Gradio display

**Gradio Interface**
- Single-page application with prompt input and advanced settings
- Real-time progress tracking during 1-2 minute video generation process
- Automatic video download and display after successful generation
- Supports all Wan model variants (2.2-t2v-plus, 2.1-t2v-turbo, 2.1-t2v-plus)

### API Workflow
1. **Task Creation**: POST to `/services/aigc/video-generation/video-synthesis` with async header
2. **Status Polling**: GET `/tasks/{task_id}` every 15 seconds until completion
3. **Video Retrieval**: Download from temporary OSS URL (24-hour expiry)
4. **Local Storage**: Save to temp file for Gradio video component

### Configuration
- API endpoint: `https://dashscope-intl.aliyuncs.com/api/v1`
- Supported resolutions: 480P, 720P, 1080P with various aspect ratios
- Fixed video duration: 5 seconds
- Timeout: 15 minutes maximum (60 polling attempts)

## API Key Management
The application requires `DASHSCOPE_API_KEY` environment variable. The key is used for:
- Bearer token authentication in API requests
- Rate limiting and billing through DashScope service
- Access to Wan model variants based on subscription tier