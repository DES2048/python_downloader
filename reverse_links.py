import json

def reverse_by_name(src, dst):
    with open(src) as f:
        content = json.load(f)
    reordered = sorted(content, key=lambda e: e['name'])
    with open(dst, 'w') as f:
        json.dump(reordered, f)

reverse_by_name('../lol_gifs.json', '../lol_gifs_r.json')
        
    