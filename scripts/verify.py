"""Standard-library integrity checks; not a full app/browser audit."""
from pathlib import Path
import json,re,math
root=Path(__file__).resolve().parents[1]
def load(p):return json.loads((root/p).read_text())
def contrast(a,b):
    def lum(c):
        vals=[int(c[i:i+2],16)/255 for i in (1,3,5)]
        return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for w,v in zip((.2126,.7152,.0722),vals))
    l,h=sorted((lum(a),lum(b)));return (h+.05)/(l+.05)
for name in ['repositories','skills','plugins','mcp-servers']:
    reg=load('registries/'+name+'.json')
    assert reg['schema_version']==1 and reg['entries']
    assert len({x['name'] for x in reg['entries']})==len(reg['entries'])
    assert all(x['purpose'] and x['status'] for x in reg['entries'])
    print(f'{name}: {len(reg["entries"])} entries OK')
skills=[x for x in load('registries/skills.json')['entries'] if x['status']=='project-authored']
assert len(skills)==11
for x in skills:
    s=(root/x['path']).read_text()
    assert s.startswith('---\nname: '+x['name']+'\n') and '## شرط القبول' in s
p=load('design-tokens/palettes.json')['entries']; t=load('design-tokens/themes.json')
ids=[f'theme-{i:02}' for i in range(1,43)]
assert [x['id'] for x in p]==[x['id'] for x in t['entries']]==ids and t['scope']=='global'
assert len({tuple(x['colors']) for x in p})==42 and len({x['reference_sha256'] for x in p})==42
assert all(re.fullmatch('[0-9a-f]{64}',x['reference_sha256']) for x in p)
css=(root/'design-tokens/theme.css').read_text(); preview=(root/'design-preview/index.html').read_text()
checks=0; min_text=99
for theme in t['entries']:
    assert f'<option value="{theme["id"]}">' in preview
    for mode in ['light','dark']:
        a=theme[mode]; assert all(re.fullmatch('#[0-9A-F]{6}',x) for x in a.values())
        selector=f':root[data-theme="{theme["id"]}"][data-mode="{mode}"]'
        line=next(l for l in css.splitlines() if selector in l)
        for k,v in a.items():assert f'--q-{k}: {v};' in line
        for bg in ['background','surface','surface-alt']:
            for fg in ['text','muted','accent']:
                ratio=contrast(a[fg],a[bg]);assert ratio>=4.5,(theme['id'],mode,fg,bg,ratio)
                min_text=min(min_text,ratio);checks+=1
            for fg in ['focus','border']:
                assert contrast(a[fg],a[bg])>=3;checks+=1
        assert contrast(a['on-primary'],a['primary'])>=4.5;checks+=1
assert 'root.dataset.theme=theme.value' in preview and 'root.dataset.mode=mode.value' in preview
assert '<svg' not in preview and '<canvas' not in preview
assert len({tuple(x['light'].items()) for x in t['entries']})==42
print(f'11 local SKILL.md; 42 unique themes × 2 modes; {checks} contrast pairs OK (minimum text ratio {min_text:.3f}:1)')
print('PASS: registry, skill and static theme checks; browser/app/content not tested.')
