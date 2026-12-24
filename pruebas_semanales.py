"""Pruebas locales. No programan tareas reales ni acceden a Internet."""
import os
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import shutil
import importlib.util
from unittest.mock import patch

repo = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
with tempfile.TemporaryDirectory() as d:
    home = Path(d)
    os.environ['HOME'] = d
    os.environ['CODEX_HOME'] = str(home/'.codex')
    os.environ['XDG_CONFIG_HOME'] = str(home/'.config')
    os.environ['PATH'] = d
    os.environ['ELIGE_SIN_RED'] = '1'
    spec = importlib.util.spec_from_file_location('semanal', repo/'elige/scripts/semanal.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    base = json.loads((repo/'elige/references/catalogo.json').read_text())
    base['revisado'] = '2020-01-01'
    doc = dict(fecha='2026-01-01',pendientes=[],**base['modelos'])
    doc['claude'] = {k:['claude-'+k+'-5.0',1,5] for k in module.CLAUDE}
    doc['codex'] = dict(doc['codex'],sol=['gpt-99-sol',1,5])
    with patch.object(module, 'descargar',return_value=module.validar(doc)):
        module.actualizar(True)
    with patch.object(module, 'descargar',side_effect=OSError('offline')):
        try:
            module.actualizar(True)
        except OSError:
            pass
    assert json.loads(module.CACHE.read_text()) == doc
    assert module.aplicar(base)['modelos']['codex']['sol'][0] != 'gpt-99-sol'
    (home/'.codex').mkdir()
    (home/'.codex/models_cache.json').write_text('{"models":[{"slug":"gpt-99-sol"}]}')
    assert module.aplicar(base)['modelos']['codex']['sol'][0] == 'gpt-99-sol'
    assert base['modelos']['claude']['sonnet'] == ['sonnet',1,5]
    for binary in ('dirname','mkdir','cp','sed','ln','sh','date','mv','grep','cat'):
        (home/binary).symlink_to(shutil.which(binary,path='/bin:/usr/bin'))
    (home/'python3').symlink_to(sys.executable)
    for binary in ('systemctl','launchctl'):
        cmd = home/binary
        cmd.write_text('#!/bin/sh\necho "$@" >> "$HOME/programador"\n')
        cmd.chmod(0o700)
    for host in ('claude','codex'):
        (home/host).symlink_to('/usr/bin/true')
        project = home/('test '+host)
        project.mkdir()
        subprocess.run(['sh',repo/'instalar.sh','proyecto'],cwd=project,check=True)
        for link in ('.agents','.claude'):
            selector = project/link/'skills/elige/scripts/elegir.py'
            result = subprocess.check_output([sys.executable,selector,host,'simple'],cwd=project,text=True)
            assert json.loads(result)['destino'] == host
        (home/host).unlink()
    assert not (home/'programador').exists(), 'instalar no programa tareas'

    def instalar(*args, cwd=project):
        return subprocess.run(['sh',repo/'instalar.sh',*args],cwd=cwd,text=True,capture_output=True)

    catalogo = project/'.agents/skills/elige/references/catalogo.json'
    catalogo.write_text(catalogo.read_text().replace('"dias_revision": 7','"dias_revision": 9'))
    assert instalar('proyecto').returncode == 1
    assert '"dias_revision": 9' in catalogo.read_text(), 'instalar no sobrescribe'
    # Un fallo a mitad de la actualización devuelve la versión anterior
    (home/'ln').unlink()
    (home/'ln').symlink_to('/usr/bin/false')
    assert instalar('actualizar','proyecto').returncode
    assert '"dias_revision": 9' in catalogo.read_text() and (project/'.claude/skills/elige/scripts').exists()
    (home/'ln').unlink()
    (home/'ln').symlink_to(shutil.which('ln',path='/bin:/usr/bin'))
    r = instalar('actualizar','proyecto')
    assert r.returncode == 0, r
    assert '"dias_revision": 7' in catalogo.read_text()
    copias = home/'.local/state/elige/copias'
    assert any('"dias_revision": 9' in f.read_text() for f in copias.glob('*/agents/references/catalogo.json'))
    assert instalar('desinstalar','proyecto').returncode == 0
    assert not (project/'.agents/skills/elige').exists() and not (project/'.claude/skills/elige').exists()
    assert len(list(copias.glob('*/claude/SKILL.md'))) == 2
    ajena = project/'.claude/skills/elige'
    ajena.mkdir()
    (ajena/'SKILL.md').write_text('name: otra')
    assert instalar('desinstalar','proyecto').returncode == 1 and (ajena/'SKILL.md').exists()

    # Una revisión que no llega a hacerse no se da por buena
    r = instalar('activar')
    assert (home/'programador').exists() and 'pendiente' in r.stderr, r
    import fcntl
    with (module.STATE/'lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        assert module.actualizar(True) is False
    module.CACHE.unlink()
    assert module.actualizar() is False, 'el intento fallido de hoy no cuenta como revisión'
    subprocess.run(['sh',repo/'instalar.sh','desactivar'],check=True)
    assert (module.STATE/'desactivado').exists()
    print('OK · ambos clientes por separado, caché, fallo de red, bloqueo, actualización, restauración y desactivación')
