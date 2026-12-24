"""Precios, instalador y programador. No programa tareas reales ni accede a Internet."""
import importlib.util, json, os, pathlib, shutil, subprocess, sys, tempfile

repo = pathlib.Path(__file__).resolve().parent
sys.dont_write_bytecode = True
PAG = {
    'https://developers.openai.com/api/docs/models.md': '## Featured models\n' + ''.join(
        f'- [x](/api/docs/models/{n}.md)\n' for n in ('gpt-6-luna', 'gpt-6-sol', 'gpt-99-sol', 'gpt-7-nueva')) + '\n## Otros\n',
    'https://platform.claude.com/docs/en/models/overview.md':
        '| Feature | Claude Opus 9.1 | Claude Opus 8.0 | Claude Haiku 5.5 | Claude Raro 1 |\n'
        '| [Claude Opus 9.1](x) | $3 / MTok | $15 / MTok |\n| [Claude Opus 8.0](x) | $90 / MTok | $99 / MTok |\n'
        '| [Claude Haiku 5.5](x) | $0.2 / MTok | $1 / MTok |\n'}
for n in ('gpt-6-luna', 'gpt-99-sol'):
    PAG[f'https://developers.openai.com/api/docs/models/{n}.md'] = (
        f'Model ID: `{n}`\n### Text tokens\n| Input | $1.5 | 1M tokens |\n| Output | $6 | 1M tokens |\n## Fin')

