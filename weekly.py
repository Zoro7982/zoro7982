"""Update only the marked coding-time block when WakaTime is connected."""
import base64
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


def render(languages):
    rows = []
    for item in languages[:6]:
        name = item['name'].replace('`', '').replace('\n', ' ')[:18]
        percent = float(item['percent'])
        filled = max(0, min(16, round(percent * 16 / 100)))
        bar = '█' * filled + '░' * (16 - filled)
        rows.append(f"{name:<18} {item['text']:>15}  {bar}  {percent:5.1f}%")
    return '\n'.join(rows) or 'No activity tracked'


def update(key):
    token = base64.b64encode(key.encode()).decode()
    request = Request('https://wakatime.com/api/v1/users/current/stats/last_7_days',
                      headers={'Authorization': 'Basic ' + token})
    with urlopen(request, timeout=30) as response:
        if response.status != 200:
            return
        data = json.load(response)['data']
    path = Path('README.md')
    before, rest = path.read_text().split('<!-- weekly:start -->')
    _, after = rest.split('<!-- weekly:end -->')
    path.write_text(before + '<!-- weekly:start -->\n```text\n' +
                    render(data['languages']) + '\n```\n<!-- weekly:end -->' + after)


if __name__ == '__main__' and os.getenv('WAKATIME_API_KEY'):
    update(os.environ['WAKATIME_API_KEY'])
