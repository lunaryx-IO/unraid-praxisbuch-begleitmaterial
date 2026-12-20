#!/usr/bin/env python3
"""Lokaler Inhaltsvergleich gewöhnlicher Dateien; kein Metadaten-Backup."""
import argparse,hashlib,json,os,sys
from pathlib import Path,PurePosixPath

def inventar(root):
 result={}
 for parent,dirs,files in os.walk(root,followlinks=False):
  for name in dirs+files:
   if (Path(parent)/name).is_symlink():raise ValueError('Symbolischer Link nicht unterstützt: '+str(Path(parent)/name))
  for name in sorted(files):
   p=Path(parent)/name
   if not p.is_file():raise ValueError('Kein gewöhnlicher Dateityp: '+str(p))
   h=hashlib.sha256()
   with p.open('rb') as f:
    before=os.fstat(f.fileno())
    for part in iter(lambda:f.read(1024*1024),b''):h.update(part)
    after=os.fstat(f.fileno())
   if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise ValueError('Datei während Prüfung verändert: '+str(p))
   result[p.relative_to(root).as_posix()]={'bytes':after.st_size,'sha256':h.hexdigest()}
 return result

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('modus',choices=['erstellen','vergleichen']);ap.add_argument('ordner',type=Path);ap.add_argument('manifest',type=Path)
 a=ap.parse_args()
 if a.ordner.is_symlink():raise ValueError('Wurzel darf kein symbolischer Link sein.')
 root=a.ordner.resolve(strict=True);manifest=a.manifest.resolve()
 if not root.is_dir() or root==Path(root.anchor):raise ValueError('Expliziter Datenordner erforderlich; keine Laufwerkswurzel.')
 if manifest==root or root in manifest.parents:raise ValueError('Manifest muss außerhalb des Datenordners liegen.')
 actual=inventar(root)
 if a.modus=='erstellen':
  if not actual:raise ValueError('Leeres Datenpaket; kein Manifest erzeugt.')
  with a.manifest.open('x',encoding='utf-8') as f:json.dump({'format':1,'dateien':actual},f,ensure_ascii=False,indent=2);f.write('\n')
  print(f'Manifest erstellt: {len(actual)} Dateien. Quelle unverändert.');return 0
 data=json.loads(a.manifest.read_text(encoding='utf-8'))
 if data.get('format')!=1 or not isinstance(data.get('dateien'),dict) or not data['dateien']:raise ValueError('Ungültiges oder leeres Manifest.')
 expected=data['dateien']
 for name,val in expected.items():
  p=PurePosixPath(name)
  if p.is_absolute() or '..' in p.parts or not name or '\\' in name:raise ValueError('Ungültiger Manifestpfad.')
  if not isinstance(val,dict) or not isinstance(val.get('bytes'),int) or val['bytes']<0 or not isinstance(val.get('sha256'),str) or len(val['sha256'])!=64 or any(c not in '0123456789abcdef' for c in val['sha256']):raise ValueError('Ungültiger Manifestwert.')
 errors=[]
 for name in sorted(expected):
  if name not in actual:errors.append('FEHLT: '+name)
  elif expected[name]!=actual[name]:errors.append('VERÄNDERT: '+name)
 for name in sorted(actual.keys()-expected.keys()):errors.append('ZUSÄTZLICH: '+name)
 if errors:
  print('\n'.join(errors));return 1
 print(f'INHALTE_IDENTISCH: {len(actual)} Dateien. Rechte und Metadaten nicht geprüft.');return 0
if __name__=='__main__':
 try:sys.exit(main())
 except (OSError,ValueError,TypeError,KeyError) as e:print('ABBRUCH: '+str(e),file=sys.stderr);sys.exit(2)