with tempfile.TemporaryDirectory() as d:
    casa = pathlib.Path(d).resolve()
    b = casa/'bin'; b.mkdir()
    os.environ.update(HOME=str(casa), CODEX_HOME=str(casa/'.codex'), XDG_CONFIG_HOME=str(casa/'.config'), PATH=str(b))
    spec = importlib.util.spec_from_file_location('semanal', repo/'elige/scripts/semanal.py')
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    catalogo = lambda **k: dict(json.loads((repo/'elige/references/catalogo.json').read_text()), **k)

    assert m.actualizar(True, PAG.__getitem__) == {}
    doc = json.loads(m.CACHE.read_text())
    assert doc['claude']['modelos'] == {'opus': ['claude-opus-9.1', 3, 15], 'haiku': ['claude-haiku-5.5', .2, 1]}
    assert set(doc['codex']['modelos']) == {'luna', 'sol'} and not m.toca()
    viejo = catalogo(precios_revisados='2020-01-01', rutas_revisadas='2020-01-01')
    c = m.aplicar(viejo)
    assert c['modelos']['claude']['opus'] == ['opus', 3, 15] and c['modelos']['claude']['sonnet'] == ['sonnet', 2, 10]
    assert c['modelos']['codex']['sol'][0] == 'gpt-6.2-sol'
    assert c['rutas_revisadas'] == '2020-01-01' and c['precios_revisados'] == doc['codex']['fecha']
    (casa/'.codex').mkdir(); (casa/'.codex/models_cache.json').write_text('{"models":[{"slug":"gpt-99-sol"}]}')
    assert m.aplicar(catalogo(precios_revisados='2020-01-01'))['modelos']['codex']['sol'][0] == 'gpt-99-sol'
    assert m.aplicar(catalogo(precios_revisados='2020-01-01', fijos=['sol']))['modelos']['codex']['sol'][0] == 'gpt-6.2-sol'
    print('precios: versión más alta, familias que faltan y fechas separadas')

    roto = dict(PAG, **{'https://developers.openai.com/api/docs/models.md': 'página cambiada'})
    assert list(m.actualizar(True, roto.__getitem__)) == ['codex']
    assert json.loads(m.CACHE.read_text())['codex'] == doc['codex']
    assert list(m.actualizar(False, roto.__getitem__)) == ['codex'], 'un intento fallido hoy no cuenta como revisión'
    assert m.aviso() is None; (m.STATE/'activado').touch(); assert 'codex' in m.aviso(); (m.STATE/'activado').unlink()
    print('el fallo de un proveedor no bloquea al otro y se avisa')

    for x in ('dirname', 'mkdir', 'cp', 'sed', 'ln', 'sh', 'mv', 'mktemp', 'date', 'rm', 'cat', 'grep'):
        (b/x).symlink_to(shutil.which(x, path='/bin:/usr/bin'))
    (b/'sleep').symlink_to('/bin/sleep'); (b/'python3').symlink_to(sys.executable)
    for x in ('systemctl', 'launchctl'):
        # Simula el sistema: "cargada" mientras exista el archivo; con "atascada" se niega a parar.
        (b/x).write_text('#!/bin/sh\necho "$@" >> "$HOME/llamadas"\ncase "$*" in\n'
                         '*bootout*|*disable*) [ -e "$HOME/atascada" ] && exit 5; rm -f "$HOME/cargada";;\n'
                         '*bootstrap*|*enable*) [ -e "$HOME/roto" ] && exit 5; : > "$HOME/cargada";;\n'
                         '*print*) [ -e "$HOME/muda" ] && exit 1; [ -e "$HOME/cargada" ] || exit 113;;\n*is-active*) [ -e "$HOME/muda" ] && exit 1; [ -e "$HOME/cargada" ] || exit 3;;\nesac\n')
        (b/x).chmod(0o700)
    (b/'codex').symlink_to('/usr/bin/true'); (b/'claude').symlink_to('/usr/bin/true')
    proy = casa/'mi proyecto'; proy.mkdir()

    def sh(*args, **k):
        return subprocess.run(['sh', str(repo/'instalar.sh'), *args], cwd=proy, text=True, capture_output=True, **k)
    ag, cl = proy/'.agents/skills/elige', proy/'.claude/skills/elige'
    r = sh('proyecto'); assert r.returncode == 0, r  # la orden antigua sigue valiendo
    assert not (casa/'llamadas').exists(), 'instalar no debe programar nada'
    assert 'disable-model-invocation: true' in (cl/'SKILL.md').read_text() and 'disable-model' not in (ag/'SKILL.md').read_text()
    for x in (ag, cl):
        r = subprocess.run([sys.executable, x/'scripts/elegir.py', 'claude', 'texto'], cwd=proy, text=True, capture_output=True)
        assert json.loads(r.stdout)['destino'] == 'claude', r
    assert sh('instalar', 'proyecto').returncode == 1
    (ag/'references/catalogo.json').write_text('{"mio":1}')
    r = sh('actualizar', 'proyecto'); assert r.returncode == 0, r
    copia, = (casa/'.local/state/elige/copias').iterdir()
    assert (copia/'agents/references/catalogo.json').read_text() == '{"mio":1}' and 'rutas' in (ag/'references/catalogo.json').read_text()
    print('instalar no programa nada; actualizar guarda lo anterior')

    # Fallo al colocar la segunda carpeta: debe quedar todo como estaba.
    (ag/'marca').write_text('antes')
    (b/'mv').unlink(); (b/'mv').write_text('#!/bin/sh\ncase "$1$2" in *elige-nueva*/claude*.claude/skills/elige) exit 1;; esac\nexec /bin/mv "$@"\n'); (b/'mv').chmod(0o700)
    r = sh('actualizar', 'proyecto'); assert r.returncode and 'como estaba' in r.stderr, r
    assert (ag/'marca').read_text() == 'antes' and (cl/'SKILL.md').exists()
    assert not list((proy/'.agents').glob('.elige-nueva*'))
    limpio = casa/'limpio'; limpio.mkdir()
    r = subprocess.run(['sh', str(repo/'instalar.sh'), 'instalar', 'proyecto'], cwd=limpio, text=True, capture_output=True)
    assert r.returncode and not (limpio/'.agents/skills/elige').exists()
    (b/'mv').unlink(); (b/'mv').symlink_to('/bin/mv')
    print('un fallo a mitad de la instalación se deshace')

    # Fallo al apartar lo viejo, y corte justo al colocar lo nuevo.
    def foto():
        return {str(x.relative_to(proy)): x.read_bytes() for r in (ag, cl) for x in r.rglob('*') if x.is_file()}
    sano = foto()
    for patron, accion in (('*skills/elige*viejo-claude', 'exit 1'), ('*elige-nueva*/claude*.claude/skills/elige', 'kill -TERM $PPID; sleep 1; exit 0')):
        (b/'mv').unlink(); (b/'mv').write_text(f'#!/bin/sh\ncase "$1$2" in {patron}) {accion};; esac\nexec /bin/mv "$@"\n'); (b/'mv').chmod(0o700)
        r = sh('actualizar', 'proyecto'); assert r.returncode and 'como estaba' in r.stderr, r
        assert foto() == sano and (cl/'scripts').is_symlink()
        assert not list((proy/'.agents').glob('.elige-nueva*'))
    (b/'mv').unlink(); (b/'mv').symlink_to('/bin/mv')
    junto = casa/'junto'; (junto/'.agents/skills').mkdir(parents=True); (junto/'.claude').mkdir()
    (junto/'.claude/skills').symlink_to('../.agents/skills')
    r = subprocess.run(['sh', str(repo/'instalar.sh'), 'instalar', 'proyecto'], cwd=junto, text=True, capture_output=True)
    assert r.returncode and 'son la misma' in r.stderr and not list((junto/'.agents/skills').iterdir()), r
    print('fallo al apartar, corte al colocar y carpetas enlazadas: nada se pierde ni se mezcla')

    os.environ['ELIGE_SIN_RED'] = '1'
    def restos():
        return [x for x in casa.rglob('com.github.drraulferrer.elige*') if x.is_file()]
    (casa/'roto').touch()
    r = sh('activar'); assert r.returncode and 'No se ha podido programar' in r.stderr and not restos(), r
    assert not (m.STATE/'activado').exists()
    (casa/'roto').unlink()
    r = sh('activar'); assert r.returncode == 0 and 'no salió completa' in r.stderr and restos() and (casa/'cargada').exists() and (m.STATE/'activado').exists(), r
    (casa/'atascada').touch()
    r = sh('desactivar'); assert r.returncode and 'NO se ha podido' in r.stderr and 'desactivada' not in r.stdout, r
    assert (m.STATE/'activado').exists()
    (casa/'atascada').unlink(); (casa/'muda').touch()
    r = sh('desactivar'); assert r.returncode and 'no responde' in r.stderr, r
    (casa/'muda').unlink()
    r = sh('desactivar'); assert r.returncode == 0 and not (casa/'cargada').exists() and not (m.STATE/'activado').exists(), r
    # Una programación de la versión anterior, sin marca, se renueva al actualizar
    antigua = casa/'Library/LaunchAgents/com.github.drraulferrer.elige.plist'
    antigua.parent.mkdir(parents=True, exist_ok=True); antigua.write_text('antigua')
    r = sh('actualizar', 'proyecto'); assert r.returncode == 0 and (m.STATE/'activado').exists(), r
    r = sh('desactivar'); assert r.returncode == 0, r
    ajena = casa/'ajena'; (ajena/'.claude/skills/elige').mkdir(parents=True); (ajena/'.claude/skills/elige/SKILL.md').write_text('name: otra')
    r = subprocess.run(['sh', str(repo/'instalar.sh'), 'desinstalar', 'proyecto'], cwd=ajena, text=True, capture_output=True)
    assert r.returncode and (ajena/'.claude/skills/elige/SKILL.md').exists(), r
    r = sh('desinstalar', 'proyecto'); assert r.returncode == 0 and not ag.exists() and not cl.exists(), r
    print('desactivar se comprueba de verdad; desinstalar aparta sin borrar')
print('OK')
