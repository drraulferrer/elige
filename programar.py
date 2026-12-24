"""Revisión semanal voluntaria. Una sola por cuenta del sistema, compartida entre proyectos."""
from pathlib import Path
import os
import plistlib
import shutil
import subprocess
import sys
import time

home = Path.home()
state = home/'.local/state/elige/semanal'
label = 'com.github.drraulferrer.elige'
worker = state/'semanal.py'
plist = home/'Library/LaunchAgents'/(label+'.plist')
domain = 'gui/'+str(os.getuid())
units = Path(os.environ.get('XDG_CONFIG_HOME') or home/'.config')/'systemd/user'
timer, service = units/(label+'.timer'), units/(label+'.service')
mac = sys.platform == 'darwin'


def run(*args):
    return subprocess.run(args, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)


def exigir(*args):
    r = run(*args)
    if r.returncode:
        raise OSError(f'{args[0]}: {r.stderr.strip() or r.returncode}')


def cargada():
    """Pregunta al sistema; no se fía de que la orden de parar haya ido bien."""
    if mac:
        codigo, no_esta = run('launchctl', 'print', domain+'/'+label).returncode, (113,)
    else:
        codigo, no_esta = run('systemctl', '--user', 'is-active', '--quiet', timer.name).returncode, (3, 4)
    if codigo and codigo not in no_esta:
        raise OSError(f'el sistema no responde si la tarea está activa (código {codigo})')
    return codigo == 0


def parar():
    if not mac and not shutil.which('systemctl') and not timer.exists():
        return  # sin systemd no pudo programarse nada
    if mac:
        run('launchctl', 'bootout', domain+'/'+label)
    else:
        run('systemctl', '--user', 'disable', '--now', timer.name)
    for _ in range(20):
        if not cargada():
            return
        time.sleep(0.25)
    raise OSError('la tarea sigue activa')


def quitar():
    parar()
    for f in (plist,) if mac else (timer, service):
        f.unlink(missing_ok=True)
    if not mac:
        run('systemctl', '--user', 'daemon-reload')
    (state/'activado').unlink(missing_ok=True)


def poner():
    parar()
    try:
        registrar()
    except (OSError, ValueError):
        # Sin restos: un archivo a medias se cargaría en el siguiente inicio de sesión.
        for f in (plist,) if mac else (timer, service):
            f.unlink(missing_ok=True)
        (state/'activado').unlink(missing_ok=True)
        raise


def registrar():
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    tmp = state/'semanal.tmp'
    shutil.copyfile(Path(__file__).resolve().parent/'elige/scripts/semanal.py', tmp)
    os.replace(tmp, worker)
    # python3 se busca al ejecutar: no se ata a una ruta que una actualización pueda mover.
    if mac:
        plist.parent.mkdir(parents=True, exist_ok=True)
        plist.write_bytes(plistlib.dumps(dict(
            Label=label, ProgramArguments=['/usr/bin/env', 'python3', '-I', str(worker), '--ahora'],
            EnvironmentVariables=dict(PATH='/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin'),
            StartCalendarInterval=dict(Weekday=1, Hour=9, Minute=0),
            StandardErrorPath=str(state/'errores.log'))))
        exigir('launchctl', 'bootstrap', domain, str(plist))
    else:
        ruta = str(worker)
        if '\n' in ruta or '\r' in ruta:
            raise ValueError('ruta inválida')
        for a, b in (('\\', '\\\\'), ('"', '\\"'), ('%', '%%'), ('$', '$$')):
            ruta = ruta.replace(a, b)
        units.mkdir(parents=True, exist_ok=True)
        service.write_text('[Unit]\nDescription=Elige weekly price check\n[Service]\nType=oneshot\n'
                           f'ExecStart=/usr/bin/env python3 -I "{ruta}" --ahora\n')
        timer.write_text('[Unit]\nDescription=Elige weekly price check\n[Timer]\nOnCalendar=Mon *-*-* 09:00:00\n'
                         'Persistent=true\n[Install]\nWantedBy=timers.target\n')
        exigir('systemctl', '--user', 'daemon-reload')
        exigir('systemctl', '--user', 'enable', '--now', timer.name)
    (state/'activado').touch()


if '--quitar' in sys.argv:
    try:
        quitar()
    except OSError as e:
        sys.exit(f'NO se ha podido desactivar la revisión semanal: {e}')
    print('Revisión semanal desactivada y comprobada.')
else:
    try:
        poner()
    except (OSError, ValueError) as e:
        sys.exit(f'No se ha podido programar la revisión semanal: {e}')
    print('Revisión semanal programada para los lunes a las 09:00. Primera consulta de precios ahora.')
    if subprocess.run([sys.executable, '-I', str(worker), '--ahora']).returncode:
        print('La primera consulta no salió completa. Se conservan los precios instalados.', file=sys.stderr)
