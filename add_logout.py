import os
import re

template_dir = r'c:\Users\NIKHIL\Desktop\sfd-project\stale-fruit-detection\templates'
targets = ['index.html', 'dashboard.html', 'history.html', 'result.html']

logout_btn = '\n                <a href="/logout" class="nav-btn" style="border-color:rgba(239,68,68,0.3); color:#f87171; margin-left:12px;">🚪 Logout</a>'

for filename in targets:
    filepath = os.path.join(template_dir, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # We find: <a href="/admin-login" class="nav-btn">🛡️ Admin</a>
        # and insert the logout button right after it.
        target_str = '<a href="/admin-login" class="nav-btn">🛡️ Admin</a>'
        if target_str in content and '/logout' not in content:
            content = content.replace(target_str, target_str + logout_btn)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"Updated {filename}")

print('Done adding logout buttons.')
