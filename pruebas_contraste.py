"""Modo --contraste con clientes simulados. Sin red ni cambios fuera de una carpeta temporal."""
import json, os, pathlib, subprocess, sys, tempfile, unittest

S = pathlib.Path(__file__).resolve().parent/'elige/scripts/contraste.py'
FALSO = '''#!%s
import json,os,pathlib,sys
v=sys.argv; h=pathlib.Path(v[0]).name; d=pathlib.Path(os.environ["DATOS"])
n=len(list(d.glob("pedido-*"))); (d/f"pedido-{n}").write_text(h+"\\n"+sys.stdin.read())
r=(d/f"respuesta-{n}").read_text()
if r=="FALLO": print("cuota agotada",file=sys.stderr); sys.exit(3)
if h=="codex":
    pathlib.Path(v[v.index("-o")+1]).write_text(r)
    print(json.dumps({"type":"turn.completed","usage":{"input_tokens":10,"output_tokens":2}}))
else:
    print(json.dumps({"type":"result","is_error":False,"result":r,"total_cost_usd":0.5,"modelUsage":{"claude-real-9":{"inputTokens":10,"outputTokens":2}}}))
''' % sys.executable
ENCARGO = 'Presupuesto del curso para 20 alumnos. Incluye el punto de equilibrio.'
ENTREGA = 'Ingresos: 20 alumnos por 100 € son 2.500 €.\nLa sala cuesta 300 €.\n'
HALLAZGOS = [
    dict(tipo='error', gravedad='alta', cita='20 alumnos por 100 €  son 2.500 €', problema='Son 2.000 €.', correccion='2.000 €', base='calculo'),
    dict(tipo='omision', gravedad='media', cita='Incluye el punto de equilibrio', problema='Falta.', correccion='Añadirlo.', base='texto'),
    dict(tipo='error', gravedad='baja', cita='La sala cuesta 300 €', problema='Parece barata.', correccion='Revisar.', base='conocimiento'),
    dict(tipo='error', gravedad='alta', cita='una frase inventada', problema='No está.', correccion='', base='texto'),
    dict(tipo='error', gravedad='alta', cita='La sala', problema='Le faltan campos.')]


