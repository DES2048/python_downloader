# downloader for links in json file
import argparse
import asyncio
from pathlib import Path
from coros import download_links
from utils import (
    ensure_download_folder,
    get_downloable_links,
    write_result,
    bytes_represent,
    links_total_size
)

def config_argparser():
    parser = argparse.ArgumentParser(
        description='download files via links in json'
    )
    parser.add_argument(
        'links_file',
        type=argparse.FileType(),
        help='json file with links'
     )
    parser.add_argument(
        'dn_folder',
        type=Path,
        help='folder where files stored'
    )
    parser.add_argument(
        "--lcf",
        type=Path,
        dest="done_links_file",
        help='file with already downloaded links'
    )
    parser.add_argument(
        '--nums',
        type=int,
        help='nums of links to download'
    )
    parser.add_argument(
        '-y',
        action='store_true',
        help='start diwnload without confirm'
    )
    return parser

def confirm_action(message, default='yes', exit_on_abort=True):
    
    answer_default = 'N' if default=='no' else 'Y'
    
    letters = 'yN' if default == 'no' else 'Yn'
    print(f'{message}[{letters}]?', end=' ')
    
    answer = input().upper()
    if answer == '':
        answer = answer_default
        
    if answer == 'Y':
        return True
    elif answer == 'N':
        if exit_on_abort:
            exit()
        else:
            return False
            

def main():
    parser = config_argparser()
    args = parser.parse_args()

    ensure_download_folder(args.dn_folder)

    links = get_downloable_links(
        args.links_file,
        args.dn_folder,
        args.done_links_file,
        args.nums
     )
    
    size_str = bytes_represent(
        links_total_size(links)
    )
    if not args.y:
        confirm_message = f'{size_str} in {len(links)} file(s) will be downloaded.Continue'
    
        confirm_action(confirm_message)

        
    result = asyncio.get_event_loop() \
        .run_until_complete(download_links(
            links,
            args.dn_folder
        ))
    if args.done_links_file:
        write_result(result, args.done_links_file)

if __name__ == "__main__":
    main()
