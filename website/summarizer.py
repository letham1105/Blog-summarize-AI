# website/api_views.py
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

# Dùng lại hàm core từ file cũ (nếu có) hoặc tạo mới ở đây
from transformers import pipeline
import torch

# Load model 1 lần duy nhất
device = 0 if torch.cuda.is_available() else -1
_summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=device)

def generate_summaries(text: str):
    if len(text.split()) < 50:
        return None, None, None
    short = _summarizer(text, max_length=60, min_length=25, do_sample=False)[0]["summary_text"]
    medium = _summarizer(text, max_length=140, min_length=80, do_sample=False)[0]["summary_text"]
    detailed = _summarizer(text, max_length=300, min_length=150, do_sample=False)[0]["summary_text"]
    return short.strip().capitalize() + ".", medium.strip().capitalize() + ".", detailed.strip().capitalize() + "."

@api_view(['POST'])
def summarize_text(request):
    text = request.data.get('text', '').strip()
    
    if not text or len(text.split()) < 50:
        return Response({"error": "Vui lòng gửi ít nhất 50 từ"}, status=status.HTTP_400_BAD_REQUEST)

    short, medium, detailed = generate_summaries(text)
    
    return Response({
        "short": short,
        "medium": medium,
        "detailed": detailed,
        "original_words": len(text.split()),
        "compression": {
            "short": round((1 - len(short.split()) / len(text.split())) * 100, 1),
            "medium": round((1 - len(medium.split()) / len(text.split())) * 100, 1),
        }
    })
