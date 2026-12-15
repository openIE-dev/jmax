"""Rebuild each support or exclusion decision from the frozen interface records."""
import json,sys,math
from pathlib import Path
from judge import compare

HERE=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text())
def require(ok,why):
    if not ok:raise ValueError(why)

def catalog(folder):
    decl=read(HERE/'declarations.json')
    profiles=read(HERE/'profiles.json')
    scope=read(HERE/'scope-v1.json')
    interface=read(folder/'interfaces.json')
    tools={tool['name']:tool for tool in interface['tools']}
    commands=interface['commands']
    require(len(commands)==99 and len(tools)==len(interface['tools'])==92,'release interfaces')
    hidden=set(commands)-tools.keys()
    require(hidden=={'mcp','session','transcode','dataset','query','infer','network'},'tool exposure')
    cases=read(folder/'controls.json')
    table=compare(folder)
    require(len(table)==115 and len(decl['modules'])==16 and sum(map(len,decl['modules'].values()))==309,'scope')
    require(len(decl['exports'])==17 and len(decl['syntax']['Token'])==88,'syntax')
    api=read(folder/'builtins.json')
    recs=read(folder/'next-browser.json')
    before=read(folder/'browser.json')
    index=[]
    def add(category,name,state,detail,**kw):
        require(name and detail and state and category,'empty inventory cell')
        index.append(dict(kind=category,name=name,state=state,detail=detail,**kw))
    roles={r for x in scope for r in x['reference'].split(' · ')}
    require({t for p in profiles for t in p['targets']}==roles-{'All targets'},'missing reference family')
    mig=read(folder/'migrations.json')
    require(len(mig['accepted'])==11 and len(mig['rejected'])==5,'migration coverage')
    for p in profiles:
        dialect={'GNU Octave':'octave','MATLAB':'matlab','Julia':'julia','R':'r','Mathematica':'wolfram'}.get(p['name'])
        if dialect:
            p['translated']=[k for k in mig['accepted'] if k.startswith(dialect+'/')]
            p['unsupported']=[x['reason'] for k,v in mig['rejected'].items() if k.startswith(dialect+'/') for x in v['unsupported']]
            require(len(p['translated'])>=2 and p['unsupported'],'missing examples')
        require(all(p.values()) and all(x['id'] in p['tracks'] for x in scope
              if set(x['reference'].split(' · ')) & set(p['targets'])),'track mapping '+p['name'])
        add("Ecosystem",p['name'],"Scoped",p["tools"],profile=p)
    open_reasons=read(HERE/'limits.json')
    workflow=read(folder/'workflows.json')
    require(set(workflow)=={k for x in scope for k in x['checks']} and len(workflow)==120,'workflow IDs')
    require(set(open_reasons)=={k for k,v in workflow.items() if v['credit']==0},'gap reasons')
    for x in scope:
        for k,text in x['checks'].items():
            w=workflow[k]
            require(w['criterion']==text and w['track']==x['area'],'workflow drift '+k)
            reason=w['note'] if w['credit'] else open_reasons[k]
            require(reason.strip() and (w['credit']==0 or w['evidence'].startswith('https://')),'unexplained workflow '+k)
            add("Workflow",k+" · "+x['area'],"Evidence" if w["credit"] else "Pending",text,scope=x['reference'],
                note=reason,links=w["evidence"].split())
    for name,cmd in commands.items():
        tool=tools.get(name)
        if tool:require(tool['inputSchema']['type']=='object','tool schema')
        add("Command",name,"Listed",cmd["usage"],scope=cmd['summary'],options=cmd['options'],
            note="MCP tool schema recorded. Discovery does not prove execution." if tool else
                "CLI only. The MCP server omits this command from discovery and call dispatch.",
            mcp=tool['inputSchema'] if tool else None)
    for name in decl['exports']:
        add("WebAssembly",name.split('(')[0],"Listed",name,note="Exported TypeScript declaration only. Runtime checks appear under functions and workflows.")
    for kind,names in decl['syntax'].items():
        for item in names:
            add("Grammar",item,"Listed",kind+" in the 0.1.33 lexer or syntax tree. A declaration does not establish evaluation or support for foreign source.")
    registry={}
    def tag(name,label):registry.setdefault(name,set()).add(label)
    for key in ('eval','custom','dispatch'):
        for name in decl[key]:tag(name,{'eval':'CLI numeric evaluator','custom':'Runtime operation','dispatch':'Compiler dispatch'}[key])
    for signature in decl['signatures']:tag(signature.split('(')[0],'Guide · '+signature)
    for key,names in api.items():
        for name in names:tag(name,'Browser · '+key)
    for label,group in decl['modules'].items():
        for name,ty in group.items():tag(name,'Module · '+label+' → '+ty)
    for name in cases:tag(name,"Numerical control")
    for name,source in sorted(registry.items()):
        tags=sorted(source)
        if name not in cases:
            add("Function",name,"Listed","No independent numerical case in this edition. A declared or internal name may need a specific interface, type or import. Excluded from counts of matched cases.",tags=tags)
            continue
        t=table[name]
        require(t['native']==t['browser'] and t['next-native']==t['next-browser'],'inconsistent outcomes '+name)
        status=t['native']
        text=cases[name]['input']
        if status=='Rejected':
            reason="Release rejected this input. "+before[name]["error"]
        elif status=='Mismatch':
            reason="Release produced a different value. Recompute affected work before relying on it."
        else:reason="Agreement applies only to this input and tolerance."
        if status!='Matched' and t['next-native']=='Matched':reason+=" The correction passed on both new builds."
        add("Syntax test" if name.startswith('syntax/') else "Function",name.removeprefix("syntax/"),status,text,
            tags=tags,note=reason,control=cases[name],results=t,observed=before[name],updated=recs[name])
    require(len({(r['kind'],r['name'],r['detail']) for r in index})==len(index),'duplicate entries')
    require(sum(r['state']=='Matched' for r in index)==89 and sum(r['state']=='Mismatch' for r in index)==1,'release results')
    require(sum(t['next-browser']=='Matched' for t in table.values())==100,'candidate results')
    return index

if __name__=='__main__':
    folder=Path(sys.argv[1])
    rows=catalog(folder)
    if '--generate' in sys.argv:
        (folder/'catalog.json').write_text(json.dumps(rows,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n')
    else:require(rows==read(folder/'catalog.json'),'catalog differs')
    from collections import Counter
    print('Checked',len(rows),dict(Counter(r['kind'] for r in rows)))
