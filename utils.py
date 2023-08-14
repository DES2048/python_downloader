import os
import json
from pathlib import Path
from collections import namedtuple
from functools import reduce
from typing import List, Set, Iterable

# PLAN
Link = namedtuple("Link", 'url name size')

def link_object_hook(obj):
    return Link(obj['url'], obj['name'], int(obj.get('size', 0)))

# TODO close file if filename str
def read_json(filename:any) -> List[Link]:
    fp = None
    if type(filename) == str:
        fp=open(filename, 'rt')
    else:
        fp=filename
        
    with fp as f:
        links = json.load(fp, object_hook=link_object_hook)
    
        return links

# TODO check folder creation permission
def ensure_download_folder(folder_name:str) -> None:
    if not os.path.exists(folder_name):
        os.mkdir(folder_name)


def read_done_links(fname:str) -> Set[str]:
    fpath = Path(fname)
    
    if not fpath.exists():
        return set()
    
    with open(fpath, 'rt') as fp:
        return set((line.rstrip() for line in fp)) 

  
def filter_links_by_cmp_file(links, cmp_file):
   
    cmp_set =read_done_links(cmp_file)
    
    return list(
        filter(lambda e: e.url not in cmp_set, links)
    )
 

def get_downloable_links(links_src,content_folder, done_links=None, nums=None):
     
    links = read_json(links_src)
     
    if done_links is not None:
        links = filter_links_by_cmp_file(links, done_links)
        
     # set of files to check already downloaded files
    existed_files_set = set(
        next(os.walk(content_folder))[2]
    )
    
    links = list(
        filter(lambda l: l.name not in existed_files_set, links)
    )
    
    if nums:
        return links[:nums]
    else:
        return links


def write_result(results, links_done_file):
    path = Path(links_done_file)
    
    # TODO check file open mode
    mode = 'a' if path.exists() else 'w'
    
    with open(links_done_file, mode)  as f:
        f.writelines(
             (
                 f'{result.url}\n' 
                  for result in results if result.status==200)
          )   


def bytes_represent(size):
    if size < 1024:
        return f'{bytes} b'
    
    kb,b = divmod(size, 1024)

    if kb < 1024:
        return f'{kb},{b} kb'
    
    mb, kb = divmod(kb, 1024)

    if mb < 1024:
        return f'{mb},{kb} mb'
    
    gb, mb = divmod(mb, 1024)
    
    #if gb < 1024:
    return f'{gb},{mb} gb'


def links_total_size(links:Iterable[Link]) -> int:
    return reduce(
        lambda acc, e: acc+e.size,
        links,
        0)