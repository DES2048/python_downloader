import asyncio
import aiohttp
import os
from collections import namedtuple
from typing import Iterable, List
from utils import Link

tasks_all:int = 0
tasks_done:int = 0
tasks_failed:int =0
tasks_counter:int =0


class PayloadedTask(asyncio.Task):
    
    def __init__(self, coro, payload, *, loop=None,name=None):
        super().__init__(coro, loop=loop, name=name)
        self._payload=payload
   
    def payload(self):
        return self._payload


def payloaded_task_factory(loop,coro,payload):
    return PayloadedTask(coro,loop)
         
DownloadResult = namedtuple('DownloadResult', 'url status error_message')


def print_dn_status(url, error_message=None):
    status = 'OK' if error_message is None else 'FAIL'
    error = '' if error_message is None else ' ' + error_message
    
    print(f'({tasks_counter+1}/{tasks_all}) - {url}: {status}{error}')


async def request_with_retry(method: str, url:str, session: aiohttp.ClientSession, retries=5):
    last_err = None
    
    for _ in range(retries):
        try:
            async with session.get(url) as r:
                return r
        except aiohttp.ClientConnectionError as e:
            last_err = e
    
    raise last_err


async def download_file(session: aiohttp.ClientSession, url: str, filename: str):
    error_message = None
    status = 200
    
    # await asyncio.sleep(1)
    # TODO  retry on connection or timeout error   
    try:
        r = await request_with_retry(
            url=url,
            method="GET",
            session=session
        )
        if r.ok:
            
            content = await r.read()
                
            with open(filename, 'wb') as f:
                f.write(content)
               
        else:
            status = r.status,
            error_message=status
     
    except aiohttp.ClientError as e:
        error_message = str(e)
        status = 0
    finally:
        print_dn_status(url, error_message)

    return DownloadResult(
         url, 
         status, 
         error_message
     )

           
def get_results_from_done_tasks(tasks):
    return [
        task.result() 
        for task in tasks if task.done() and not task.exception()
    ]
    

def create_dn_tasks(session: aiohttp.ClientSession, links: Iterable, dn_folder: str) -> List[asyncio.Task]:
    
    def _done_callback(task):
        
        global tasks_failed
        global tasks_done
        global tasks_counter
        
        tasks_counter+=1
        
        if task.exception():
            tasks_failed+=1
            return
        result = task.result()
        if not result.status  == 200:
            tasks_failed+=1
            return
        tasks_done+=1
          
    tasks = [asyncio.create_task(
        download_file(
            session=session, 
            url=link.url, 
            filename=os.path.join(dn_folder, link.name)
        )
     ) for link in links]
    
    for task in tasks:
        task.add_done_callback(_done_callback)
    
    return tasks


async def download_links(links, content_folder):
    
    global tasks_all
    
    tasks_all = len(links)
    
    print('*** START DOWNLOADING ***')
    
    connector= aiohttp.TCPConnector(limit=10)
    
    async with aiohttp.ClientSession(
        connector=connector
    ) as session:
       
        dn_task = create_dn_tasks(
            session,
            links,
            content_folder
        )
       
        results = None
        
        try:   
            results = await asyncio.gather(
                *dn_task
            )
        except Exception as e:
            print(repr(e))
            # gather results from done tasks
            results = get_results_from_done_tasks(
                dn_task
            )    
    
    print('*** DOWNLOAD COMPLETE ***')
    print(f'{tasks_done} of {tasks_all} done')
    print(f'{tasks_failed} FAILED')
    
    return results
