import os
import re

template_dir = r'c:\Users\NIKHIL\Desktop\sfd-project\stale-fruit-detection\templates'

for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Remove three-bg-container
        content = re.sub(r'\s*<!--.*?-->\s*<div id="three-bg-container"></div>', '', content)
        content = re.sub(r'\s*<div id="three-bg-container"></div>', '', content)
        
        # Remove floating fruits CSS
        content = re.sub(r'\s*<!--.*?-->\s*<div class="floating-fruits-css">.*?</div>', '', content, flags=re.DOTALL)
        content = re.sub(r'\s*<div class="floating-fruits-css">.*?</div>', '', content, flags=re.DOTALL)
        
        # Remove Three.js scripts
        content = re.sub(r'\s*<!--.*?-->\s*<script src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/r128/three\.min\.js"></script>', '', content)
        content = re.sub(r'\s*<script src="https://cdnjs\.cloudflare\.com/ajax/libs/three\.js/r128/three\.min\.js"></script>', '', content)
        
        content = re.sub(r'\s*<!--.*?-->\s*<script src="\{\{\s*url_for\(\'static\',\s*filename=\'js/three-bg\.js\'\)\s*\}\}"></script>', '', content)
        content = re.sub(r'\s*<script src="\{\{\s*url_for\(\'static\',\s*filename=\'js/three-bg\.js\'\)\s*\}\}"></script>', '', content)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
print('Done modifying templates.')
