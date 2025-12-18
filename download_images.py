#!/usr/bin/env python
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'picturesstore.settings')
django.setup()

import requests
from django.core.files import File
from shop.models import Painting
from io import BytesIO

def download_images():
    paintings = Painting.objects.all()
    
    image_urls = [
        'https://images.unsplash.com/photo-1541961017774-22349e4a1262?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1513475382585-d06e58bcb0e0?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1536924940846-227afb31e2a5?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1578926315608-2d7555c8f89b?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1495616811223-4d98c6e9c869?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1578301978018-3005759f48f7?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1579546929518-9e396f3cc809?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1490750967868-88aa4486c946?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1549056572-75914d6d3e77?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1493514789931-586cb221d7a7?w=800&h=1000&fit=crop',
        'https://images.unsplash.com/photo-1561736778-92e52a7769ef?w=800&h=1000&fit=crop',
    ]
    
    print(f'Found {paintings.count()} paintings to update')
    
    for index, painting in enumerate(paintings):
        try:
            if painting.image and painting.image.name:
                print(f'Painting "{painting.title}" already has image, skipping')
                continue
            
            image_url = image_urls[index % len(image_urls)]
            print(f'Downloading image for "{painting.title}"...')
            
            response = requests.get(image_url, timeout=15)
            response.raise_for_status()
            
            file_extension = 'jpg'
            if 'content-type' in response.headers:
                if 'png' in response.headers['content-type']:
                    file_extension = 'png'
            
            filename = f'{painting.slug}_{painting.id}.{file_extension}'
            image_file = BytesIO(response.content)
            painting.image.save(filename, File(image_file), save=True)
            
            print(f'Image loaded for "{painting.title}"')
            
        except Exception as e:
            print(f'Error loading image for "{painting.title}": {str(e)}')
            continue
    
    print('Image download completed!')

if __name__ == '__main__':
    download_images()

