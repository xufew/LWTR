"""Authored examples. Only these fixed expressions are run, never model output."""
import sqlite3, subprocess, json
SQLITE = [
 ('abs','abs(-7)','abs(-3)','abs(+7)'),
 ('char','char(65,66)','char(66,65)','char(66,64+1)'),
 ('coalesce',"coalesce(NULL,0,9)","coalesce(NULL,9,0)","coalesce(0,NULL,9)"),
 ('hex',"hex('a')","hex('b')","hex(X'62')"),
 ('ifnull','ifnull(0,1)','ifnull(NULL,1)','ifnull(NULL,0)'),
 ('instr',"instr('abc','c')","instr('abc','d')","instr('abc','bcx')"),
 ('length',"length('café')","length('ca')","length('café'||char(0)||'xy')"),
 ('lower',"lower('Ar')","lower('RA')","lower('Ra')"),
 ('ltrim',"ltrim('abaX','ab')","ltrim('abaX','a')","ltrim('baX','a')"),
 ('max','max(-7,-4)','max(-5,-9)','max(-4,-8)'),
 ('min','min(4,7)','min(0,9)','min(7,4)'),
 ('nullif','nullif(0,0)','nullif(0,1)','nullif(0,NULL)'),
 ('replace',"replace('aba','a','x')","replace('aba','A','x')","replace('xbx','x','a')"),
 ('rtrim',"rtrim('cab','ba')","rtrim('cab','a')","rtrim('cbaa','ab')"),
 ('substr',"substr('abcd',-2)","substr('abcd',1,2)","substr('abcd',3,2)"),
 ('typeof',"typeof(2)","typeof(2.0)","typeof(2/1.0)")]
JS = [
 ('at',"'abcd'.at(-1)","'abcd'.at(0)","'abcd'.at(3)"),
 ('charAt',"'cat'.charAt(0)","'cat'.charAt(3)","'cat'.charAt(-1)"),
 ('charCodeAt',"'AZ'.charCodeAt(0)","'AZ'.charCodeAt(1)","'A'.charCodeAt()"),
 ('codePointAt',"'AB'.codePointAt(1)","'AB'.codePointAt(0)","'BA'.codePointAt(1)"),
 ('concat',"'a'.concat('b','c')","'a'.concat('c','b')","'ab'.concat('c')"),
 ('endsWith',"'aba'.endsWith('a',2)","'aba'.endsWith('a')","'aba'.endsWith('b',2)"),
 ('includes',"'abc'.includes('b',1)","'abc'.includes('b',2)","'abc'.includes('B')"),
 ('indexOf',"'aba'.indexOf('a',1)","'aba'.indexOf('a')","'aba'.indexOf('a',2)"),
 ('lastIndexOf',"'abb'.lastIndexOf('b',1)","'abb'.lastIndexOf('b')","'abb'.lastIndexOf('b',5)"),
 ('padEnd',"'A'.padEnd(3,'xy')","'A'.padEnd(2,'xy')","'A'.padEnd(2,'x')"),
 ('padStart',"'A'.padStart(3,'xy')","'A'.padStart(2,'xy')","'A'.padStart(3,'xyz')"),
 ('repeat',"'ab'.repeat(2)","'ab'.repeat(1)","'a'.concat('b').repeat(1)"),
 ('replace',"'aba'.replace('a','x')","'aba'.replace('b','x')","'aba'.replace('a','x'.repeat(1))"),
 ('slice',"'abcd'.slice(-2)","'abcd'.slice(0,2)","'abcd'.slice(-4,-2)"),
 ('startsWith',"'abc'.startsWith('b',1)","'abc'.startsWith('b',2)","'abc'.startsWith('a')"),
 ('substring',"'abcd'.substring(3,1)","'abcd'.substring(-2,2)","'abcd'.substring(1,3)")]
def execute():
    with sqlite3.connect(':memory:') as con:
        sql=[[con.execute('SELECT '+expr).fetchone()[0] for expr in args] for _,*args in SQLITE]
    js='console.log(JSON.stringify(['+','.join('['+','.join(args)+']' for _,*args in JS)+']))'
    values=json.loads(subprocess.check_output(['node','-e',js]))
    assert len({k for k,*_ in JS})==len({k for k,*_ in SQLITE})==16
    out=[]
    for engine,spec,results in [('SQLite',SQLITE,sql),('ECMAScript',JS,values)]:
        for (name,*expressions),(a,b,c) in zip(spec,results,strict=True):
            assert a!=b and c in (a,b) and len(set(expressions))==3, (name,a,b,c)
            source=('https://www.sqlite.org/lang_corefunc.html#'+name if engine=='SQLite' else
                    'https://tc39.es/ecma262/2025/multipage/text-processing.html#sec-string.prototype.'+name.lower())
            out.append(dict(id=engine+'-'+name,engine=engine,expressions=expressions,values=[a,b,c],source=source))
    return out
if __name__=='__main__':
    print(sqlite3.sqlite_version,subprocess.check_output(['node','-v']).decode().strip())
    print([(r['id'],r['values']) for r in execute()])
