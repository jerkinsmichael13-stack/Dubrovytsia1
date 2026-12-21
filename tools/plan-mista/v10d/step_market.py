import pickle,sys
from lib import *
h,D,t=load(sys.argv[1]); M=pickle.load(open('market_out.pkl','rb'))
D['market']['features'][0]['geometry']=to_ll(M['market'])
D['market']['features'][0]['properties']['note']='торгова площа — увесь ринковий квартал без парку (будівля path181 стоїть на площі)'
D['halls']['features']=[{'type':'Feature','properties':p,'geometry':to_ll(g)} for p,g in M['halls']]
for p,g in M['blds']:
    pr={'id':p['id'],'origin':'план-спогад ринку','special':p.get('name',''),'area_m2':round(g.area,1),'length_m':0,'width_m':0,'street':'','confidence':'орієнтовно'}
    if p.get('num'): pr['num']=p['num']
    D['buildings']['features'].append({'type':'Feature','properties':pr,'geometry':to_ll(g)})
save(h,D,t,sys.argv[2])
