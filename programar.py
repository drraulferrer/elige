"""Instala una sola revisión por cuenta del sistema, compartida entre proyectos."""
from pathlib import Path
import os
import plistlib
import shutil
import subprocess
import sys

home = Path.home()
state = home/'.local/state/elige/semanal'
label = 'com.github.drraulferrer.elige'
worker = state/'semanal.py'
python = sys.executable
remove = '--quitar' in sys.argv
state.mkdir(mode=0o700, parents=True, exist_ok=True)


def run(*args, optional=False):
    return subprocess.run(args, check=not optional, stderr=subprocess.DEVNULL if optional else None)


def mac():
    plist = home/'Library/LaunchAgents'/(label+'.plist')
    domain = 'gui/'+str(os.getuid())
    run('launchctl','bootout',domain+'/'+label, optional=True)
    if remove:
        plist.unlink(missing_ok=True)
        return
    plist.parent.mkdir(parents=True, exist_ok=True)
    plist.write_bytes(plistlib.dumps(dict(Label=label, ProgramArguments=[
        python,'-I',str(worker),'--ahora'],
        StartCalendarInterval=dict(Weekday=1, Hour=9, Minute=0),
        StandardErrorPath=str(state/'errores.log'))))
    run('launchctl','bootstrap',domain,str(plist))


def linux():
    units = Path(os.environ.get('XDG_CONFIG_HOME',home/'.config'))/'systemd/user'
    timer = units/(label+'.timer')
    service = units/(label+'.service')
    if remove:
        run('systemctl','--user','disable','--now',timer.name,optional=True)
        for file in (timer, service):
            file.unlink(missing_ok=True)
    else:
        units.mkdir(parents=True, exist_ok=True)
        def quote(value):
            if '\n' in value or '\r' in value:
                raise ValueError('Ruta inválida')
            return '"'+value.replace('\\','\\\\').replace('"','\\"').replace('%','%%').replace('$','$$')+'"'
        service.write_text('[Unit]\nDescription=Elige weekly model check\n[Service]\nType=oneshot\nExecStart='+
                           quote(python)+' -I '+quote(str(worker))+' --ahora\n')
        timer.write_text('[Unit]\nDescription=Elige weekly model check\n[Timer]\nOnCalendar=Mon *-*-* 09:00:00\nPersistent=true\n[Install]\nWantedBy=timers.target\n')
    run('systemctl','--user','daemon-reload')
    if not remove:
        run('systemctl','--user','enable','--now',timer.name)


if not remove:
    tmp = state/'semanal.tmp'
    shutil.copyfile(Path(__file__).parent/'elige/scripts/semanal.py', tmp)
    os.replace(tmp, worker)
    (state/'desactivado').unlink(missing_ok=True)
else:
    (state/'desactivado').touch()
try:
    (mac if sys.platform == 'darwin' else linux)()
    print('Revisión semanal desactivada.' if remove else 'Revisión semanal programada para los lunes a las 09:00.')
except (OSError, ValueError, subprocess.CalledProcessError) as error:
    print('Programador del sistema no disponible:',error,file=sys.stderr)
    if not remove:
        print('Revisión al usar Elige si han pasado siete días.')
if not remove:
    if subprocess.run([python,'-I',str(worker),'--ahora']).returncode:
        print('Revisión inicial pendiente. Se conserva el catálogo local.', file=sys.stderr)
