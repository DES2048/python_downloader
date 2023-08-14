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

         
DownloadResult = namedtuple('DownloadResult', 'url status error_message')


def print_dn_status(url, error_message=None):
    status = 'OK' if error_message is None else 'FAIL'
    error = '' if error_message is None else ' ' + error_message
    
    print(f'({tasks_counter+1}/{tasks_all}) - {url}: {status}{error}')


async def request_with_retry(method: str, url:str, 
                             session: aiohttp.ClientSession, 
                             retries=5) -> aiohttp.ClientResponse:
    
    last_err = None
    
    for _ in range(retries):
        try:
            return await session.get(url)
        except (aiohttp.ClientConnectionError, asyncio.TimeoutError) as e:
            last_err = e
    
    raise last_err

# FIXME repeated task counter when download fail
async def download_file(session: aiohttp.ClientSession, url: str, filename: str, 
                        retries: int=5) -> DownloadResult:
    error_message = None
    status = 200
    
    # await asyncio.sleep(1)
    # TODO  retry on connection or timeout error    
    r = None
    try:
        r = await request_with_retry(
            url=url,
            method="GET",
            session=session,
            retries=retries
        )
        if r.ok:
            
            content = await r.read()
                
            with open(filename, 'wb') as f:
                f.write(content)
               
        else:
            status = r.status
            error_message=str(status)
     
    except (aiohttp.ClientError, aiohttp.ClientConnectionError, asyncio.TimeoutError) as e:
        print('catch this!')
        
        error_message = str(e) if str(e) else str(type(e).__name__)
        status = 0
    finally:
        if r is not None:
            r.close()
        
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
    

def create_dn_tasks(session: aiohttp.ClientSession, links: Iterable[Link], dn_folder: str) -> List[asyncio.Task]:
    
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


async def download_links(links: Iterable[Link], content_folder: str, conns: int=10):
    
    global tasks_all
    
    tasks_all = len(links)
    
    print('*** START DOWNLOADING ***')
    
    connector= aiohttp.TCPConnector(limit=conns)
    
    async with aiohttp.ClientSession(
        connector=connector,
        timeout=aiohttp.ClientTimeout(total=15)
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
            # print(repr(e))
            from traceback import print_exc
            print_exc()
            # gather results from done tasks
            results = get_results_from_done_tasks(
                dn_task
            )    
    
    print('*** DOWNLOAD COMPLETE ***')
    print(f'{tasks_done} of {tasks_all} done')
    print(f'{tasks_failed} FAILED')
    
    return results
