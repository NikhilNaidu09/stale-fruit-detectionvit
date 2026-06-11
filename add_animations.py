import os

template_dir = r'c:\Users\NIKHIL\Desktop\sfd-project\stale-fruit-detection\templates'

injection_str = """
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="{{ url_for('static', filename='js/three-bg.js') }}"></script>
</body>
"""

for filename in os.listdir(template_dir):
    if filename.endswith('.html'):
        filepath = os.path.join(template_dir, filename)
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already present to avoid duplication
        if 'three-bg.js' not in content:
            content = content.replace('</body>', injection_str)
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Added Three.js to {filename}")

print('Done injecting Three.js script.')