class Contraste(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        self.d = pathlib.Path(t.name).resolve(); self.bin = self.d/'bin'
        for x in ('bin', 'datos', 'proyecto/.git'):
            (self.d/x).mkdir(parents=True)
        for h in ('codex', 'claude'):
            (self.bin/h).write_text(FALSO); (self.bin/h).chmod(0o700)
        self.p = self.d/'proyecto'; self.exp = self.p/'expediente'
        (self.p/'encargo.md').write_text(ENCARGO); (self.p/'entrega.md').write_text(ENTREGA)

    def responder(self, n, dato):
        (self.d/f'datos/respuesta-{n}').write_text(dato if isinstance(dato, str) else json.dumps(dato, ensure_ascii=False))

    def correr(self, *args, entrada=''):
        env = dict(PATH=str(self.bin), HOME=str(self.d), DATOS=str(self.d/'datos'))
        entrada = entrada if isinstance(entrada, str) else json.dumps(entrada)
        return subprocess.run([sys.executable, str(S), *args], cwd=self.p, env=env, input=entrada,
                              text=True, capture_output=True, timeout=30)

    def abrir(self, *extra, hallazgos=HALLAZGOS, origen='claude'):
        self.responder(0, '```json\n'+json.dumps(dict(resumen='Hay errores.', hallazgos=hallazgos), ensure_ascii=False)+'\n```')
        return self.correr('abrir', origen, 'profesional', 'expediente', '--encargo', 'encargo.md', '--entrega', 'entrega.md', *extra)

    def bien(self, r):
        self.assertEqual(r.returncode, 0, r.stderr); return r

    def mal(self, r, texto):
        self.assertNotEqual(r.returncode, 0, r.stdout); self.assertIn(texto, r.stderr)

    def pedidos(self):
        return [f.read_text() for f in sorted((self.d/'datos').glob('pedido-*'))]

    def decidir(self, **d):
        return self.correr('decidir', 'expediente', entrada=[dict(id=k, decision=v, motivo='Motivo de '+k) for k, v in d.items()])

    def test_recorrido_completo_con_segunda_ronda(self):
        r = self.bien(self.abrir())
        self.assertIn('H3', r.stdout); self.assertNotIn('H5', r.stdout)
        self.assertIn('1 con la cita sin localizar', r.stdout); self.assertIn('1 descartado', r.stdout)
        inventada, = [h for h in json.loads((self.exp/'expediente.json').read_text())['hallazgos'] if not h['localizada']]
        self.assertEqual((inventada['id'], inventada['cita']), ('H2', 'una frase inventada'))
        pedido, = self.pedidos()
        self.assertTrue(pedido.startswith('codex\n'))
        self.assertNotIn('claude', pedido.lower())
        self.mal(self.correr('segunda', 'expediente'), 'decid')
        self.mal(self.correr('cerrar', 'expediente'), 'H1')
        self.mal(self.decidir(H1='aceptado'), 'H2')
        self.bien(self.decidir(H1='aceptado', H2='rechazado', H3='aceptado', H4='discutido'))
        self.mal(self.correr('cerrar', 'expediente'), 'H4')
        self.responder(1, dict(respuestas=[dict(id='H4', postura='retira', argumento='Sin base suficiente.')]))
        self.bien(self.correr('segunda', 'expediente'))
        segundo = self.pedidos()[1]
        self.assertIn('Motivo de H4', segundo); self.assertNotIn('Motivo de H1', segundo)
        self.mal(self.correr('segunda', 'expediente'), 'ronda')
        self.assertEqual(len(self.pedidos()), 2)
        self.mal(self.decidir(H4='discutido'), 'aceptado o rechazado')
        self.bien(self.decidir(H4='rechazado'))
        self.mal(self.correr('cerrar', 'expediente', '--final', 'entrega.md'), 'igual')
        (self.p/'final.md').write_text('Ingresos: 2.000 €. Equilibrio: 3 alumnos.\nLa sala cuesta 300 €.\n')
        self.bien(self.correr('cerrar', 'expediente', '--final', 'final.md'))
        informe = (self.exp/'informe.md').read_text()
        for x in ('Motivo de H4', 'no encontró esa cita', 'Le faltan campos', 'Sin base suficiente.', 'una frase inventada', 'gpt-', 'punto de equilibrio'):
            self.assertIn(x, informe)
        self.assertEqual((self.exp/'.gitignore').read_text().strip(), '*')
        self.assertEqual(self.exp.stat().st_mode & 0o077, 0)
        self.mal(self.decidir(H3='aceptado'), 'cerrado')

    def test_cita_recortada_con_puntos_suspensivos(self):
        cita = dict(HALLAZGOS[0], cita='20 alumnos ... son 2.500 €')
        self.assertIn('0 con la cita sin localizar', self.bien(self.abrir(hallazgos=[cita])).stdout)

    def test_historial_sin_contenido(self):
        self.bien(self.abrir())
        crudo = ''.join(f.read_text() for f in (self.d/'.local/state/elige').glob('*.jsonl'))
        self.assertIn('contraste', crudo)
        for x in ('alumnos', 'sala', 'errores'):
            self.assertNotIn(x, crudo)

    def test_sin_hallazgos_se_cierra_directamente(self):
        self.bien(self.abrir(hallazgos=[]))
        self.bien(self.correr('cerrar', 'expediente'))
        self.assertIn('no prueba', (self.exp/'informe.md').read_text())

    def test_desde_codex_audita_claude_y_se_puede_pedir_el_mismo(self):
        self.bien(self.abrir(origen='codex'))
        self.assertTrue(self.pedidos()[0].startswith('claude\n'))
        import shutil; shutil.rmtree(self.exp)
        self.responder(1, dict(resumen='', hallazgos=[]))
        self.bien(self.correr('abrir', 'codex', 'texto', 'expediente', '--encargo', 'encargo.md', '--entrega', 'entrega.md', '--auditor', 'codex'))
        self.assertTrue(self.pedidos()[1].startswith('codex\n'))

    def test_errores_antes_de_enviar(self):
        self.exp.mkdir(); self.mal(self.abrir(), 'ya existe'); self.exp.rmdir()
        (self.bin/'codex').unlink(); self.mal(self.abrir(), 'Falta')
        self.assertFalse(self.exp.exists()); self.assertEqual(self.pedidos(), [])

    def test_fallo_del_auditor_no_reenvia(self):
        self.responder(0, 'FALLO')
        r = self.correr('abrir', 'claude', 'texto', 'expediente', '--encargo', 'encargo.md', '--entrega', 'entrega.md')
        self.mal(r, 'cuota agotada')
        self.assertEqual(json.loads((self.exp/'expediente.json').read_text())['estado'], 'fallida')
        self.mal(self.correr('cerrar', 'expediente'), 'auditoría'); self.assertEqual(len(self.pedidos()), 1)

    def test_respuesta_ilegible_se_guarda_y_se_explica(self):
        self.responder(0, 'No soy JSON')
        r = self.correr('abrir', 'claude', 'texto', 'expediente', '--encargo', 'encargo.md', '--entrega', 'entrega.md')
        self.mal(r, 'formato'); self.assertIn('No soy JSON', (self.exp/'respuesta-1.txt').read_text())

    def test_segunda_ronda_fallida_no_se_repite_y_permite_decidir(self):
        self.bien(self.abrir()); self.bien(self.decidir(H1='rechazado', H2='rechazado', H3='rechazado', H4='discutido'))
        self.responder(1, 'FALLO'); self.mal(self.correr('segunda', 'expediente'), 'cuota agotada')
        self.mal(self.correr('segunda', 'expediente'), 'ronda')
        self.bien(self.decidir(H4='rechazado')); self.bien(self.correr('cerrar', 'expediente'))
        self.assertIn('segunda ronda falló', (self.exp/'informe.md').read_text())

    def test_decisiones_mal_formadas(self):
        self.bien(self.abrir())
        self.mal(self.correr('decidir', 'expediente', entrada='{roto'), 'JSON')
        self.mal(self.correr('decidir', 'expediente', entrada=[dict(id='H9', decision='aceptado', motivo='x')]), 'H9')
        self.mal(self.correr('decidir', 'expediente', entrada=[
            dict(id=f'H{n}', decision='aceptado', motivo=' ') for n in (1, 2, 3, 4)]), 'falta el motivo')


if __name__ == '__main__':
    unittest.main()
