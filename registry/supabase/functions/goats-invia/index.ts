// Supabase Edge Function "goats-invia". La RPC controlla il JWT e il ruolo amministratore.
const cors = {'Access-Control-Allow-Origin':'*','Access-Control-Allow-Headers':'authorization, apikey, content-type, x-client-info','Access-Control-Allow-Methods':'POST, OPTIONS','Cache-Control':'no-store'}
const reply = (status:number,message:string)=>Response.json({message},{status,headers:cors})
Deno.serve(async req=>{
  if(req.method==='OPTIONS')return new Response('ok',{headers:cors})
  const authorization=req.headers.get('authorization')
  if(req.method!=='POST'||!authorization?.startsWith('Bearer '))return reply(401,'Accedi di nuovo.')
  const sender=Deno.env.get('GOATS_SENDER')
  const key=Deno.env.get('BREVO_API_KEY')
  if(!sender||!key)return reply(503,'Configura mittente e chiave Brevo nei Secrets.')
  const rpc=(name:string,args:Record<string,unknown>)=>fetch(Deno.env.get('SUPABASE_URL')+'/rest/v1/rpc/'+name,{
    method:'POST',redirect:'error',signal:AbortSignal.timeout(4500),
    headers:{authorization,apikey:Deno.env.get('SUPABASE_ANON_KEY')!,'Content-Type':'application/json'},
    body:JSON.stringify(args)
  })
  try{
    const {serial,email,test}=await req.json()
    if(typeof serial!=='string'||!/^GOATS-(R42|G43|T42)-[0-9]{6}$/.test(serial)||typeof email!=='string')return reply(400,'Dati non validi.')
    const result=await rpc('goats_prepare_mail',{p_serial:serial,p_email:email,p_test:test===true})
    if(!result.ok){
      const err=await result.json()
      return reply(400,err.code==='P0001'?err.message:'Accesso negato o database da aggiornare.')
    }
    const data=await result.json()
    let ok=false
    try{
      const response=await fetch('https://api.brevo.com/v3/smtp/email',{
        method:'POST',redirect:'error',signal:AbortSignal.timeout(7500),
        headers:{'api-key':key,'Content-Type':'application/json'},
        body:JSON.stringify({sender:{name:'GOATS Racing',email:sender},to:[{email:data.email}],
          subject:test===true?'GOATS Racing · Prova invio':'GOATS Racing · Attivazione '+serial,
          textContent:test===true?'Email di prova per '+serial+'. Nessuna modifica alla registrazione.':'Il tuo LapTimer ha seriale '+serial+'.\n\nCodice di attivazione monouso\n'+data.code+'\n\nAccedi ad Account GOATS nel Manager, collega il LapTimer e scegli Registra RLCD via USB. Inserisci il codice solo nel Manager. Se non riconosci questa richiesta, contatta il venditore.'})
      })
      ok=response.status===201
    }catch{ /* Il provider potrebbe aver ricevuto la richiesta. */ }
    const logged=await rpc('goats_mail_result',{p_serial:serial,p_id:data.request_id,p_ok:ok}).then(r=>r.ok).catch(()=>false)
    return ok?reply(200,'Email accettata da Brevo.'+(logged?'':' Storico non aggiornato.')):reply(502,'Invio non confermato. Controlla il registro transazionale Brevo prima di riprovare.')
  }catch{return reply(500,'Servizio non disponibile. Controlla lo storico prima di riprovare.')}
})
