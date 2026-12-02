"""Package an independently verified PC preview without replacing the stable APK/release."""
from pathlib import Path
import hashlib,json,runpy,shutil,zipfile,argparse
from PyInstaller.archive.readers import CArchiveReader

root=Path(__file__).resolve().parents[1]
project=root.parents[1] if root.name=='codigo actual' else root
version=runpy.run_path(str(root/'desktop/version.py'))['VERSION']
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',type=Path,help='Separate delivery folder when an older EXE is in use')
output=parser.parse_args().output or project/'Pruebas-PC'/version
output.mkdir(parents=True,exist_ok=True)
exe=root/f'desktop/dist/FolioScan-{version}-portable.exe'
sha=hashlib.sha256(exe.read_bytes()).hexdigest()
for name in ['windows-functional-check.json','windows-portable-loader.json']:
    report=json.loads((root/'legal'/name).read_text('utf-8'))
    assert report['ok'] and report['exe_sha256']==sha and report['only_exe_copied'] and report['minimal_path']
assert json.loads((root/'legal/lgpl-replacement-verification.json').read_text('utf-8'))['ok']
ui=json.loads((root/'legal/windows-ui-preview.json').read_text('utf-8'))
assert ui['passed']
assert all(hashlib.sha256((root/name).read_bytes()).hexdigest()==digest for name,digest in ui['source_hashes'].items())
assert all(not p['advisories'] for p in json.loads((root/'legal/dependency-security-check.json').read_text('utf-8'))['packages'])
payload=CArchiveReader(str(exe))
for entry in json.loads((root/'legal/windows-binary-inventory.json').read_text('utf-8')):
    if entry['file'].endswith('.exe'):continue
    name=entry['file'].removeprefix('_internal/').replace('\\','/').lower()
    key=next(k for k in payload.toc if k.replace('\\','/').lower()==name)
    assert hashlib.sha256(payload.extract(key)).hexdigest()==entry['sha256'],name
shutil.copy2(exe,output/f'FolioScan-{version}.exe')
# Include Android only when its verified version matches this desktop release.
import re
android_version=re.search(r"versionName '([^']+)'",(root/'app/build.gradle').read_text('utf-8'))[1]
if android_version==version:
    apk=root/'app/build/outputs/apk/release/app-release.apk'
    signature=json.loads((root/'legal/android-signature.json').read_text('utf-8-sig'))
    assert signature['matches_corrected_v31'] and not signature['debuggable']
    assert signature['apk_sha256']==hashlib.sha256(apk.read_bytes()).hexdigest()
    shutil.copy2(apk,output/f'FolioScan-{version}.apk')

shutil.copy2(root/'docs/ESP/INTERFAZ_PC.md',output/'LEEME-PC.md')
for name in ['LICENSE','NOTICE','THIRD_PARTY.md','AVISO_QT_LGPL.md']:
    shutil.copy2(root/name,output/name)
manifest=json.loads((root/'legal/qt-source-archives.json').read_text('utf-8'))
cache=root.parent/'herramientas/fuentes-licencias'
with zipfile.ZipFile(output/f'FolioScan-{version}-fuentes-bibliotecas.zip','w',zipfile.ZIP_STORED) as z:
    z.write(root/'legal/qt-source-archives.json','MANIFEST.json')
    for item in manifest:
        p=cache/item['file'];assert hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'];z.write(p,p.name)
top=['RESUMEN_PROYECTO.txt','.gitignore','LICENSE','NOTICE','README.md','THIRD_PARTY.md','AVISO_QT_LGPL.md',
     'INFORME_FINAL_PUBLICACION.md','INSTRUCCIONES_GITHUB.md','CONTRIBUTING.md','CHANGELOG.md',
     'build.gradle','settings.gradle','gradle.properties','Compilar.ps1','gradlew','gradlew.bat','app/build.gradle']
entries={n:root/n for n in top}
for directory in ['app/src','gradle','shared','docs','legal','scripts','desktop/licenses','desktop/fixtures']:
    for p in (root/directory).rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:entries[p.relative_to(root).as_posix()]=p
for p in (root/'desktop').iterdir():
    if p.is_file() and p.suffix.lower() in ['.py','.png','.svg','.spec','.ps1','.cmd','.tsv','.txt']:entries[p.relative_to(root).as_posix()]=p
assert not any(Path(n).suffix.lower() in ['.p12','.pfx','.jks','.keystore'] for n in entries)
assert not any(n.startswith(('build/','desktop/build/','desktop/dist/','desktop/Datos/','desktop/.venv/')) for n in entries)
with zipfile.ZipFile(output/f'FolioScan-{version}-codigo.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for n,p in sorted(entries.items()):z.write(p,n)
for p in output.glob('*.zip'):
    with zipfile.ZipFile(p) as z:assert z.testzip() is None
(output/'SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.name for p in sorted(output.iterdir()) if p.is_file() and p.name!='SHA256SUMS.txt')+'\n','utf-8')
print(output)
