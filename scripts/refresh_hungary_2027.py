"""A&N-only correction to Hungary 2027/28 published scholarship dates.
Source: official organizer extension and ELTE dated notice; Bangladesh sending
partner cutoff not independently verified. Never change upstream FieldForce files.
"""
from pathlib import Path
import re
import json

site=Path("site")
p=site/"an-scholarships.js"
s=p.read_text(encoding="utf-8")
official="https://stipendiumhungaricum.hu/news/application-deadline-extended-to-1-february-2027-important-updates-for-applicants/"
host="https://www.elte.hu/en/stipendium-hungaricum-is-now-open-for-applications"
central="2027-02-01T13:00:00Z"
separate="Bangladesh SHED nomination cutoff is separate and has not been verified for 2027/28; do not assume it was extended. Check the current Ministry notice promptly."
prefix="2027/28 central deadline: 1 February 2027, 14:00 CET / 19:00 Bangladesh / 21:00 Malaysia. "+separate
def replace_one(old,new):
    global s
    if old in s:
        if s.count(old)!=1: raise ValueError("Unexpected repeated old fragment")
        s=s.replace(old,new,1)
    elif new not in s:
        raise ValueError("Upstream changed; review scholarship correction: "+old[:100])
def js(v): return json.dumps(v,ensure_ascii=False)
for key,detail in {
  "hungary-bachelors":"Use the Bachelor / One-Tier call; check eligible Bangladeshi study fields and host entry requirements.",
  "hungary-masters":"Use the Master call; confirm bachelor qualification and host requirements.",
  "hungary-phd-1":"Use the doctoral call and confirm research-plan and supervisor requirements.",
  "hungary-phd-2":"Phase II is a continuation for qualified existing doctoral scholars, not a separate new scholarship application. Check the doctoral school's progression requirements."
}.items():
    if key=="hungary-phd-2":
        call=f'timeline({js(key)},{js("Doctoral continuation only")},{js(detail)},{js("https://stipendiumhungaricum.hu/apply/")});'
        history="No separate Phase II application deadline; the central call applies to new doctoral entrants."
    else:
        call=f'timeline({js(key)},{js("2027/28 central deadline extended")},{js(prefix+" "+detail)},{js(official)},[{js(central)}]);'
        history="Central portal due 1 Feb 2027, 19:00 Bangladesh. Bangladesh nomination deadline unverified; check SHED separately."
    pattern=r'^timeline\("'+key+r'","2026/27 closed · 15 Jan",[^\n]+\);$'
    if re.search(pattern,s,re.M):
        s,n=re.subn(pattern,lambda m:call,s,flags=re.M)
        if n!=1: raise ValueError("Unexpected timeline count")
    elif call not in s:
        raise ValueError("Unexpected upstream scholarship timeline "+key)
    old=f" '{key}':'Previous round closed 15 January 2026. Use January as a planning checkpoint.',"
    new=f" '{key}':{js(history)},"
    replace_one(old,new)
replace_one("const status=/no Bangladesh/i.test(label)?'Unavailable for Bangladesh':","const status=/doctoral continuation/i.test(label)?'Not a separate application':\n  /no Bangladesh/i.test(label)?'Unavailable for Bangladesh':")
replace_one("https://stipendiumhungaricum.hu/partners/www.ugc.gov.in/?partner=bangladesh","https://stipendiumhungaricum.hu/partners/www.ched.gov.ph/?partner=bangladesh")
replace_one("Select Bangladesh as the sending partner and your eligible Master/PhD programme(s).","Select Bangladesh as the sending partner and your eligible Bachelor, Master or doctoral programme(s).")
replace_one("<b>2027/28 deadline:</b> not confirmed by the official programme yet; do not use the expired 15 January 2026 date as the next deadline.","<b>2027/28 central deadline:</b> 1 February 2027, 19:00 Bangladesh (14:00 CET). The separate Bangladesh SHED nomination deadline is unverified for this cycle. Check the <a href=\"https://shed.gov.bd/pages/moedu-scholarships\" target=\"_blank\" rel=\"noopener noreferrer\">current ministry scholarship notices</a> immediately; the Hungarian extension does not establish a local extension. Phase II is a continuation, not a new application. <a href=\""+host+"\" target=\"_blank\" rel=\"noopener noreferrer\">ELTE official confirmation ↗</a>")
assert s.count(central)==3 and "2026/27 closed · 15 Jan" not in s
p.write_text(s,encoding="utf-8")
idx=site/"index.html"
html=idx.read_text(encoding="utf-8")
html,n=re.subn(r'an-scholarships\.js\?v=[^"\']+','an-scholarships.js?v=20261227-hungary-deadline',html)
assert n==1,"Expected one scholarship script"
idx.write_text(html,encoding="utf-8")
print("A&N central Hungary deadline corrected; local cutoff unverified; no Phase II countdown")
