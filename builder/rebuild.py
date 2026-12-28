#!/usr/bin/env python3
"""Offline private rebuild of the locally verified Dreamcast development image.
Requires the original combined Zero v10 tree, donor resources and stock disc.
No network, git, emulator or profile access. Output requires a fresh directory.
"""
from pathlib import Path
import argparse,hashlib,json,sys,tempfile,shutil
if not __debug__:raise RuntimeError('Use Python without -O.')
sys.dont_write_bytecode=True
here=Path(__file__).resolve().parent
def digest(path):
    with path.open('rb')as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path,help='Original project root')
    choice=p.add_mutually_exclusive_group(required=True)
    choice.add_argument('--verify',type=Path,help='Existing local image directory')
    choice.add_argument('--build',type=Path,help='New independent directory')
    args=p.parse_args()
    root=args.source.resolve(strict=True);out=(args.build or args.verify).resolve()
    if args.build and (args.build.exists()or args.build.is_symlink()or out.is_relative_to(root)or out.is_relative_to(here)or not out.parent.is_dir()):
        p.error('Choose a new folder under an existing directory outside the original project and script package.')
    if args.verify and not out.is_dir():p.error('Verification requires an existing output directory.')
    spec=json.loads((here/'manifest.json').read_text())
    end=spec['version']
    for folder,table in ((here,'scripts'),(root,'inputs')):
        for name,want in spec[table].items():
            if digest(folder/name)!=want:raise ValueError('Wrong input revision '+name)
    sys.path.insert(0,str(here))
    import rebuild_v10r6 as first
    first.SOURCE_ROOT=root
    src=first.configure(root)
    sys.path.remove(str(here));sys.path.insert(0,str(here))
    import repair_roster7 as common
    import repair_roster8,repair_roster9,repair_roster10,repair_roster11,repair_roster12
    def verify(folder,revision,entries=True):
        pins=spec['versions'][str(revision)]
        if digest(folder/'roster-repair.json')!=pins['report']:raise ValueError('Wrong output report for revision '+str(revision))
        for n,pin in common.META['output_files'].items():
            expected=pins['track'] if n==common.TRACK else pin['sha256']
            if digest(folder/n)!=expected:raise ValueError(f'Output differs for {n} at revision {revision}')
        if entries:
            files=repair_roster12.load(folder)
            for n,raw in files.items():
                if n.startswith('S_PL'):common.entry(raw,n[6])
        print('PASS revision',revision,pins['track'],flush=True)
    if args.verify:
        for n,pin in common.META['output_files'].items():
            if digest(src/n)!=pin['sha256']:raise ValueError('Original input changed '+n)
        verify(out,end)
        return
    if shutil.disk_usage(out.parent).free<4_500_000_000:raise ValueError('Allow 4.5 GB free on the output filesystem')
    with tempfile.TemporaryDirectory(prefix='.private-rebuild-',dir=out.parent)as tmp:
        work=Path(tmp);common.HERE=work
        def target(i):return out if i==end else work/('roster-v10r'+str(i))
        tree=target(6)
        batch=first.batch6(src)
        first.save(src,tree,*batch);first.check_image(src,tree,batch)
        for i,module in ((8,repair_roster8),(9,repair_roster9),(10,repair_roster10),(11,repair_roster11)):
            prev=6 if i==8 else i-1
            parent=spec['versions'][str(prev)]['track']
            batch,expected=common.plan(tree,parent,module.latest)
            dst=target(i)
            common.apply(tree,dst,parent,batch,expected)
            verify(dst,i,False)
            if prev!=6:shutil.rmtree(tree)
            if i==10:shutil.rmtree(target(6))
            tree=dst
        repair_roster12.build(tree,target(12))
        verify(target(12),12)
        shutil.rmtree(tree)
        import importlib
        tree=target(12)
        for i in range(13,end+1):
            module=importlib.import_module('repair_roster'+str(i))
            pin=spec['versions'][str(i-1)]['track']
            batch,expected=common.plan(tree,pin,module.latest)
            dst=target(i)
            common.apply(tree,dst,pin,batch,expected)
            verify(dst,i)
            shutil.rmtree(tree)
            tree=dst
if __name__=='__main__':main()
