import json
import os
import subprocess
import sys
import webview


DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
DATA_FILE = os.path.join(DATA_DIR, 'prompts.json')

INITIAL_DATA = {
    "root": {"id": "root", "type": "folder", "name": "Root", "children": []},
    "items": {}
}


class Api:
    def load_data(self):
        if not os.path.exists(DATA_FILE):
            os.makedirs(DATA_DIR, exist_ok=True)
            with open(DATA_FILE, 'w', encoding='utf-8') as f:
                json.dump(INITIAL_DATA, f, ensure_ascii=False, indent=2)
            return INITIAL_DATA
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_data(self, data):
        os.makedirs(DATA_DIR, exist_ok=True)
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True

    def copy_to_clipboard(self, text):
        # Try pyperclip first (most reliable)
        try:
            import pyperclip
            pyperclip.copy(text)
            return True
        except Exception:
            pass
        # Fallback: PowerShell with stdin (handles Unicode)
        try:
            ps_cmd = (
                'Add-Type -AssemblyName System.Windows.Forms; '
                '[System.Windows.Forms.Clipboard]::SetText([Console]::In.ReadToEnd())'
            )
            proc = subprocess.Popen(
                ['powershell', '-NoProfile', '-NonInteractive', '-Command', ps_cmd],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            proc.communicate(input=text.encode('utf-8'))
            return True
        except Exception:
            return False


if __name__ == '__main__':
    api = Api()

    index_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'app', 'index.html')
    url = 'file:///' + index_path.replace('\\', '/')

    window = webview.create_window(
        title='Prompt Basket',
        url=url,
        js_api=api,
        width=960,
        height=680,
        min_size=(700, 500),
        resizable=True,
        text_select=False,
    )

    webview.start()
