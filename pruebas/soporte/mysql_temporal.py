"""Tablas TEMPORARY privadas de una conexion: nunca escribe tablas permanentes."""
import os, sys, re
from pathlib import Path
import mysql.connector

ROOT = Path(__file__).resolve().parents[2]

def credenciales():
    datos = {}
    privado = ROOT.parent / 'PROYECTO_02_PERMISOS/credenciales_mysql.txt'
    if privado.is_file():
        for linea in privado.read_text(encoding='utf-8-sig').splitlines():
            match = re.match(r'^\s*([^:=]+)\s*[:=]\s*(.*)$', linea)
            if match: datos[match[1].strip().lower()] = match[2].strip()
    return dict(host=os.getenv('MYSQL_HOST','localhost'), port=int(os.getenv('MYSQL_PORT','3306')),
                user=os.getenv('MYSQL_USUARIO',datos.get('usuario','')),
                password=os.getenv('MYSQL_PASSWORD',datos.get('password','')),
                database=os.getenv('MYSQL_BASE_DATOS',datos.get('base','')))

def preparar():
    datos=credenciales()
    for key,value in [('MYSQL_HOST',datos['host']),('MYSQL_PORT',str(datos['port'])),('MYSQL_BASE_DATOS',datos['database']),('MYSQL_USUARIO',datos['user']),('MYSQL_PASSWORD',datos['password'])]:
        os.environ[key]=value
    sys.path.insert(0,str(ROOT))
    con=mysql.connector.connect(**datos)
    cur=con.cursor();cur.execute('SHOW TABLES');tablas=[row[0] for row in cur.fetchall()]
    ddls={}
    for tabla in tablas:
        cur.execute(f'SELECT * FROM `{tabla}`'); rows=cur.fetchall()
        cur.execute(f'SHOW CREATE TABLE `{tabla}`'); ddl=cur.fetchone()[1]
        ddl=ddl.replace('CREATE TABLE','CREATE TEMPORARY TABLE',1)
        ddl='\n'.join(line for line in ddl.splitlines() if 'FOREIGN KEY' not in line)
        ddl=re.sub(r',\n\)', '\n)', ddl)
        ddls[tabla]=ddl
        cur.execute(ddl)
        if rows:
            campos=','.join(['%s']*len(rows[0]))
            cur.executemany(f'INSERT INTO `{tabla}` VALUES ({campos})',rows)
    con.commit();cur.close()
    class CursorPrestado:
        def __init__(self,cursor): self.cursor=cursor
        def execute(self,consulta,params=None):
            # MySQL no reabre una TEMPORARY dos veces en el mismo SELECT.
            # Copias privadas equivalentes para las subconsultas del resumen.
            if consulta.lstrip().upper().startswith('SELECT'):
                for tabla in tablas:
                    coincidencias=list(re.finditer(r'\bFROM\s+`?'+re.escape(tabla)+r'`?\b',consulta,re.I))
                    for indice,match in reversed(list(enumerate(coincidencias[1:],1))):
                        copia=f'qa_{tabla}_{indice}'
                        auxiliar=con.cursor()
                        auxiliar.execute(f'DROP TEMPORARY TABLE IF EXISTS `{copia}`')
                        auxiliar.execute(ddls[tabla].replace(f'`{tabla}`',f'`{copia}`',1))
                        auxiliar.execute(f'INSERT INTO `{copia}` SELECT * FROM `{tabla}`')
                        auxiliar.close()
                        consulta=consulta[:match.start()]+f'FROM `{copia}`'+consulta[match.end():]
            return self.cursor.execute(consulta,params)
        def __getattr__(self,nombre): return getattr(self.cursor,nombre)
    class ConexionPrestada:
        def close(self): pass
        def cursor(self,*args,**kwargs): return CursorPrestado(con.cursor(*args,**kwargs))
        def __getattr__(self,nombre): return getattr(con,nombre)
    from aplicacion.persistencia.conexion.conexion_mysql import ConexionMySQL
    from aplicacion.configuracion.configuracion_entorno import ConfiguracionEntorno
    for nombre in ('MYSQL_HOST','MYSQL_PORT','MYSQL_BASE_DATOS','MYSQL_USUARIO','MYSQL_PASSWORD'):
        setattr(ConfiguracionEntorno,nombre,int(os.environ[nombre]) if nombre=='MYSQL_PORT' else os.environ[nombre])
    prestada=ConexionPrestada()
    ConexionMySQL.obtener=staticmethod(lambda: prestada)
    return con
