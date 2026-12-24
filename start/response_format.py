"""Bounded punctuation fixes only. Never invent missing text, numbers or closing brackets."""
import json,re

def reject(*_):
 raise ValueError('invalid model data')

def unique(pairs):
 obj=dict(pairs)
 if len(obj)!=len(pairs):reject()
 return obj

def decode(raw):
 if not isinstance(raw,str):reject()
 text=raw.strip().removeprefix('\ufeff').strip()
 block=re.fullmatch(r'\x60{3}(?:json)?\s*(.*?)\s*\x60{3}',text,re.S|re.I)
 if block:text=block[1]
 for attempt in range(4):
  try:
   obj=json.loads(text,object_pairs_hook=unique,parse_constant=reject)
   if type(obj)!=dict:reject()
   if attempt:obj['_punctuation']=attempt
   else:obj.pop('_punctuation',None)
   return obj
  except json.JSONDecodeError as exc:
   if attempt==3:raise
   pos=exc.pos
   before=text[:pos].rstrip();after=text[pos:]
   if not before or not after:raise
   if exc.msg=="Expecting ',' delimiter":
    if before.endswith('}') and after.startswith('{') or before.endswith(('"','}',']')) and re.match(r'"[a-zA-Z][a-zA-Z0-9_]*"\s*:',after):
     text=before+','+after
    elif after.startswith('，') and before.endswith(('"','}',']')) and after[1:].lstrip().startswith(('"','{')):
     text=before+','+after[1:]
    else:raise
   elif before.endswith(',') and after[0] in ']}' and exc.msg.startswith(('Expecting property name','Expecting value')):
    text=before[:-1]+after
   else:raise

