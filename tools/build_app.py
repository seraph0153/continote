"""claude.ai 아티팩트판: src/conti.src.html + private/songs.json → private/app/conti.html (개인용, 배포하지 않음)"""
import os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(root, 'src', 'conti.src.html'), encoding='utf-8').read()
songs = open(os.path.join(root, 'private', 'songs.json'), encoding='utf-8').read().replace('</', '<\\/')
os.makedirs(os.path.join(root, 'private', 'app'), exist_ok=True)
out = os.path.join(root, 'private', 'app', 'conti.html')
# 바탕화면 한글 콘티에서 뽑은 옛 콘티(private/콘티기록_추출/추출/contis.json)를 '이맘때' 탭용으로 줄여 넣는다
import json
arc_path = os.path.join(root, 'private', '콘티기록_추출', '추출', 'contis.json')
arc = []
if os.path.exists(arc_path):
    for r in json.load(open(arc_path, encoding='utf-8')):
        t = [[x.get('matched') or x.get('title'), x.get('key') or ''] for x in r.get('songs', []) if (x.get('matched') or x.get('title'))]
        if t:
            o = {'d': r['date'], 'w': r.get('church', ''), 's': r.get('service', ''), 't': t}
            if r.get('part') == '설교': o['p'] = 1
            arc.append(o)
arc_json = json.dumps(arc, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
open(out, 'w', encoding='utf-8').write(src.replace('__SONGS__', songs).replace('__ARCHIVE__', arc_json))
print('옛 콘티', len(arc), '개')
print(out, os.path.getsize(out) // 1024, 'KB')
